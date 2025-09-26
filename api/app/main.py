import os
import uuid
import shutil
import asyncio
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
import clamd

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/tmp/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo:27017")
CLAMD_HOST = os.getenv("CLAMD_HOST", "clamav")
CLAMD_PORT = int(os.getenv("CLAMD_PORT", "3310"))

app = FastAPI(title="ClamAV FastAPI Scanner")
mongo_client = AsyncIOMotorClient(MONGO_URL)
db = mongo_client["antivirus"]
scans = db["scans"]

def scan_with_clamd(path: str):
    cd = clamd.ClamdNetworkSocket(CLAMD_HOST, CLAMD_PORT)
    try:
        res = cd.scan(path)
        if not res:
            return {"status": "clean", "virus": None, "raw": None}
        for file_path, info in res.items():
            if info and info[0] == "FOUND":
                return {"status": "infected", "virus": info[1], "raw": str(res)}
            elif info and info[0] == "ERROR":
                raise Exception(f"ClamAV scan error: {info[1]}")
        return {"status": "clean", "virus": None, "raw": str(res)}
    except Exception as e:
        # If ClamAV daemon fails, return error instead of falling back to clamscan
        return {"status": "error", "virus": None, "raw": f"ClamAV error: {str(e)}"}

@app.post("/scan")
async def scan_file(file: UploadFile = File(...)):
    filename = file.filename or "upload"
    uid = str(uuid.uuid4())
    dest = os.path.join(UPLOAD_DIR, f"{uid}_{filename}")
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    result = await asyncio.get_running_loop().run_in_executor(None, scan_with_clamd, dest)
    doc = {
        "filename": filename,
        "stored_name": os.path.basename(dest),
        "path": dest,
        "status": result["status"],
        "virus": result.get("virus"),
        "raw": result.get("raw"),
        "size": os.path.getsize(dest),
        "timestamp": datetime.utcnow()
    }
    inserted = await scans.insert_one(doc)
    doc["_id"] = str(inserted.inserted_id)
    return doc

@app.get("/scans")
async def list_scans(limit: int = 20):
    cursor = scans.find().sort("timestamp", -1).limit(limit)
    out = []
    async for d in cursor:
        d["_id"] = str(d["_id"])
        out.append(d)
    return out

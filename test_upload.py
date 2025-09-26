import requests

url = "http://localhost:8000/scan"
files = {"file": open("eicar.com", "rb")}
response = requests.post(url, files=files)
print(response.json())

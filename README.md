# 🛡️ Docker Antivirus Scanner

A containerized antivirus scanning system built with FastAPI, ClamAV, and MongoDB.

[![Docker](https://img.shields.io/badge/Docker-20.0+-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-red.svg)](https://fastapi.tiangolo.com/)
[![ClamAV](https://img.shields.io/badge/ClamAV-Latest-orange.svg)](https://www.clamav.net/)
[![MongoDB](https://img.shields.io/badge/MongoDB-6.0+-green.svg)](https://www.mongodb.com/)

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/your-username/docker-antivirus-scanner.git
cd docker-antivirus-scanner

# Start all services
docker-compose up -d

# Test the API
curl -X POST "http://localhost:8000/scan" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@eicar.com"
```

## 📋 Features

- ✅ **REST API** for file uploads and virus scanning
- ✅ **Real-time scanning** with ClamAV engine
- ✅ **Database storage** of scan results in MongoDB
- ✅ **Docker containerization** for easy deployment
- ✅ **Interactive API docs** at `/docs` endpoint
- ✅ **Cross-platform support** (Windows, Linux, macOS)
- ✅ **Scalable architecture** with microservices

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI API   │───▶│   ClamAV Daemon │    │   MongoDB       │
│   Port: 8000    │    │   Port: 3310    │    │   Port: 27017   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Shared Volume   │
                    │   /uploads/     │
                    └─────────────────┘
```

## 🛠️ Prerequisites

- Docker Engine 20.0+
- Docker Compose 2.0+
- 4GB RAM minimum (for ClamAV database)
- 10GB disk space

## 📦 Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/docker-antivirus-scanner.git
   cd docker-antivirus-scanner
   ```

2. **Start the services**

   ```bash
   docker-compose up -d
   ```

3. **Verify services are running**

   ```bash
   docker-compose ps
   ```

4. **Access the API documentation**
   Open http://localhost:8000/docs in your browser

## 🧪 Testing

### Using curl

```bash
# Upload and scan a file
curl -X POST "http://localhost:8000/scan" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your-file.txt"
```

### Using the provided test script

```bash
python test_upload.py
```

### Response Example

```json
{
  "filename": "test-file.txt",
  "stored_name": "uuid_test-file.txt",
  "path": "/uploads/uuid_test-file.txt",
  "status": "clean",
  "virus": null,
  "size": 1234,
  "timestamp": "2025-09-26T10:30:00.000000",
  "_id": "database_object_id"
}
```

## 📁 Project Structure

```
docker-antivirus-scanner/
├── docker-compose.yml          # Container orchestration
├── api/                        # FastAPI application
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       └── main.py
├── uploads/                    # File storage
├── clamav/log/                # ClamAV logs
├── test_upload.py             # Test script
├── test-eicar.sh             # Shell test script
└── README.md                  # This file
```

## 🔧 Configuration

### Environment Variables

| Variable     | Default                 | Description               |
| ------------ | ----------------------- | ------------------------- |
| `CLAMD_HOST` | `clamav`                | ClamAV daemon hostname    |
| `CLAMD_PORT` | `3310`                  | ClamAV daemon port        |
| `MONGO_URL`  | `mongodb://mongo:27017` | MongoDB connection string |
| `UPLOAD_DIR` | `/uploads`              | File upload directory     |

### Ports

| Service | Port  | Description               |
| ------- | ----- | ------------------------- |
| FastAPI | 8000  | Web API and documentation |
| ClamAV  | 3310  | Antivirus daemon          |
| MongoDB | 27017 | Database service          |

## 🐛 Troubleshooting

### Common Issues

**ClamAV not starting**

```bash
# Check ClamAV logs
docker logs clamav

# Wait for database update (first run takes ~5-10 minutes)
docker-compose logs -f clamav
```

**Volume mounting issues on Windows**

```bash
# Use shell wrapper for commands
docker exec antivirus-api sh -c "ls -la /uploads"
```

**Port conflicts**

```bash
# Check what's using the ports
netstat -ano | findstr :3310
netstat -ano | findstr :8000
netstat -ano | findstr :27017
```

## 📊 API Endpoints

| Method | Endpoint | Description                   |
| ------ | -------- | ----------------------------- |
| `POST` | `/scan`  | Upload and scan a file        |
| `GET`  | `/docs`  | Interactive API documentation |
| `GET`  | `/redoc` | Alternative API documentation |

## 🔒 Security Considerations

- Files are stored with UUID prefixes to prevent conflicts
- ClamAV database is automatically updated
- All scan results include timestamps and metadata
- Consider implementing authentication for production use

## 🚀 Production Deployment

### Docker Swarm

```bash
docker stack deploy -c docker-compose.yml antivirus-stack
```

### Kubernetes

See `k8s/` directory for Kubernetes manifests (coming soon)

### Environment-specific configurations

- Use `.env` files for environment variables
- Configure resource limits in production
- Set up proper logging and monitoring

## 📈 Monitoring

### Health Checks

```bash
# API health
curl http://localhost:8000/docs

# ClamAV health
docker exec antivirus-api python -c "import clamd; print(clamd.ClamdNetworkSocket('clamav', 3310).ping())"

# MongoDB health
docker exec mongo mongosh --eval "db.runCommand('ping')"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [ClamAV](https://www.clamav.net/) - Open source antivirus engine
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [MongoDB](https://www.mongodb.com/) - Document database
- [Docker](https://www.docker.com/) - Containerization platform

## 📞 Support

If you have any questions or need help with deployment, please:

1. Check the [troubleshooting section](#-troubleshooting)
2. Search [existing issues](https://github.com/your-username/docker-antivirus-scanner/issues)
3. Create a [new issue](https://github.com/your-username/docker-antivirus-scanner/issues/new)

---

**Made with ❤️ using Docker, FastAPI, ClamAV, and MongoDB**

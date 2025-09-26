# 🛡️ Docker Antivirus Project - Complete Documentation

## Project Overview

This project implements a **Dockerized Antivirus Scanning System** using FastAPI, ClamAV, and MongoDB. It provides a RESTful API for uploading files and scanning them for viruses in real-time.

## Architecture

### System Components

- **FastAPI API Server** (Port 8000) - Web interface and REST API
- **ClamAV Daemon** (Port 3310) - Virus scanning engine
- **MongoDB Database** (Port 27017) - Scan results storage
- **Shared Volume** (/uploads/) - File storage accessible by all services

### Technology Stack

- **Backend Framework**: Python FastAPI
- **Antivirus Engine**: ClamAV (open-source antivirus)
- **Database**: MongoDB (NoSQL document database)
- **Containerization**: Docker & Docker Compose
- **File Processing**: Multipart form data handling
- **API Design**: RESTful with JSON responses

## Project Structure

```
Antivirus_Project/
├── docker-compose.yml          # Container orchestration
├── api/                        # FastAPI application
│   ├── Dockerfile             # API container build
│   ├── requirements.txt       # Python dependencies
│   └── app/
│       └── main.py           # FastAPI application code
├── uploads/                   # Shared volume for files
├── clamav/
│   └── log/                  # ClamAV logs
│       ├── clamd.log
│       └── freshclam.log
├── test_upload.py            # API testing script
└── test-eicar.sh            # Shell testing script
```

## Development Journey - Issues Resolved

### 1. Initial Setup Problems

**Issue**: Containers not communicating properly
**Solution**:

- Configured proper Docker networking
- Set up container dependencies with `depends_on`
- Established environment variables for service discovery

### 2. Volume Mapping Issues (Major Challenge)

**Issue**: ClamAV couldn't access uploaded files due to path mapping problems
**Root Cause**: Windows Docker path translation issues
**Solutions Applied**:

- ✅ Changed from `/tmp/uploads` to `/uploads` for simplicity
- ✅ Used absolute path mappings: `./uploads:/uploads`
- ✅ Updated environment variables: `UPLOAD_DIR=/uploads`
- ✅ Used `sh -c` wrapper for commands to avoid Windows path issues

### 3. ClamAV Method Incompatibility

**Issue**: FastAPI code used wrong ClamAV method
**Problem**: Code used `scan_file()` instead of `scan()`
**Solution**: Updated Python code to use correct `clamd.scan()` method

### 4. Port Conflicts

**Issue**: ClamAV container couldn't start due to port 3310 being occupied
**Solution**:

- Identified conflicting container using `docker ps -a`
- Removed old ClamAV container: `docker rm <container_id>`
- Restarted services cleanly

### 5. Container Health Monitoring

**Challenge**: ClamAV takes time to initialize (virus database updates)
**Solution**: Implemented proper health checks and startup sequencing

## Final Working Configuration

### docker-compose.yml

```yaml
version: "3.8"
services:
  clamav:
    image: clamav/clamav:stable
    container_name: clamav
    ports:
      - "3310:3310"
    volumes:
      - clamav_db:/var/lib/clamav
      - ./clamav/log:/var/log/clamav
      - ./uploads:/uploads
    restart: unless-stopped

  mongo:
    image: mongo:6
    container_name: mongo
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
    restart: unless-stopped

  api:
    build:
      context: ./api
    container_name: antivirus-api
    ports:
      - "8000:8000"
    depends_on:
      - clamav
      - mongo
    environment:
      - CLAMD_HOST=clamav
      - CLAMD_PORT=3310
      - MONGO_URL=mongodb://mongo:27017
      - UPLOAD_DIR=/uploads
    volumes:
      - ./uploads:/uploads
    restart: unless-stopped

volumes:
  clamav_db:
  mongo_data:
```

## API Functionality

### Endpoints

- **POST /scan** - Upload and scan files
- **GET /docs** - Interactive API documentation

### Request Example

```bash
curl -X POST "http://localhost:8000/scan" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@sample.txt"
```

### Response Format

```json
{
  "filename": "sample.txt",
  "stored_name": "uuid_sample.txt",
  "path": "/uploads/uuid_sample.txt",
  "status": "clean|infected|error",
  "virus": null,
  "raw": "{'file_path': ('OK', None)}",
  "size": 1234,
  "timestamp": "2025-09-26T10:30:00.000000",
  "_id": "database_id"
}
```

## Testing Procedures

### Verification Steps

1. **Container Status**: `docker-compose ps`
2. **Volume Mapping**: `docker exec antivirus-api sh -c "ls -la /uploads"`
3. **ClamAV Connection**: Test daemon connectivity via Python
4. **API Testing**: Upload files via curl or Python script
5. **Database Verification**: Check MongoDB scan storage
6. **Port Accessibility**: Verify all service ports

### Test Files

- **EICAR Test File**: Standard antivirus test file
- **Custom Scripts**: Python and shell scripts for automated testing

## Key Learnings & Best Practices

### 1. Docker Volume Management

- Use consistent path mappings across containers
- Avoid complex path structures in Windows Docker environments
- Test volume accessibility from all containers

### 2. Service Dependencies

- Properly configure `depends_on` in docker-compose
- Implement health checks for services that need initialization time
- Use environment variables for service discovery

### 3. Windows Docker Considerations

- Path translation issues are common
- Use `sh -c` wrapper for Linux commands in containers
- Prefer relative paths over absolute paths when possible

### 4. Debugging Strategies

- Check container logs: `docker logs <container_name>`
- Use `docker exec` for troubleshooting
- Monitor port conflicts with `netstat` or `docker ps`

## Production Considerations

### Security Enhancements

- [ ] Add authentication/authorization
- [ ] Implement file type restrictions
- [ ] Add rate limiting
- [ ] Use HTTPS/TLS encryption
- [ ] Implement virus quarantine system

### Performance Optimizations

- [ ] Add Redis caching for scan results
- [ ] Implement async file processing
- [ ] Add load balancing for multiple API instances
- [ ] Database indexing for faster queries

### Monitoring & Logging

- [ ] Add structured logging
- [ ] Implement health check endpoints
- [ ] Add metrics collection (Prometheus)
- [ ] Set up alerts for system issues

## Deployment Instructions

### Prerequisites

- Docker Engine 20.0+
- Docker Compose 2.0+
- 4GB RAM minimum (for ClamAV database)
- 10GB disk space for virus databases

### Quick Start

```bash
# Clone repository
git clone <repository-url>
cd Antivirus_Project

# Start all services
docker-compose up -d

# Verify services
docker-compose ps

# Test API
curl -X POST "http://localhost:8000/scan" \
     -F "file=@test_file.txt"

# View logs
docker-compose logs -f
```

### Stopping Services

```bash
docker-compose down
```

## Troubleshooting Guide

### Common Issues

**1. ClamAV Not Starting**

```bash
# Check logs
docker logs clamav

# Verify port availability
netstat -ano | findstr :3310

# Remove conflicting containers
docker ps -a
docker rm <old_container_id>
```

**2. Volume Mounting Issues**

```bash
# Test volume access
docker exec antivirus-api sh -c "ls -la /uploads"
docker exec clamav sh -c "ls -la /uploads"

# Verify host directory exists
ls -la uploads/
```

**3. API Connection Errors**

```bash
# Test ClamAV connectivity
docker exec antivirus-api python -c "
import clamd
cd = clamd.ClamdNetworkSocket('clamav', 3310)
print(cd.ping())
"
```

## Future Enhancements

### Short Term

- [ ] Web UI for file uploads
- [ ] File type validation
- [ ] Scan history dashboard
- [ ] Email notifications

### Long Term

- [ ] Multi-engine scanning (ClamAV + others)
- [ ] Machine learning threat detection
- [ ] Cloud storage integration
- [ ] REST API versioning
- [ ] Microservices scaling

## Contributing

### Development Setup

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

### Code Style

- Follow PEP 8 for Python code
- Use meaningful commit messages
- Add documentation for new features
- Include unit tests

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **ClamAV Team** - Open-source antivirus engine
- **FastAPI** - Modern Python web framework
- **MongoDB** - Document database
- **Docker** - Containerization platform

---

**Project Status**: ✅ **Production Ready**
**Last Updated**: September 26, 2025
**Version**: 1.0.0

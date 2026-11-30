# Smart Platform
## Integrated Monitoring · Intelligent Analysis · Real-World Applications
An integrated, web-based platform combining Structural Health Monitoring (SHM), Global Navigation Satellite System (GNSS) technologies, and Unmanned Ground Vehicle (UGV) solutions for intelligent infrastructure monitoring, high-precision positioning, and autonomous mobile surveying.

The platform provides a unified environment for geospatial visualisation, sensor data acquisition, infrastructure monitoring, positioning and navigation, and intelligent data analysis.

## Overview

**Smart Platform** is designed to integrate three complementary technology solutions:

**SHM – Structural Health Monitoring**: Monitors the structural condition and dynamic response of infrastructure, supporting vibration analysis, damage detection, and condition assessment. Applications include bridges, buildings, and railway infrastructure.

**GNSS – High-Precision Positioning**: Provides precise positioning and deformation monitoring capabilities for geospatial applications. Applications include infrastructure deformation, building monitoring, landslide monitoring, and ground settlement assessment.

**UGV – Unmanned Ground Vehicle**: Supports autonomous mobile measurement, field surveying, remote data collection, and unmanned inspection, with high-precision positioning and navigation capabilities.

These three solutions are integrated through a common platform architecture, consisting of a web-based frontend and a modular backend API. The frontend provides interactive 3D geospatial visualisation, monitoring dashboards, data visualisation, and asset and sensor management, while the backend handles data processing, database management, and application services.

The platform adopts an extensible architecture to support the integration of multiple sensing technologies, monitoring systems, and analytical algorithms. Its broader objective is to provide a unified digital environment for infrastructure monitoring, geospatial measurement, and intelligent field operations.
## System Architecture

![Smart Platform Architecture](docs/images/smart-platform-architecture.png)
## Key Features
### Platform Overview

![SHM Platform Overview](docs/images/platform-overview.png)

### SHM-monitoring.png
![SHM-monitoring](docs/images/imu-monitoring.png)

### SHM Monitoring and Signal Analysis

![SHM Time Domain and FFT Analysis](docs/images/imu-analysis.png)

## Technology Stack

### Frontend
- Vue 3
- Vite
- CesiumJS
- JavaScript
- HTML / CSS

### Backend
- Python
- FastAPI
- RESTful APIs

### Databases
- PostgreSQL – structured data management
- InfluxDB – time-series monitoring data

### Development Tools
- Git & GitHub
- Visual Studio Code
- Python virtual environments

## Key Features

### 1. Geospatial Visualisation
- Interactive 3D globe based on CesiumJS
- Geospatial visualisation of infrastructure assets
- Foundation for location-based monitoring and asset management

### 2. Asset Management
- Infrastructure asset information management
- Asset-oriented monitoring platform structure
- Extensible asset data model

### 3. Sensor Data Management
- Sensor data retrieval through backend APIs
- IMU measurement data management
- Support for acceleration and angular velocity measurements

### 4. Monitoring Data Visualisation
- Monitoring data access through REST APIs
- Historical sensor data display
- Extensible interface for time-series visualisation and analysis

### 5. Extensible Data Analysis
Designed to support future integration of:

- Signal processing
- FFT-based frequency analysis
- Operational Modal Analysis (OMA)
- Structural vibration analysis
- Anomaly detection
- Structural condition assessment

## Repository Structure

```text
smart-platform/
│
├── cesium-shm/          # Frontend application
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── shm-api/             # Backend API
│   ├── routers/
│   ├── services/
│   ├── models/
│   ├── main.py
│   ├── requirements.txt
│   └── ...
│
└── README.md
```

## Getting Started

### Prerequisites

- Node.js
- Python 3.10+
- PostgreSQL
- InfluxDB (if time-series services are enabled)

### 1. Clone the repository

```bash
git clone https://github.com/XiaokangRao/smart-platform.git
cd smart-platform
```

### 2. Configure the Backend

```bash
cd shm-api
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables by copying `.env.example` to `.env` and updating the database connection settings.

### 3. Start the Backend

```bash
uvicorn main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs

### 4. Start the Frontend

Open another terminal:

```bash
cd cesium-shm
npm install
npm run dev
```

The frontend development server will be available at the URL provided by Vite, typically:

http://localhost:5173

## Development Status

This project is under active development.

Current development focuses on:

- Platform architecture and frontend navigation
- Cesium-based geospatial visualisation
- Backend API development
- PostgreSQL integration
- IMU monitoring data access and visualisation
- Integration of infrastructure assets and sensor information

Future development will focus on:

- Real-time monitoring dashboards
- Sensor and asset lifecycle management
- Advanced signal processing
- Structural modal identification
- Automated anomaly detection
- Structural health assessment and reporting

## Contributions

Contributions, suggestions, and feedback are welcome.

Please feel free to open an issue to discuss ideas, report bugs, or propose improvements.

## License

The licensing terms for this project are to be determined.

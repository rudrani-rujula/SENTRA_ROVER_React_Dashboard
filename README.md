# SENTRA ROVER – AI-Based Driver Safety and Monitoring System

SENTRA ROVER is an intelligent driver-safety project designed to monitor driver behavior, detect potential road hazards, and provide safety-related alerts through an integrated dashboard.

The project combines a React frontend, Python Flask backend, computer vision, and planned IoT sensor integration.

## Features and Modules

- **Overview Dashboard:** Centralized view of driver and vehicle safety information.
- **Driver Monitoring:** Facial landmark detection, eye aspect ratio (EAR), drowsiness detection, and head-pose-based distraction monitoring.
- **Alcohol Monitoring:** Alcohol detection module with simulation support and planned MQ-3 sensor integration.
- **Road Safety:** Road-scene analysis, object detection, lane-related monitoring, and hazard detection modules.
- **Emergency Center:** Emergency-related dashboard interface.
- **Analytics and Reports:** Safety information and event reporting.
- **Camera Integration:** Webcam-based monitoring using OpenCV and MediaPipe.

## Technology Stack

### Frontend
- React.js
- Vite
- JavaScript
- CSS

### Backend
- Python
- Flask
- Flask-CORS
- OpenCV
- MediaPipe
- YOLO

### Planned Hardware Integration
- ESP32
- MQ-3 Alcohol Sensor
- MQTT Communication

## Project Structure

```text
SENTRA_ROVER_React_Dashboard/
│
├── backend/
│   ├── additional_ai/
│   ├── database/
│   ├── driver_monitoring/
│   ├── models/
│   ├── main.py
│   └── requirements.txt
│
├── src/
│   ├── App.jsx
│   ├── main.jsx
│   └── styles.css
│
├── index.html
├── package.json
├── package-lock.json
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites
- Python installed
- Node.js LTS installed
- Git installed

### 1. Clone the Repository

```bash
git clone https://github.com/rudrani-rujula/SENTRA_ROVER_React_Dashboard.git
cd SENTRA_ROVER_React_Dashboard
```

### 2. Setup Frontend

```bash
npm install
npm run dev
```

Open the local URL provided by Vite, usually:

`http://localhost:5173`

### 3. Setup Backend

Open another terminal:

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask backend:

```bash
python main.py
```

Use the backend URL and API configuration defined by the project.

## Demo Access

The current frontend prototype accepts any non-empty email and password through its simulated login interface.

This is demonstration authentication only, not production-ready user authentication.

## Important Disclaimer

Some readings, charts, alerts, map positions, and sensor values may be simulated or illustrative.

Hardware-dependent functionality requires the appropriate physical sensors and ESP32 integration. Camera and AI functionality require the relevant software, models, and camera permissions.

SENTRA ROVER is an academic development project and must not be used as a substitute for certified vehicle safety systems or real emergency services.

## Future Development

- Physical ESP32 integration.
- MQ-3 alcohol sensor integration.
- MQTT-based sensor communication.
- Improved AI-based road hazard detection.
- Advanced driver behavior analysis.
- Persistent safety event storage and reporting.
- Secure authentication and role-based access control.

## Project Status

Under development – features are being implemented and integrated progressively.

---

**SENTRA ROVER – Towards Smarter and Safer Driving.**
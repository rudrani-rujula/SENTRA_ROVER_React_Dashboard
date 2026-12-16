# SENTRA ROVER Dashboard (React + Vite)

A responsive frontend prototype for the SENTRA ROVER driver-safety capstone.

## Included screens
- Login (simulated demo login)
- Overview dashboard
- Driver monitoring
- Alcohol sensor monitoring
- Road safety
- Emergency center
- Analytics and reports

## Run locally
1. Install Node.js (LTS).
2. Extract this ZIP.
3. Open a terminal in the project folder.
4. Run `npm install`
5. Run `npm run dev`
6. Open the local URL printed by Vite (usually http://localhost:5173).

## Demo access
The login form accepts any non-empty email and password. This is frontend-only demonstration authentication.

## Important
All readings, charts, map position, camera visuals and alerts are illustrative demo data. No real camera, ESP32, MQ-series sensor, GPS, backend, emergency service or vehicle actuator is connected. Do not use this prototype to make real driving or emergency decisions.

## Suggested next integration steps
- Add a FastAPI backend for AI inference results.
- Send ESP32 telemetry through MQTT.
- Store timestamped events in MySQL.
- Replace simulated camera panels with a permission-controlled video stream.
- Implement real authentication and role-based access before deployment.

# EdgeSight Analytics

A professional real-time pedestrian analytics dashboard for NVIDIA Jetson Edge AI devices.

![Dashboard Preview](docs/dashboard-preview.png)

## Features

- **Real-time Dashboard** - Live monitoring of pedestrian detection with active count, total detected, gender distribution, and FPS
- **Traffic Trend Charts** - Visualize traffic patterns by minute, hour, day, month, or year
- **Live Feed** - Real-time event stream showing each detected person with ID and gender
- **AI Analysis** - Generate intelligent reports analyzing traffic patterns, peak times, and anomalies
- **Multi-language Support** - English, Croatian (Hrvatski), and German (Deutsch)
- **Simulation Mode** - Test the dashboard without a connected Jetson device
- **Secure Authentication** - JWT-based user authentication
- **Device Management** - Connect and manage multiple Jetson devices

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Database ORM with SQLite
- **JWT Authentication** - Secure token-based auth
- **WebSocket** - Real-time data streaming
- **Paho MQTT** - Device communication (optional)

### Frontend
- **Svelte** - Reactive UI framework
- **Chart.js** - Beautiful, responsive charts
- **Vite** - Fast development server

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

### Installation

1. **Clone or copy the project**
   ```bash
   cd edgesight-analytics
   ```

2. **Run the startup script** (Mac/Linux)
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

   Or manually:

   **Backend:**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python3 main.py
   ```

   **Frontend (new terminal):**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Open your browser**
   - Dashboard: http://localhost:5173
   - API Docs: http://localhost:8000/docs

### First Login

1. Enter any username (e.g., "Levi")
2. Enter a device ID (e.g., "jetson-orin-1")
3. Click "Connect System"

The system will auto-register your account and connect to the device.

## Using Simulation Mode

Since you may not have a Jetson device connected, use Simulation Mode to test the dashboard:

1. After logging in, click **"Start Sim"** in the top right
2. The system will generate random detection events
3. Watch the charts, stats, and live feed update in real-time
4. Click **"Generate AI Report"** to see an analysis of the simulated data
5. Click **"Stop Sim"** to end simulation

## Connecting to a Real Jetson Device

### On Your Jetson

1. Make sure your detection script outputs MQTT messages to:
   - Topic: `people-counter/{device_id}/#`
   - Subtopics: `/status`, `/events`, `/statistics`

2. Configure your MQTT broker (e.g., Mosquitto) with WebSocket support on port 9001

### In the Dashboard

1. Update `backend/.env` with your MQTT broker details:
   ```
   MQTT_BROKER=your-jetson-ip
   MQTT_PORT=1883
   ```

2. Log in with the same `device_id` your Jetson is publishing to

## Project Structure

```
edgesight-analytics/
├── backend/
│   ├── main.py           # FastAPI application
│   ├── models.py         # Database models
│   ├── schemas.py        # Pydantic schemas
│   ├── auth.py           # JWT authentication
│   ├── database.py       # SQLAlchemy setup
│   ├── mqtt_client.py    # MQTT integration
│   ├── config.py         # Configuration
│   └── requirements.txt  # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── App.svelte              # Main app component
│   │   ├── main.js                 # Entry point
│   │   ├── routes/
│   │   │   ├── Login.svelte        # Login/register page
│   │   │   ├── Dashboard.svelte    # Main dashboard
│   │   │   └── Analytics.svelte    # Analytics page
│   │   └── lib/
│   │       ├── api.js              # API client
│   │       ├── components/         # UI components
│   │       ├── stores/             # Svelte stores
│   │       └── i18n/               # Translations
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── start.sh              # Startup script
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Devices
- `POST /api/devices/connect` - Connect to a device
- `GET /api/devices` - List user's devices

### Statistics
- `GET /api/statistics/{device_id}/current` - Current stats
- `GET /api/statistics/{device_id}/chart?time_range=minute` - Chart data

### Events
- `GET /api/events/{device_id}/recent` - Recent detection events

### Reports
- `POST /api/reports/{device_id}/generate` - Generate AI report

### Simulation
- `POST /api/simulation/{device_id}/start` - Start simulation
- `POST /api/simulation/{device_id}/stop` - Stop simulation
- `POST /api/simulation/{device_id}/event` - Generate random event

## Language Support

Change language using the language selector:
- **EN** - English
- **HR** - Croatian (Hrvatski)
- **DE** - German (Deutsch)

## Production Deployment

1. **Change the secret key** in `backend/.env`:
   ```
   SECRET_KEY=your-very-secure-random-key-here
   ```

2. **Build the frontend**:
   ```bash
   cd frontend
   npm run build
   ```

3. **Deploy with a production server** (e.g., Gunicorn + Nginx)

## Troubleshooting

### "Connection Error" on login
- Make sure the backend is running on port 8000
- Check the browser console for CORS errors

### Charts not updating
- Ensure WebSocket connection is established
- Check browser console for WebSocket errors
- Try refreshing the page

### Simulation not generating events
- Click "Stop Sim" then "Start Sim" again
- Check browser console for API errors

## License

MIT License - feel free to use this for your commercial products!

---

Built with ❤️ for Edge AI analytics

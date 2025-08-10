# Server Startup Scripts

This directory contains PowerShell scripts for starting the application servers.

## Available Scripts
- `start_backend.ps1` - Start the FastAPI backend server
- `start_frontend.ps1` - Start the Vue.js frontend development server
- `start_system.ps1` - Start both backend and frontend servers

## Usage

### Start Individual Servers
```powershell
# Start backend only
.\tools\server-startup\start_backend.ps1

# Start frontend only
.\tools\server-startup\start_frontend.ps1
```

### Start Complete System
```powershell
# Start both backend and frontend
.\tools\server-startup\start_system.ps1
```

## Server Configuration

### Backend Server
- **Port**: 8000
- **Host**: 0.0.0.0 (all interfaces)
- **Reload**: Enabled for development
- **API Documentation**: http://127.0.0.1:8000/docs

### Frontend Server
- **Port**: 3000
- **Host**: localhost
- **Hot Reload**: Enabled
- **Proxy**: API requests forwarded to backend

## Access Points

After starting the servers:
- **Frontend Application**: http://localhost:3000
- **Backend API**: http://127.0.0.1:8000
- **API Documentation**: http://127.0.0.1:8000/docs

## Requirements

- PowerShell 5.0+
- Python 3.11+ with uvicorn
- Node.js 18+ with npm
- All dependencies installed (see requirements.txt and package.json)

## Troubleshooting

### Common Issues
1. **Port Already in Use**: Check if servers are already running
2. **Module Not Found**: Ensure virtual environment is activated
3. **Permission Denied**: Run PowerShell as Administrator if needed

### Logs
- Backend logs appear in the PowerShell console
- Frontend logs appear in the browser console and terminal
- Application logs are saved to `logs/` directory

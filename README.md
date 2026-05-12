# Postlight

Modern, lightweight API testing tool - A fast, privacy-first alternative to Postman.

## Features

- Modern dark UI (like Postman/Insomnia)
- Privacy-first: All data stored locally
- Save & organize requests in collections
- Environment variables (dev/staging/prod)
- Export to curl, Python, JavaScript, Node.js
- Syntax highlighting for JSON
- Keyboard shortcuts for speed
- Responsive design

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+

### Installation & Running

**Windows:**
```batch
start.bat
```

**Mac/Linux:**
```bash
chmod +x start.sh
./start.sh
```

**Or manually:**
```bash
# Install Python dependencies
pip install -r postlight/backend/requirements.txt

# Install frontend dependencies
cd postlight/frontend
npm install
cd ../..

# Start the app
python start.py
```

The app will be available at:
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## Development

### Backend (FastAPI)
```bash
cd postlight/backend
uvicorn main:app --reload --port 8000
```

### Frontend (React + Vite)
```bash
cd postlight/frontend
npm run dev
```

## Project Structure

```
postlight/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── models.py            # Pydantic models
│   ├── request_handler.py   # HTTP request logic
│   ├── storage.py           # JSON storage
│   └── exporter.py          # Code export
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── RequestPanel.tsx
│   │   │   ├── ResponsePanel.tsx
│   │   │   └── ...
│   │   ├── store/
│   │   └── api/
│   └── package.json
├── start.py                 # Start both servers
├── start.bat                # Windows launcher
└── start.sh                 # Unix launcher
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Send request |
| `Ctrl+S` | Save request |
| `Ctrl+N` | New request |
| `Ctrl+E` | Export |
| `Escape` | Close modal |

## Tech Stack

**Backend:**
- FastAPI
- Pydantic
- Requests

**Frontend:**
- React 19
- TypeScript
- Vite
- Tailwind CSS
- Zustand (state)
- Framer Motion (animations)

## License

MIT

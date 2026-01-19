# Frontend - Certificate Verification System

React + Vite frontend for the Intelligent Certificate Verification System.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ installed
- Backend API running on `http://localhost:8000`

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Build for Production

```bash
# Build production bundle
npm run build

# Preview production build
npm run preview
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── UploadForm.jsx   # File upload form
│   │   ├── ResultsDashboard.jsx  # Results display
│   │   ├── StatusCard.jsx  # Individual check status
│   │   └── CheckDetails.jsx # Detailed check information
│   ├── services/
│   │   └── api.js          # API service (axios)
│   ├── App.jsx             # Main app component
│   ├── main.jsx            # Entry point
│   └── index.css           # Global styles
├── index.html              # HTML template
├── vite.config.js          # Vite configuration
└── package.json            # Dependencies
```

## 🎨 Features

- **File Upload**: Drag-and-drop or click to upload certificates
- **Category Selection**: Choose certificate category
- **Real-time Verification**: Upload and get instant results
- **Results Dashboard**: 
  - Overall status and risk score
  - Extracted fields display
  - Four verification checks with details
  - Evidence images (if available)
- **Responsive Design**: Works on desktop and mobile

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `frontend` directory:

```env
VITE_API_BASE_URL=http://localhost:8000
```

### API Proxy

The Vite config includes a proxy for API calls. All `/api/*` requests are proxied to `http://localhost:8000`.

## 📚 Components

### UploadForm
- File input with preview
- Category dropdown
- File validation (type, size)
- Error handling

### ResultsDashboard
- Overall status display
- Risk score visualization
- Extracted fields grid
- Four status cards (expandable)

### StatusCard
- Color-coded status badges
- Expandable details
- Click to view details

### CheckDetails
- Category: Predicted category, confidence, SHAP tokens
- Identity: Validation checks, explanations
- Forgery: QR, logo, signature, evidence images
- Expiry: Dates, days remaining, rule applied

## 🧪 Testing

1. Start backend: `cd backend && uvicorn app.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Open browser: `http://localhost:5173`
4. Upload a certificate and verify results

## 🐛 Troubleshooting

### CORS Errors
- Ensure backend CORS is configured correctly
- Check `backend/app/core/settings.py` for `cors_origins`

### API Connection Failed
- Verify backend is running on `http://localhost:8000`
- Check `VITE_API_BASE_URL` in `.env` file

### Build Errors
- Run `npm install` to ensure all dependencies are installed
- Check Node.js version (requires 18+)

## 📝 Notes

- The frontend uses React hooks for state management
- Axios is used for API calls
- CSS modules are used for styling
- Responsive design with mobile support

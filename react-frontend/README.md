# StrikeSense - UFC Fight Prediction Frontend

A professional React-based frontend for the StrikeSense UFC fight outcome prediction system using AI ensemble models.

## Features

- 🥊 **Fight Prediction**: Select two fighters and get AI-powered predictions
- 📊 **Analytics Dashboard**: View model-wise confidence analysis for predictions
- 📈 **Fighter Statistics**: Track fighter win rates based on AI predictions
- 📜 **Prediction History**: Browse all past predictions with detailed metrics
- 🎨 **Professional UI**: Dark theme with glassmorphism design

## Technology Stack

- **React 18** - UI framework
- **React Router** - Client-side routing
- **Axios** - HTTP client for API calls
- **Chart.js** - Data visualization
- **Custom CSS** - Professional dark theme styling

## Prerequisites

- Node.js 14.0 or higher
- npm 6.0 or higher
- Backend API running on http://localhost:8000

## Installation

1. **Navigate to the frontend directory**:
   ```bash
   cd react-frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Ensure backend is running**:
   The backend API should be accessible at `http://localhost:8000`
   
   If not running, start it from the backend directory:
   ```bash
   cd backend
   python run.py
   ```

## Running the Application

### Development Mode

```bash
npm start
```

This will:
- Start the React development server on http://localhost:3000
- Enable hot-reload for code changes
- Open the app in your default browser

### Production Build

```bash
npm run build
```

Creates an optimized production build in the `build` folder.

## Project Structure

```
react-frontend/
├── public/
│   └── index.html              # Main HTML file
├── src/
│   ├── components/
│   │   ├── Navbar.js           # Navigation bar
│   │   └── Navbar.css          # Navbar styles
│   ├── pages/
│   │   ├── Dashboard.js        # Fight prediction page
│   │   ├── Dashboard.css
│   │   ├── History.js          # Prediction history
│   │   ├── History.css
│   │   ├── Analytics.js        # Model-wise analytics
│   │   ├── Analytics.css
│   │   ├── FighterAnalytics.js # Fighter statistics
│   │   └── FighterAnalytics.css
│   ├── services/
│   │   └── api.js              # API integration
│   ├── App.js                  # Main app component
│   ├── App.css                 # App styles
│   ├── index.js                # React entry point
│   └── index.css               # Global styles
├── package.json                # Dependencies
└── README.md                   # This file
```

## API Integration

The frontend connects to the backend API at `http://localhost:8000/api/v1`.

### Available Endpoints

- **POST /predict** - Make a fight prediction
- **GET /predictions/history** - Get prediction history
- **GET /predictions/stats** - Get statistics
- **GET /fighters** - List available fighters
- **GET /fighters/search** - Search fighters
- **GET /models** - Get model information

## Design Details

### Color Palette

The application uses a professional dark theme with a modern gradient background:

- **Primary**: Blue (#3b82f6) - Main actions and accents
- **Secondary**: Purple (#8b5cf6) - Secondary elements
- **Accent**: Cyan (#06b6d4) - Highlights
- **Background**: Dark Navy (#0f172a) - Main background
- **Text**: Light Slate (#f8fafc) - Primary text

### Components

- **Cards**: Glass-morphism effect with blurred backgrounds
- **Buttons**: Gradient backgrounds with smooth hover effects
- **Charts**: Custom styled bar charts with professional colors
- **Inputs**: Dark themed with blue focus states

## Customization

### API Base URL

To change the API base URL, edit `src/services/api.js`:

```javascript
const API_BASE = 'http://your-api-url:8000/api/v1';
```

### Colors

To customize colors, edit the CSS variables in `src/App.css`:

```css
:root {
  --primary: #3b82f6;
  --secondary: #8b5cf6;
  /* ... other colors ... */
}
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Modern mobile browsers

## Troubleshooting

### Backend Connection Error

If you see "Failed to load fighters list" or "Backend not running":

1. Ensure backend is running: `python backend/run.py`
2. Check backend is on http://localhost:8000
3. Clear browser cache and reload

### CORS Issues

The backend is configured to accept requests from all origins. If CORS errors occur:

1. Verify backend CORS configuration in `backend/main.py`
2. Ensure backend is running with proper CORS headers

### Chart Not Loading

- Check browser console for errors
- Ensure Chart.js is properly installed: `npm install chart.js react-chartjs-2`

## Performance Tips

- The app caches fighter list in memory for faster searches
- Predictions are paginated (20 per page in history)
- Charts are optimized with responsive sizing

## License

This project is part of the StrikeSense application.

## Support

For issues or questions, check the main project documentation in the workspace root.

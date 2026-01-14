import React, { useState, useEffect } from 'react';
import { getPredictionHistory } from '../services/api';
import { MdError } from 'react-icons/md';
import { BiLineChart } from 'react-icons/bi';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import './Analytics.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

export default function Analytics() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadPredictions();
  }, []);

  const loadPredictions = async () => {
    try {
      setLoading(true);
      const response = await getPredictionHistory(0, 200);
      setPredictions(response.data.predictions || []);
      setError('');
    } catch (err) {
      console.error('Failed to load predictions:', err);
      setError('Failed to load analytics data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="content">
        <div className="center-column">
          <h1 className="page-title">Prediction Analytics</h1>
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading analytics...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="content">
        <div className="center-column">
          <h1 className="page-title">Prediction Analytics</h1>
          <div className="error-message">
            <MdError />
            {error}
          </div>
        </div>
      </div>
    );
  }

  if (predictions.length === 0) {
    return (
      <div className="content">
        <div className="center-column">
          <h1 className="page-title">Prediction Analytics</h1>
          <div className="empty-state">
            <div className="empty-icon"><BiLineChart /></div>
            <h3>No Analytics Available</h3>
            <p>Make predictions to see model-wise analytics</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="content">
      <div className="center-column">
        <h1 className="page-title">Prediction Analytics</h1>
        <p className="page-subtitle">
          Model-wise confidence analysis for each prediction
        </p>

        <div className="analytics-grid">
          {predictions.slice().reverse().map((prediction, idx) => (
            <div key={idx} className="analytics-card">
              <div className="chart-header">
                <h3>
                  {prediction.fighter1} vs {prediction.fighter2}
                </h3>
                <div className="chart-meta">
                  <span className="winner-badge">
                    Winner: <strong>{prediction.predicted_winner}</strong>
                  </span>
                  <span className="confidence-badge">
                    {(prediction.confidence * 100).toFixed(1)}%
                  </span>
                </div>
              </div>

              <div className="chart-container">
                <Bar
                  data={{
                    labels: Object.keys(prediction.model_votes || {}),
                    datasets: [
                      {
                        label: 'Fighter 1 Confidence',
                        data: Object.values(prediction.model_votes || {}).map(v => v * 100),
                        backgroundColor: 'rgba(59, 130, 246, 0.6)',
                        borderColor: 'rgba(59, 130, 246, 1)',
                        borderWidth: 2,
                      },
                      {
                        label: 'Fighter 2 Confidence',
                        data: Object.values(prediction.model_votes || {}).map(v => (1 - v) * 100),
                        backgroundColor: 'rgba(139, 92, 246, 0.6)',
                        borderColor: 'rgba(139, 92, 246, 1)',
                        borderWidth: 2,
                      },
                    ],
                  }}
                  options={{
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                      legend: {
                        labels: {
                          color: '#cbd5f5',
                          font: {
                            size: 13,
                            weight: '600',
                          },
                        },
                      },
                    },
                    scales: {
                      y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                          color: '#94a3b8',
                          callback: function (value) {
                            return value + '%';
                          },
                        },
                        grid: {
                          color: 'rgba(59, 130, 246, 0.1)',
                          borderColor: 'rgba(59, 130, 246, 0.2)',
                        },
                      },
                      x: {
                        ticks: {
                          color: '#94a3b8',
                        },
                        grid: {
                          color: 'rgba(59, 130, 246, 0.05)',
                          borderColor: 'rgba(59, 130, 246, 0.2)',
                        },
                      },
                    },
                  }}
                />
              </div>

              <div className="chart-stats">
                <div className="stat-item">
                  <span className="stat-label">Fighter 1 Probability</span>
                  <span className="stat-value">{(prediction.fighter1_prob * 100).toFixed(1)}%</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Fighter 2 Probability</span>
                  <span className="stat-value">{(prediction.fighter2_prob * 100).toFixed(1)}%</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

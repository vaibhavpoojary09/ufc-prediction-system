import React, { useState, useEffect } from 'react';
import { getPredictionHistory } from '../services/api';
import { MdError } from 'react-icons/md';
import { GiBoxingGlove } from 'react-icons/gi';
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
import './FighterAnalytics.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

export default function FighterAnalytics() {
  const [chartData, setChartData] = useState(null);
  const [stats, setStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    try {
      setLoading(true);
      const response = await getPredictionHistory(0, 500);
      const predictions = response.data.predictions || [];

      const fighterStats = {};

      predictions.forEach((p) => {
        const { fighter1, fighter2, predicted_winner } = p;

        if (!fighterStats[fighter1]) {
          fighterStats[fighter1] = { total: 0, wins: 0 };
        }
        if (!fighterStats[fighter2]) {
          fighterStats[fighter2] = { total: 0, wins: 0 };
        }

        fighterStats[fighter1].total++;
        fighterStats[fighter2].total++;

        if (predicted_winner === fighter1) {
          fighterStats[fighter1].wins++;
        } else if (predicted_winner === fighter2) {
          fighterStats[fighter2].wins++;
        }
      });

      setStats(fighterStats);

      const fighters = Object.keys(fighterStats)
        .sort((a, b) => fighterStats[b].total - fighterStats[a].total)
        .slice(0, 15);

      const winRates = fighters.map((f) => {
        const stat = fighterStats[f];
        return stat.total > 0 ? (stat.wins / stat.total) * 100 : 0;
      });

      setChartData({
        labels: fighters,
        datasets: [
          {
            label: 'Win Rate (%)',
            data: winRates,
            backgroundColor: [
              'rgba(16, 185, 129, 0.6)',
              'rgba(59, 130, 246, 0.6)',
              'rgba(139, 92, 246, 0.6)',
              'rgba(6, 182, 212, 0.6)',
              'rgba(245, 158, 11, 0.6)',
            ],
            borderColor: [
              'rgb(16, 185, 129)',
              'rgb(59, 130, 246)',
              'rgb(139, 92, 246)',
              'rgb(6, 182, 212)',
              'rgb(245, 158, 11)',
            ],
            borderWidth: 2,
          },
        ],
      });

      setError('');
    } catch (err) {
      console.error('Failed to load analytics:', err);
      setError('Failed to load fighter analytics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="content">
        <div className="center-column">
          <h1 className="page-title">Fighter Analytics</h1>
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading fighter analytics...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="content">
        <div className="center-column">
          <h1 className="page-title">Fighter Analytics</h1>
          <div className="error-message">
            <MdError />
            {error}
          </div>
        </div>
      </div>
    );
  }

  if (!chartData || chartData.labels.length === 0) {
    return (
      <div className="content">
        <div className="center-column">
          <h1 className="page-title">Fighter Analytics</h1>
          <div className="empty-state">
            <div className="empty-icon"><GiBoxingGlove /></div>
            <h3>No Fighter Data</h3>
            <p>Make predictions to see fighter win rate analytics</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="content">
      <div className="center-column">
        <h1 className="page-title">Fighter Analytics</h1>
        <p className="page-subtitle">
          Win-rate analysis based on AI predictions (Top 15 fighters)
        </p>

        <div className="analytics-container">
          <div className="chart-card">
            <h3 className="chart-title">Fighter Win Rates</h3>
            <div className="chart-wrapper">
              <Bar
                data={chartData}
                options={{
                  indexAxis: 'y',
                  responsive: true,
                  maintainAspectRatio: false,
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
                    x: {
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
                    y: {
                      ticks: {
                        color: '#cbd5f5',
                        font: {
                          size: 12,
                          weight: '600',
                        },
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
          </div>

          <div className="stats-grid">
            <h3 className="stats-title">Detailed Statistics</h3>
            {chartData.labels.slice(0, 10).map((fighter, idx) => {
              const stat = stats[fighter];
              return (
                <div key={idx} className="stat-card">
                  <div className="fighter-name">{fighter}</div>
                  <div className="stat-details">
                    <div className="stat-row">
                      <span className="stat-key">Total Predictions:</span>
                      <span className="stat-val">{stat.total}</span>
                    </div>
                    <div className="stat-row">
                      <span className="stat-key">Predicted Wins:</span>
                      <span className="stat-val">{stat.wins}</span>
                    </div>
                    <div className="stat-row">
                      <span className="stat-key">Win Rate:</span>
                      <span className="stat-val win-rate">
                        {stat.total > 0
                          ? ((stat.wins / stat.total) * 100).toFixed(1)
                          : 0}
                        %
                      </span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}

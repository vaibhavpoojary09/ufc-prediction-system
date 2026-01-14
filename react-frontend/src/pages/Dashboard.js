import React, { useState, useEffect } from 'react';
import { predictFight, listFighters, checkHealth, getWeightClasses, getFightersByWeightClass, searchFighters } from '../services/api';
import { GiCrossedSwords, GiBoxingGlove } from 'react-icons/gi';
import { MdError } from 'react-icons/md';
import { GiTrophy } from 'react-icons/gi';
import './Dashboard.css';

export default function Dashboard() {
  const [fighter1, setFighter1] = useState('');
  const [fighter2, setFighter2] = useState('');
  const [weightClass, setWeightClass] = useState('');
  const [weightClasses, setWeightClasses] = useState([]);
  const [fighters, setFighters] = useState([]);
  const [filteredFighters1, setFilteredFighters1] = useState([]);
  const [filteredFighters2, setFilteredFighters2] = useState([]);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadData = async () => {
      try {
        console.log('Checking backend health...');
        await checkHealth();
        console.log('Backend is healthy!');
        
        // Load weight classes
        const weightClassResponse = await getWeightClasses();
        setWeightClasses(weightClassResponse.data.weight_classes || []);
        
        // Load fighters
        const response = await listFighters(0, 100);
        console.log('API Response:', response);
        
        const fightersList = response.data.fighters || [];
        console.log('Fighters list:', fightersList);
        console.log('Fighters count:', fightersList.length);
        
        setFighters(fightersList);
        setError('');
      } catch (err) {
        console.error('Full error object:', err);
        let errorMsg = 'Failed to load fighters list.';
        
        if (err.message === 'Network Error' || err.code === 'ERR_NETWORK') {
          errorMsg = 'Cannot connect to backend. Make sure it\'s running on http://localhost:8000';
        } else if (err.response?.status === 503) {
          errorMsg = 'Backend services not initialized yet. Try refreshing in a moment.';
        } else if (err.response?.data?.detail) {
          errorMsg += ` ${err.response.data.detail}`;
        } else if (err.message) {
          errorMsg += ` ${err.message}`;
        }
        
        setError(errorMsg);
      }
    };

    loadData();
  }, []);

  const loadFightersByWeightClass = async (wc) => {
    try {
      console.log(`Loading fighters for weight class: ${wc}`);
      // Request 50 fighters to ensure at least 10 famous ones are available
      const response = await getFightersByWeightClass(wc, 0, 50);
      
      const fightersList = response.data.fighters || [];
      console.log('Weight class fighters:', fightersList);
      console.log(`Loaded ${fightersList.length} fighters from ${wc}`);
      
      setFighters(fightersList);
      setError('');
    } catch (err) {
      console.error('Error loading fighters by weight class:', err);
      setError(`Failed to load fighters for ${wc}`);
    }
  };

  useEffect(() => {
    if (weightClass) {
      loadFightersByWeightClass(weightClass);
    }
  }, [weightClass]);

  const handleFighter1Change = async (value) => {
    setFighter1(value);
    if (value.length >= 1) {
      try {
        // Use the search API to find fighters dynamically
        const response = await searchFighters(value);
        const fighters_list = response.data.fighters || [];
        // Extract just the names from the fighter objects
        const names = fighters_list.map(f => f.name || f).slice(0, 10);
        setFilteredFighters1(names);
      } catch (err) {
        console.error('Error searching fighters:', err);
        // Fallback to local filtering if search fails
        const filtered = fighters.filter(f =>
          f.toLowerCase().includes(value.toLowerCase())
        );
        setFilteredFighters1(filtered.slice(0, 10));
      }
    } else {
      setFilteredFighters1([]);
    }
  };

  const handleFighter2Change = async (value) => {
    setFighter2(value);
    if (value.length >= 1) {
      try {
        // Use the search API to find fighters dynamically
        const response = await searchFighters(value);
        const fighters_list = response.data.fighters || [];
        // Extract just the names from the fighter objects
        const names = fighters_list.map(f => f.name || f).slice(0, 10);
        setFilteredFighters2(names);
      } catch (err) {
        console.error('Error searching fighters:', err);
        // Fallback to local filtering if search fails
        const filtered = fighters.filter(f =>
          f.toLowerCase().includes(value.toLowerCase())
        );
        setFilteredFighters2(filtered.slice(0, 10));
      }
    } else {
      setFilteredFighters2([]);
    }
  };

  const handlePrediction = async (e) => {
    e.preventDefault();

    if (!fighter1.trim() || !fighter2.trim()) {
      setError('Please select both fighters');
      return;
    }

    if (fighter1.toLowerCase() === fighter2.toLowerCase()) {
      setError('Please select two different fighters');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await predictFight(fighter1, fighter2);
      setResult(response.data);
      setError('');
    } catch (err) {
      console.error('Prediction error:', err);
      setError(err.response?.data?.detail || 'Failed to make prediction');
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="content">
      <div className="center-column">
        <h1 className="page-title">Fight Prediction</h1>
        <p className="page-subtitle">
          Choose two fighters to predict the outcome using AI analysis
        </p>

        <form onSubmit={handlePrediction} className="predict-card">
          <div className="weight-class-selector">
            <label className="weight-class-label">
              <GiBoxingGlove className="weight-class-icon" />
              Filter by Weight Class
              {weightClass && `- ${fighters.length} fighters available`}
            </label>
            <select
              className="input"
              value={weightClass}
              onChange={(e) => setWeightClass(e.target.value)}
            >
              <option value="">All Weight Classes</option>
              {weightClasses.map((wc, idx) => (
                <option key={idx} value={wc}>{wc}</option>
              ))}
            </select>
          </div>

          <div className="fighters-container">
            <div className="fighter-input-group">
              <label>Fighter 1</label>
              <input
                type="text"
                className="input"
                placeholder="Search fighter..."
                value={fighter1}
                onChange={(e) => handleFighter1Change(e.target.value)}
                autoComplete="off"
              />
              {filteredFighters1.length > 0 && (
                <ul className="suggestions-list">
                  {filteredFighters1.map((f, idx) => (
                    <li
                      key={idx}
                      onClick={() => {
                        setFighter1(f);
                        setFilteredFighters1([]);
                      }}
                    >
                      {f}
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="vs-separator"><GiCrossedSwords /></div>

            <div className="fighter-input-group">
              <label>Fighter 2</label>
              <input
                type="text"
                className="input"
                placeholder="Search fighter..."
                value={fighter2}
                onChange={(e) => handleFighter2Change(e.target.value)}
                autoComplete="off"
              />
              {filteredFighters2.length > 0 && (
                <ul className="suggestions-list">
                  {filteredFighters2.map((f, idx) => (
                    <li
                      key={idx}
                      onClick={() => {
                        setFighter2(f);
                        setFilteredFighters2([]);
                      }}
                    >
                      {f}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-primary btn-predict"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner"></span>
                Predicting...
              </>
            ) : (
              <>Predict Winner</>
            )}
          </button>
        </form>

        {error && (
          <div className="error-message">
            <MdError />
            {error}
          </div>
        )}

        {result && (
          <div className="result-container">
            <div className="result-card">
              <div className="result-header">
                <h2>Prediction Result</h2>
              </div>

              <div className="result-matchup">
                <div className="fighter-name">{result.fighter1}</div>
                <div className="vs-text">vs</div>
                <div className="fighter-name">{result.fighter2}</div>
              </div>

              <div className="result-winner">
                <p className="winner-label">Predicted Winner:</p>
                <p className="winner-name"><GiTrophy /> {result.winner}</p>
              </div>

              <div className="confidence-section">
                <p className="confidence-label">
                  Overall Confidence: {(result.confidence * 100).toFixed(1)}%
                </p>
                <div className="confidence-bar-container">
                  <div
                    className="confidence-bar"
                    style={{
                      width: `${result.confidence * 100}%`,
                    }}
                  />
                </div>
              </div>

              <div className="probability-section">
                <div className="probability-item">
                  <span className="fighter-name">{result.fighter1}</span>
                  <div className="probability-value">
                    {(result.fighter1_prob * 100).toFixed(1)}%
                  </div>
                </div>
                <div className="probability-item">
                  <span className="fighter-name">{result.fighter2}</span>
                  <div className="probability-value">
                    {(result.fighter2_prob * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              {result.model_votes && (
                <div className="model-votes">
                  <p className="votes-label">Model Votes</p>
                  <div className="votes-display">
                    {JSON.stringify(result.model_votes).replace(/"/g, '')}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

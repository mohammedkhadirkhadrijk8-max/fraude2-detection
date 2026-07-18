/**
 * Sparkov Advanced Fraud Detection
 * Ultra-Modern Frontend with Credit Card Input
 * 3D Card Visualization | Real-time Risk Assessment | Advanced Analytics
 */

import React, { useState, useEffect, useRef } from 'react';
import './advanced-styles.css';

// ============================================================================
// 3D CREDIT CARD COMPONENT
// ============================================================================

const CreditCardVisualization = ({ cardData, isFlipped, onFlip }) => {
  const [rotation, setRotation] = useState({ x: 0, y: 0 });

  const handleMouseMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = (e.clientY - rect.top - rect.height / 2) / rect.height;
    const y = (e.clientX - rect.left - rect.width / 2) / rect.width;
    setRotation({ x: x * 20, y: y * 20 });
  };

  const getCardColor = () => {
    switch (cardData.cardType) {
      case 'VISA':
        return 'linear-gradient(135deg, #1434CB 0%, #0055FF 100%)';
      case 'MASTERCARD':
        return 'linear-gradient(135deg, #FF5F00 0%, #EB001B 100%)';
      case 'AMEX':
        return 'linear-gradient(135deg, #006FCF 0%, #00D4FF 100%)';
      case 'DISCOVER':
        return 'linear-gradient(135deg, #FF6000 0%, #FFB81C 100%)';
      default:
        return 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)';
    }
  };

  return (
    <div className="card-visualization-container" onMouseMove={handleMouseMove} onMouseLeave={() => setRotation({ x: 0, y: 0 })}>
      <div
        className={`card-3d ${isFlipped ? 'flipped' : ''}`}
        style={{
          transform: `rotateX(${rotation.x}deg) rotateY(${rotation.y}deg)`,
        }}
      >
        {/* Front of card */}
        <div className="card-face card-front" style={{ backgroundImage: getCardColor() }}>
          <div className="card-top">
            <div className="card-chip"></div>
            <div className="card-type">{cardData.cardType || 'CARD'}</div>
          </div>

          <div className="card-number">
            {cardData.maskedNumber || '•••• •••• •••• ••••'}
          </div>

          <div className="card-bottom">
            <div className="card-holder">
              <div className="card-label">CARDHOLDER NAME</div>
              <div className="card-name">{cardData.cardholderName?.toUpperCase() || 'YOUR NAME'}</div>
            </div>
            <div className="card-expiry">
              <div className="card-label">VALID THRU</div>
              <div className="card-date">
                {String(cardData.expiryMonth).padStart(2, '0')}/{String(cardData.expiryYear).slice(-2) || 'YY'}
              </div>
            </div>
          </div>

          <div className="card-hologram"></div>
        </div>

        {/* Back of card */}
        <div className="card-face card-back" style={{ backgroundImage: getCardColor() }}>
          <div className="card-stripe"></div>
          <div className="card-cvv">
            <div className="cvv-label">CVV</div>
            <div className="cvv-number">{cardData.cvv ? '***' : ''}</div>
          </div>
        </div>
      </div>

      <button className="card-flip-btn" onClick={onFlip}>
        {isFlipped ? '👁️ View Front' : '🔄 View Back'}
      </button>
    </div>
  );
};

// ============================================================================
// RISK GAUGE COMPONENT
// ============================================================================

const RiskGauge = ({ fraudProbability }) => {
  const percentage = fraudProbability * 100;
  const getRiskColor = () => {
    if (percentage > 70) return '#ff0000';
    if (percentage > 40) return '#ffaa00';
    return '#00ff00';
  };

  const getRiskText = () => {
    if (percentage > 70) return 'CRITICAL';
    if (percentage > 40) return 'WARNING';
    return 'SAFE';
  };

  return (
    <div className="risk-gauge">
      <svg viewBox="0 0 200 200" className="gauge-svg">
        {/* Background arc */}
        <circle cx="100" cy="100" r="90" fill="none" stroke="#1a1f3a" strokeWidth="15" />

        {/* Risk arc */}
        <circle
          cx="100"
          cy="100"
          r="90"
          fill="none"
          stroke={getRiskColor()}
          strokeWidth="15"
          strokeDasharray={`${(percentage / 100) * 565} 565`}
          className="gauge-arc"
        />

        {/* Center circle */}
        <circle cx="100" cy="100" r="60" fill="#0a0e27" />

        {/* Text */}
        <text x="100" y="95" textAnchor="middle" className="gauge-percentage">
          {percentage.toFixed(1)}%
        </text>
        <text x="100" y="115" textAnchor="middle" className="gauge-label">
          RISK
        </text>
      </svg>

      <div className="gauge-status" style={{ color: getRiskColor() }}>
        {getRiskText()}
      </div>
    </div>
  );
};

// ============================================================================
// RISK BREAKDOWN CHART
// ============================================================================

const RiskBreakdownChart = ({ riskBreakdown }) => {
  const factors = Object.entries(riskBreakdown || {}).sort(([, a], [, b]) => b - a);

  return (
    <div className="risk-breakdown">
      <h3>🎯 Risk Factor Breakdown</h3>
      <div className="breakdown-list">
        {factors.map(([factor, value]) => (
          <div key={factor} className="breakdown-item">
            <div className="factor-name">{factor.replace(/_/g, ' ').toUpperCase()}</div>
            <div className="factor-bar-container">
              <div
                className="factor-bar"
                style={{
                  width: `${value}%`,
                  backgroundColor: value > 70 ? '#ff0000' : value > 40 ? '#ffaa00' : '#00ff00',
                }}
              ></div>
            </div>
            <div className="factor-value">{value.toFixed(1)}%</div>
          </div>
        ))}
      </div>
    </div>
  );
};

// ============================================================================
// CARD INPUT FORM
// ============================================================================

const CreditCardForm = ({ onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    cardNumber: '',
    cardholderName: '',
    expiryMonth: '',
    expiryYear: '',
    cvv: '',
    amount: '',
    merchant: '',
    merchantCategory: 'general',
    latitude: '40.7128',
    longitude: '-74.0060',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value,
    });
  };

  const formatCardNumber = (value) => {
    const v = value.replace(/\s+/g, '').replace(/[^0-9]/gi, '');
    const matches = v.match(/\d{4,16}/g);
    const match = (matches && matches[0]) || '';
    const parts = [];

    for (let i = 0, len = match.length; i < len; i += 4) {
      parts.push(match.substring(i, i + 4));
    }

    if (parts.length) {
      return parts.join(' ');
    } else {
      return value;
    }
  };

  const handleCardNumberChange = (e) => {
    const formatted = formatCardNumber(e.target.value);
    setFormData({
      ...formData,
      cardNumber: formatted,
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <form className="card-form" onSubmit={handleSubmit}>
      <h2>🔐 Enter Card Details</h2>

      <div className="form-group">
        <label>Card Number</label>
        <input
          type="text"
          name="cardNumber"
          placeholder="1234 5678 9012 3456"
          value={formData.cardNumber}
          onChange={handleCardNumberChange}
          maxLength="19"
          required
        />
      </div>

      <div className="form-group">
        <label>Cardholder Name</label>
        <input
          type="text"
          name="cardholderName"
          placeholder="JOHN DOE"
          value={formData.cardholderName}
          onChange={handleChange}
          required
        />
      </div>

      <div className="form-row">
        <div className="form-group">
          <label>Expiry Month</label>
          <select name="expiryMonth" value={formData.expiryMonth} onChange={handleChange} required>
            <option value="">MM</option>
            {Array.from({ length: 12 }, (_, i) => (
              <option key={i + 1} value={i + 1}>
                {String(i + 1).padStart(2, '0')}
              </option>
            ))}
          </select>
        </div>
        <div className="form-group">
          <label>Expiry Year</label>
          <select name="expiryYear" value={formData.expiryYear} onChange={handleChange} required>
            <option value="">YY</option>
            {Array.from({ length: 20 }, (_, i) => {
              const year = new Date().getFullYear() + i;
              return (
                <option key={year} value={year}>
                  {year}
                </option>
              );
            })}
          </select>
        </div>
        <div className="form-group">
          <label>CVV</label>
          <input
            type="password"
            name="cvv"
            placeholder="•••"
            value={formData.cvv}
            onChange={handleChange}
            maxLength="4"
            required
          />
        </div>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label>Amount ($)</label>
          <input
            type="number"
            name="amount"
            placeholder="0.00"
            value={formData.amount}
            onChange={handleChange}
            step="0.01"
            min="0"
            required
          />
        </div>
        <div className="form-group">
          <label>Merchant</label>
          <input
            type="text"
            name="merchant"
            placeholder="Amazon, Walmart, etc."
            value={formData.merchant}
            onChange={handleChange}
            required
          />
        </div>
      </div>

      <div className="form-group">
        <label>Merchant Category</label>
        <select name="merchantCategory" value={formData.merchantCategory} onChange={handleChange}>
          <option value="general">General Shopping</option>
          <option value="online_shopping">Online Shopping</option>
          <option value="travel">Travel</option>
          <option value="entertainment">Entertainment</option>
          <option value="restaurant">Restaurant</option>
          <option value="gas_station">Gas Station</option>
          <option value="digital_goods">Digital Goods</option>
        </select>
      </div>

      <button type="submit" className="submit-btn" disabled={loading}>
        {loading ? '⏳ Analyzing...' : '🛡️ Check Fraud Risk'}
      </button>
    </form>
  );
};

// ============================================================================
// MAIN APP COMPONENT
// ============================================================================

export default function AdvancedApp() {
  const [cardData, setCardData] = useState({
    cardNumber: '',
    cardType: '',
    maskedNumber: '',
    cardholderName: '',
    expiryMonth: '',
    expiryYear: '',
    cvv: '',
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [isFlipped, setIsFlipped] = useState(false);
  const [history, setHistory] = useState([]);

  const handleFormSubmit = async (formData) => {
    setLoading(true);
    setError('');

    try {
      const response = await fetch('http://localhost:5000/api/detect-fraud', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.error || 'Error detecting fraud');
        return;
      }

      setCardData({
        cardNumber: formData.cardNumber,
        cardType: data.card_type,
        maskedNumber: data.masked_card,
        cardholderName: formData.cardholderName,
        expiryMonth: formData.expiryMonth,
        expiryYear: formData.expiryYear,
        cvv: formData.cvv,
      });

      setResult(data);
      setHistory([data, ...history.slice(0, 9)]);
    } catch (err) {
      setError('Failed to connect to server. Make sure backend is running.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="advanced-app">
      {/* Background animation */}
      <div className="animated-bg">
        <div className="gradient-sphere sphere-1"></div>
        <div className="gradient-sphere sphere-2"></div>
        <div className="gradient-sphere sphere-3"></div>
      </div>

      {/* Header */}
      <header className="advanced-header">
        <div className="header-content">
          <h1>🛡️ SPARKOV</h1>
          <p>Advanced Credit Card Fraud Detection System</p>
        </div>
        <div className="header-status">
          {result && (
            <div className={`status-badge ${result.risk_level.toLowerCase()}`}>
              {result.recommendation} • {result.confidence.toFixed(1)}% Confidence
            </div>
          )}
        </div>
      </header>

      <main className="advanced-main">
        {/* Left panel - Input form */}
        <div className="left-panel">
          <div className="panel-content">
            <CreditCardForm onSubmit={handleFormSubmit} loading={loading} />

            {error && (
              <div className="error-message">
                ⚠️ {error}
              </div>
            )}
          </div>
        </div>

        {/* Center panel - Card visualization */}
        <div className="center-panel">
          <CreditCardVisualization
            cardData={cardData}
            isFlipped={isFlipped}
            onFlip={() => setIsFlipped(!isFlipped)}
          />
        </div>

        {/* Right panel - Results */}
        <div className="right-panel">
          {result ? (
            <div className="results-container">
              {/* Risk gauge */}
              <div className="gauge-section">
                <RiskGauge fraudProbability={result.fraud_probability} />
              </div>

              {/* Recommendation */}
              <div className={`recommendation ${result.recommendation.toLowerCase()}`}>
                <div className="recommendation-icon">
                  {result.recommendation === 'APPROVE' && '✅'}
                  {result.recommendation === 'DENY' && '❌'}
                  {result.recommendation === 'MANUAL_REVIEW' && '⚠️'}
                </div>
                <div className="recommendation-text">{result.recommendation}</div>
              </div>

              {/* Transaction details */}
              <div className="transaction-details">
                <h3>📋 Transaction Details</h3>
                <div className="detail-row">
                  <span>Card Type:</span>
                  <strong>{result.card_type}</strong>
                </div>
                <div className="detail-row">
                  <span>Merchant:</span>
                  <strong>{result.merchant}</strong>
                </div>
                <div className="detail-row">
                  <span>Amount:</span>
                  <strong>${result.amount.toFixed(2)}</strong>
                </div>
                <div className="detail-row">
                  <span>Confidence:</span>
                  <strong>{result.confidence.toFixed(1)}%</strong>
                </div>
              </div>

              {/* Risk breakdown */}
              <RiskBreakdownChart riskBreakdown={result.risk_breakdown} />
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">🔍</div>
              <h3>No Analysis Yet</h3>
              <p>Enter card details and submit to analyze fraud risk</p>
            </div>
          )}
        </div>
      </main>

      {/* History panel */}
      {history.length > 0 && (
        <aside className="history-panel">
          <h3>📜 Recent Analyses</h3>
          <div className="history-list">
            {history.map((item, index) => (
              <div key={index} className={`history-item ${item.risk_level.toLowerCase()}`}>
                <div className="history-icon">
                  {item.recommendation === 'APPROVE' && '✅'}
                  {item.recommendation === 'DENY' && '❌'}
                  {item.recommendation === 'MANUAL_REVIEW' && '⚠️'}
                </div>
                <div className="history-info">
                  <div className="history-merchant">{item.merchant}</div>
                  <div className="history-time">${item.amount.toFixed(2)}</div>
                </div>
                <div className="history-risk">{item.fraud_percentage.toFixed(1)}%</div>
              </div>
            ))}
          </div>
        </aside>
      )}

      {/* Footer */}
      <footer className="advanced-footer">
        <p>🔐 All transactions are secure and encrypted | Built with Advanced ML</p>
      </footer>
    </div>
  );
}

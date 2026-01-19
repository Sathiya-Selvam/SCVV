/**
 * Status Card Component
 * 
 * Displays status for each verification check
 */

import './StatusCard.css';

export default function StatusCard({ title, status, onClick, isExpanded }) {
  const getStatusColor = (status) => {
    switch (status) {
      case 'correct':
      case 'pass':
      case 'valid':
        return '#4CAF50';
      case 'warning':
        return '#FF9800';
      case 'wrong':
      case 'fail':
      case 'expired':
      case 'invalid':
        return '#f44336';
      default:
        return '#757575';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'correct':
      case 'pass':
      case 'valid':
        return '✓';
      case 'warning':
        return '⚠';
      case 'wrong':
      case 'fail':
      case 'expired':
      case 'invalid':
        return '✗';
      default:
        return '?';
    }
  };

  return (
    <div
      className={`status-card ${isExpanded ? 'expanded' : ''}`}
      onClick={onClick}
      style={{ borderLeftColor: getStatusColor(status) }}
    >
      <div className="status-card-header">
        <h4>{title}</h4>
        <span className="status-badge" style={{ backgroundColor: getStatusColor(status) }}>
          {getStatusIcon(status)} {status?.toUpperCase() || 'UNKNOWN'}
        </span>
      </div>
      {isExpanded && (
        <div className="status-card-expand-icon">▼</div>
      )}
      {!isExpanded && (
        <div className="status-card-expand-icon">▶</div>
      )}
    </div>
  );
}

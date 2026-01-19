/**
 * Results Dashboard Component
 * 
 * Why this component exists:
 * - Academic: Shows data visualization and UI design
 * - Industry: Clear presentation of verification results
 */

import { useState } from 'react';
import './ResultsDashboard.css';
import StatusCard from './StatusCard';
import CheckDetails from './CheckDetails';

export default function ResultsDashboard({ result }) {
  const [expandedCheck, setExpandedCheck] = useState(null);

  if (!result) {
    return null;
  }

  const { checks, overall_status, risk_score, extracted_fields, certificate_id } = result;

  const getStatusColor = (status) => {
    switch (status) {
      case 'verified':
      case 'correct':
      case 'pass':
      case 'valid':
        return '#4CAF50';
      case 'warning':
        return '#FF9800';
      case 'rejected':
      case 'wrong':
      case 'fail':
      case 'expired':
      case 'invalid':
        return '#f44336';
      default:
        return '#757575';
    }
  };

  const getRiskColor = (score) => {
    if (score < 25) return '#4CAF50';
    if (score < 60) return '#FF9800';
    return '#f44336';
  };

  return (
    <div className="results-dashboard">
      <div className="dashboard-header">
        <h2>Verification Results</h2>
        <div className="overall-status" style={{ backgroundColor: getStatusColor(overall_status) }}>
          <span className="status-label">Status:</span>
          <span className="status-value">{overall_status.toUpperCase()}</span>
        </div>
        <div className="risk-score" style={{ borderColor: getRiskColor(risk_score) }}>
          <span className="risk-label">Risk Score:</span>
          <span className="risk-value">{risk_score}/100</span>
        </div>
      </div>

      {extracted_fields && (
        <div className="extracted-fields">
          <h3>Extracted Information</h3>
          <div className="fields-grid">
            {extracted_fields.name && (
              <div className="field-item">
                <span className="field-label">Name:</span>
                <span className="field-value">{extracted_fields.name}</span>
              </div>
            )}
            {extracted_fields.certificate_number && (
              <div className="field-item">
                <span className="field-label">Certificate Number:</span>
                <span className="field-value">{extracted_fields.certificate_number}</span>
              </div>
            )}
            {extracted_fields.issuing_authority && (
              <div className="field-item">
                <span className="field-label">Issuing Authority:</span>
                <span className="field-value">{extracted_fields.issuing_authority}</span>
              </div>
            )}
            {extracted_fields.issue_date && (
              <div className="field-item">
                <span className="field-label">Issue Date:</span>
                <span className="field-value">{extracted_fields.issue_date}</span>
              </div>
            )}
            {extracted_fields.expiry_date && (
              <div className="field-item">
                <span className="field-label">Expiry Date:</span>
                <span className="field-value">{extracted_fields.expiry_date}</span>
              </div>
            )}
          </div>
        </div>
      )}

      <div className="checks-section">
        <h3>Verification Checks</h3>
        <div className="checks-grid">
          <StatusCard
            title="Category Verification"
            status={checks.category_verification?.status}
            onClick={() => setExpandedCheck(expandedCheck === 'category' ? null : 'category')}
            isExpanded={expandedCheck === 'category'}
          />
          <StatusCard
            title="Identity Verification"
            status={checks.identity_verification?.status}
            onClick={() => setExpandedCheck(expandedCheck === 'identity' ? null : 'identity')}
            isExpanded={expandedCheck === 'identity'}
          />
          <StatusCard
            title="Forgery Detection"
            status={checks.forgery_detection?.status}
            onClick={() => setExpandedCheck(expandedCheck === 'forgery' ? null : 'forgery')}
            isExpanded={expandedCheck === 'forgery'}
          />
          <StatusCard
            title="Expiry Check"
            status={checks.expiry_check?.status}
            onClick={() => setExpandedCheck(expandedCheck === 'expiry' ? null : 'expiry')}
            isExpanded={expandedCheck === 'expiry'}
          />
        </div>

        {expandedCheck && (
          <CheckDetails
            checkType={expandedCheck}
            checkData={checks[expandedCheck === 'category' ? 'category_verification' : 
                              expandedCheck === 'identity' ? 'identity_verification' :
                              expandedCheck === 'forgery' ? 'forgery_detection' : 'expiry_check']}
            certificateId={certificate_id}
          />
        )}
      </div>
    </div>
  );
}

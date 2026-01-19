/**
 * Check Details Component
 * 
 * Shows detailed information for each verification check
 */

import './CheckDetails.css';

export default function CheckDetails({ checkType, checkData, certificateId }) {
  if (!checkData) {
    return <div className="check-details">No details available</div>;
  }

  const renderCategoryDetails = () => {
    return (
      <div className="check-details-content">
        <div className="detail-item">
          <span className="detail-label">Predicted Category:</span>
          <span className="detail-value">{checkData.predicted_category}</span>
        </div>
        {checkData.confidence !== undefined && (
          <div className="detail-item">
            <span className="detail-label">Confidence:</span>
            <span className="detail-value">{(checkData.confidence * 100).toFixed(1)}%</span>
          </div>
        )}
        {checkData.explanation && (
          <div className="detail-item">
            <span className="detail-label">Explanation:</span>
            <span className="detail-value">{checkData.explanation}</span>
          </div>
        )}
        {checkData.shap_top_tokens && checkData.shap_top_tokens.length > 0 && (
          <div className="detail-item">
            <span className="detail-label">Top Influential Words:</span>
            <div className="tokens-list">
              {checkData.shap_top_tokens.map((token, idx) => (
                <span key={idx} className="token-badge">
                  {token.token} ({token.value > 0 ? '+' : ''}{token.value.toFixed(3)})
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  const renderIdentityDetails = () => {
    return (
      <div className="check-details-content">
        {checkData.checks && (
          <div className="detail-item">
            <span className="detail-label">Validation Checks:</span>
            <ul className="checks-list">
              {Object.entries(checkData.checks).map(([key, value]) => (
                <li key={key}>
                  <span className={value ? 'check-pass' : 'check-fail'}>
                    {value ? '✓' : '✗'} {key.replace(/_/g, ' ')}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
        {checkData.explanation && (
          <div className="detail-item">
            <span className="detail-label">Explanation:</span>
            <span className="detail-value">{checkData.explanation}</span>
          </div>
        )}
      </div>
    );
  };

  const renderForgeryDetails = () => {
    return (
      <div className="check-details-content">
        {checkData.qr && (
          <div className="detail-item">
            <span className="detail-label">QR Code:</span>
            <span className="detail-value">
              {checkData.qr.detected ? (
                checkData.qr.valid ? '✓ Detected and Valid' : '✗ Detected but Invalid'
              ) : 'Not Detected'}
            </span>
            {checkData.qr.explanation && (
              <p className="detail-explanation">{checkData.qr.explanation}</p>
            )}
          </div>
        )}
        {checkData.logo_signature && (
          <>
            <div className="detail-item">
              <span className="detail-label">Logo:</span>
              <span className="detail-value">
                {checkData.logo_signature.logo?.detected ? (
                  `✓ Detected (${(checkData.logo_signature.logo.confidence * 100).toFixed(1)}% confidence)`
                ) : '✗ Not Detected'}
              </span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Signature:</span>
              <span className="detail-value">
                {checkData.logo_signature.signature?.detected ? (
                  checkData.logo_signature.signature.verified === true ? '✓ Verified' :
                  checkData.logo_signature.signature.verified === false ? '✗ Verification Failed' :
                  '⚠ Detected but Not Verified'
                ) : '✗ Not Detected'}
              </span>
            </div>
          </>
        )}
        {checkData.evidence_paths && checkData.evidence_paths.overlay_image && (
          <div className="detail-item">
            <span className="detail-label">Evidence Image:</span>
            <img
              src={`http://localhost:8000${checkData.evidence_paths.overlay_image}`}
              alt="Evidence overlay"
              className="evidence-image"
            />
          </div>
        )}
        {checkData.explanation && (
          <div className="detail-item">
            <span className="detail-label">Explanation:</span>
            <span className="detail-value">{checkData.explanation}</span>
          </div>
        )}
      </div>
    );
  };

  const renderExpiryDetails = () => {
    return (
      <div className="check-details-content">
        {checkData.issue_date && (
          <div className="detail-item">
            <span className="detail-label">Issue Date:</span>
            <span className="detail-value">{checkData.issue_date}</span>
          </div>
        )}
        {checkData.expiry_date && (
          <div className="detail-item">
            <span className="detail-label">Expiry Date:</span>
            <span className="detail-value">{checkData.expiry_date}</span>
          </div>
        )}
        {checkData.days_remaining !== undefined && checkData.days_remaining !== null && (
          <div className="detail-item">
            <span className="detail-label">Days Remaining:</span>
            <span className="detail-value">{checkData.days_remaining} days</span>
          </div>
        )}
        {checkData.rule_fired && (
          <div className="detail-item">
            <span className="detail-label">Rule Applied:</span>
            <span className="detail-value">{checkData.rule_fired}</span>
          </div>
        )}
        {checkData.explanation && (
          <div className="detail-item">
            <span className="detail-label">Explanation:</span>
            <span className="detail-value">{checkData.explanation}</span>
          </div>
        )}
      </div>
    );
  };

  const renderDetails = () => {
    switch (checkType) {
      case 'category':
        return renderCategoryDetails();
      case 'identity':
        return renderIdentityDetails();
      case 'forgery':
        return renderForgeryDetails();
      case 'expiry':
        return renderExpiryDetails();
      default:
        return <div>Unknown check type</div>;
    }
  };

  return (
    <div className="check-details">
      <h4>Detailed Information</h4>
      {renderDetails()}
    </div>
  );
}

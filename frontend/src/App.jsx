/**
 * Main App Component
 * 
 * Why this file exists:
 * - Academic: Shows React app structure
 * - Industry: Main entry point for the application
 */

import { useState } from 'react';
import './App.css';
import UploadForm from './components/UploadForm';
import ResultsDashboard from './components/ResultsDashboard';
import { verifyCertificate } from './services/api';

function App() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleUpload = async (file, selectedCategory) => {
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const verificationResult = await verifyCertificate(file, selectedCategory);
      setResult(verificationResult);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Verification failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>Intelligent Certificate Verification System</h1>
        <p>AI-Powered Certificate Verification using LLMs, Image Processing, and Explainable AI</p>
      </header>

      <main className="app-main">
        {error && (
          <div className="error-banner">
            <strong>Error:</strong> {error}
            <button onClick={handleReset} className="reset-button">Try Again</button>
          </div>
        )}

        {isLoading && (
          <div className="loading-overlay">
            <div className="loading-spinner"></div>
            <p>Verifying certificate... This may take a few seconds.</p>
          </div>
        )}

        {!result && !isLoading && (
          <UploadForm onUpload={handleUpload} />
        )}

        {result && !isLoading && (
          <>
            <button onClick={handleReset} className="reset-button">Upload Another Certificate</button>
            <ResultsDashboard result={result} />
          </>
        )}
      </main>

      <footer className="app-footer">
        <p>Final-Year Academic Project | Certificate Verification System</p>
      </footer>
    </div>
  );
}

export default App;

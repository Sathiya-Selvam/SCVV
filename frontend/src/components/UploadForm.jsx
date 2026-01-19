/**
 * Upload Form Component
 * 
 * Why this component exists:
 * - Academic: Shows form handling and file upload
 * - Industry: User-friendly upload interface
 */

import { useState } from 'react';
import './UploadForm.css';

const CATEGORIES = [
  { value: 'community', label: 'Community Certificate' },
  { value: 'income', label: 'Income Certificate' },
  { value: 'birth', label: 'Birth Certificate' },
  { value: 'license', label: 'Driving License' },
  { value: 'education', label: 'Education Certificate' },
];

export default function UploadForm({ onUpload }) {
  const [file, setFile] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState('community');
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const [preview, setPreview] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      // Validate file type
      const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'application/pdf'];
      if (!allowedTypes.includes(selectedFile.type)) {
        setError('Invalid file type. Please upload JPG, PNG, or PDF.');
        return;
      }

      // Validate file size (10MB)
      if (selectedFile.size > 10 * 1024 * 1024) {
        setError('File size exceeds 10MB limit.');
        return;
      }

      setFile(selectedFile);
      setError(null);

      // Create preview for images
      if (selectedFile.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreview(reader.result);
        };
        reader.readAsDataURL(selectedFile);
      } else {
        setPreview(null);
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!file) {
      setError('Please select a file.');
      return;
    }

    if (!selectedCategory) {
      setError('Please select a category.');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      await onUpload(file, selectedCategory);
    } catch (err) {
      setError(err.message || 'Upload failed. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="upload-form-container">
      <h2>Upload Certificate</h2>
      <form onSubmit={handleSubmit} className="upload-form">
        <div className="form-group">
          <label htmlFor="file">Certificate File</label>
          <input
            type="file"
            id="file"
            accept=".jpg,.jpeg,.png,.pdf"
            onChange={handleFileChange}
            disabled={isUploading}
            required
          />
          {preview && (
            <div className="file-preview">
              <img src={preview} alt="Preview" />
            </div>
          )}
          {file && (
            <p className="file-info">
              Selected: {file.name} ({(file.size / 1024).toFixed(2)} KB)
            </p>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="category">Certificate Category</label>
          <select
            id="category"
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            disabled={isUploading}
            required
          >
            {CATEGORIES.map((cat) => (
              <option key={cat.value} value={cat.value}>
                {cat.label}
              </option>
            ))}
          </select>
        </div>

        {error && <div className="error-message">{error}</div>}

        <button
          type="submit"
          className="submit-button"
          disabled={isUploading || !file}
        >
          {isUploading ? 'Verifying...' : 'Verify Certificate'}
        </button>
      </form>
    </div>
  );
}

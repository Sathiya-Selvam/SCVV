/**
 * API Service for Certificate Verification
 * 
 * Why this file exists:
 * - Academic: Shows API integration and service layer pattern
 * - Industry: Centralizes API calls, makes frontend maintainable
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Verify a certificate
 * @param {File} file - Certificate image/PDF file
 * @param {string} selectedCategory - Selected category (community, income, birth, license, education)
 * @returns {Promise<Object>} Verification result
 */
export const verifyCertificate = async (file, selectedCategory) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('selected_category', selectedCategory);

  const response = await api.post('/api/v1/certificates/verify', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

/**
 * Get verification result by certificate ID
 * @param {string} certificateId - Certificate UUID
 * @returns {Promise<Object>} Verification result
 */
export const getCertificateResult = async (certificateId) => {
  const response = await api.get(`/api/v1/certificates/${certificateId}`);
  return response.data;
};

/**
 * Get evidence image URL
 * @param {string} certificateId - Certificate UUID
 * @param {string} filename - Evidence filename (e.g., overlay.png)
 * @returns {string} Evidence image URL
 */
export const getEvidenceImageUrl = (certificateId, filename) => {
  return `${API_BASE_URL}/api/v1/certificates/${certificateId}/evidence/${filename}`;
};

/**
 * Get verification history
 * @param {number} limit - Maximum number of results (default: 20)
 * @returns {Promise<Object>} History response
 */
export const getVerificationHistory = async (limit = 20) => {
  const response = await api.get(`/api/v1/certificates/history/list?limit=${limit}`);
  return response.data;
};

export default api;

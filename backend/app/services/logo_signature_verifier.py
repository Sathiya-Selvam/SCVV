"""
Logo and Signature Verification Service
Detects and verifies official logos/emblems and signatures in certificate images.

Why this module exists:
- Academic: Shows computer vision skills (template matching, feature detection)
- Industry: Logo and signature verification are common anti-forgery measures
"""

import cv2
import numpy as np
from typing import Dict, Any, Optional, Tuple, List
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class LogoSignatureVerifier:
    """
    Logo and signature verification service.
    
    Performs:
    1. Logo/emblem detection (template matching or feature matching)
    2. Signature detection and verification
    """
    
    def __init__(self):
        """Initialize logo and signature verifier."""
        # Feature detector (ORB - fast, good for logos)
        self.orb_detector = cv2.ORB_create(nfeatures=500)
        
        # BFMatcher for feature matching
        self.bf_matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        
        # Logo template paths (will be loaded from templates directory)
        self.logo_templates_dir = Path("backend/app/templates/logos")
        self.signature_templates_dir = Path("backend/app/templates/signatures")
        
        # Expected logo locations (relative to image dimensions)
        # Top-left corner (typical for government logos)
        self.logo_regions = [
            (0.0, 0.0, 0.3, 0.2),  # Top-left: x_start, y_start, x_end, y_end (normalized)
            (0.0, 0.0, 0.25, 0.15),  # Smaller top-left
        ]
        
        # Expected signature locations (bottom-right typically)
        self.signature_regions = [
            (0.7, 0.85, 1.0, 1.0),  # Bottom-right
            (0.75, 0.9, 1.0, 1.0),  # Smaller bottom-right
        ]
    
    def detect_logo_template_matching(
        self,
        image: np.ndarray,
        template: np.ndarray,
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Detect logo using template matching.
        
        Args:
            image: Certificate image
            template: Logo template image
            threshold: Matching threshold (0-1)
        
        Returns:
            Dictionary with detection results
        """
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray_image = image
            
            if len(template.shape) == 3:
                gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            else:
                gray_template = template
            
            # Template matching
            result = cv2.matchTemplate(gray_image, gray_template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= threshold:
                # Get bounding box
                h, w = gray_template.shape
                top_left = max_loc
                bottom_right = (top_left[0] + w, top_left[1] + h)
                
                return {
                    "detected": True,
                    "confidence": float(max_val),
                    "bounding_box": [top_left[0], top_left[1], bottom_right[0], bottom_right[1]],
                    "method": "template_matching"
                }
            else:
                return {
                    "detected": False,
                    "confidence": float(max_val),
                    "reason": f"Template matching score {max_val:.2f} below threshold {threshold}"
                }
        
        except Exception as e:
            logger.error(f"Error in template matching: {e}")
            return {
                "detected": False,
                "error": str(e)
            }
    
    def detect_logo_feature_matching(
        self,
        image: np.ndarray,
        template: np.ndarray,
        min_matches: int = 10
    ) -> Dict[str, Any]:
        """
        Detect logo using feature matching (ORB).
        
        Args:
            image: Certificate image
            template: Logo template image
            min_matches: Minimum number of feature matches required
        
        Returns:
            Dictionary with detection results
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray_image = image
            
            if len(template.shape) == 3:
                gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            else:
                gray_template = template
            
            # Detect keypoints and descriptors
            kp1, des1 = self.orb_detector.detectAndCompute(gray_image, None)
            kp2, des2 = self.orb_detector.detectAndCompute(gray_template, None)
            
            if des1 is None or des2 is None:
                return {
                    "detected": False,
                    "reason": "Could not extract features"
                }
            
            # Match features
            matches = self.bf_matcher.knnMatch(des2, des1, k=2)
            
            # Apply ratio test (Lowe's ratio test)
            good_matches = []
            for match_pair in matches:
                if len(match_pair) == 2:
                    m, n = match_pair
                    if m.distance < 0.75 * n.distance:
                        good_matches.append(m)
            
            if len(good_matches) >= min_matches:
                # Calculate bounding box from matched points
                src_pts = np.float32([kp2[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                dst_pts = np.float32([kp1[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                
                # Find homography
                M, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
                
                if M is not None:
                    h, w = gray_template.shape
                    pts = np.float32([[0, 0], [0, h-1], [w-1, h-1], [w-1, 0]]).reshape(-1, 1, 2)
                    dst = cv2.perspectiveTransform(pts, M)
                    
                    # Get bounding box
                    x_coords = [pt[0][0] for pt in dst]
                    y_coords = [pt[0][1] for pt in dst]
                    bbox = [int(min(x_coords)), int(min(y_coords)), int(max(x_coords)), int(max(y_coords))]
                    
                    # Calculate confidence based on number of matches
                    confidence = min(len(good_matches) / 50.0, 1.0)  # Normalize to 0-1
                    
                    return {
                        "detected": True,
                        "confidence": confidence,
                        "bounding_box": bbox,
                        "num_matches": len(good_matches),
                        "method": "feature_matching"
                    }
            
            return {
                "detected": False,
                "confidence": len(good_matches) / min_matches if min_matches > 0 else 0.0,
                "num_matches": len(good_matches),
                "reason": f"Only {len(good_matches)} matches found, need at least {min_matches}"
            }
        
        except Exception as e:
            logger.error(f"Error in feature matching: {e}")
            return {
                "detected": False,
                "error": str(e)
            }
    
    def detect_logo(
        self,
        image_path: str,
        category: str,
        authority: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Detect logo/emblem in certificate image.
        
        Args:
            image_path: Path to certificate image
            category: Certificate category
            authority: Issuing authority (optional, for specific logo lookup)
        
        Returns:
            Dictionary with logo detection results
        """
        try:
            # Read image
            image = cv2.imread(str(image_path))
            if image is None:
                return {
                    "detected": False,
                    "error": "Could not read image"
                }
            
            # Try to load logo template (if available)
            logo_template_path = None
            if authority:
                # Try authority-specific logo
                logo_template_path = self.logo_templates_dir / f"{authority.lower().replace(' ', '_')}.png"
            
            if not logo_template_path or not logo_template_path.exists():
                # Try category-specific logo
                logo_template_path = self.logo_templates_dir / f"{category.lower()}_logo.png"
            
            if not logo_template_path.exists():
                # Try generic government logo
                logo_template_path = self.logo_templates_dir / "government_logo.png"
            
            # If template exists, use template matching
            if logo_template_path.exists():
                template = cv2.imread(str(logo_template_path))
                if template is not None:
                    # Try template matching first
                    result = self.detect_logo_template_matching(image, template)
                    if result.get("detected"):
                        return result
                    
                    # Fallback to feature matching
                    result = self.detect_logo_feature_matching(image, template)
                    if result.get("detected"):
                        return result
            
            # If no template, use region-based detection (look for logo-like regions)
            return self._detect_logo_region_based(image)
        
        except Exception as e:
            logger.error(f"Error detecting logo: {e}")
            return {
                "detected": False,
                "error": str(e)
            }
    
    def _detect_logo_region_based(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Detect logo using region-based heuristics (when no template available).
        
        Looks for:
        - High contrast regions in top-left corner
        - Circular/emblem-like shapes
        - Government seal patterns
        
        Args:
            image: Certificate image
        
        Returns:
            Dictionary with detection results
        """
        try:
            h, w = image.shape[:2]
            
            # Check top-left region (typical logo location)
            for region in self.logo_regions:
                x_start = int(region[0] * w)
                y_start = int(region[1] * h)
                x_end = int(region[2] * w)
                y_end = int(region[3] * h)
                
                roi = image[y_start:y_end, x_start:x_end]
                
                if roi.size == 0:
                    continue
                
                # Convert to grayscale
                gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
                
                # Check for high contrast (logo characteristic)
                std_dev = np.std(gray_roi)
                mean_val = np.mean(gray_roi)
                
                # Logo regions typically have high contrast
                if std_dev > 30 and mean_val < 200:  # Thresholds
                    # Check for circular shapes (common in emblems)
                    edges = cv2.Canny(gray_roi, 50, 150)
                    circles = cv2.HoughCircles(
                        gray_roi,
                        cv2.HOUGH_GRADIENT,
                        dp=1,
                        minDist=min(roi.shape[0], roi.shape[1]) // 2,
                        param1=50,
                        param2=30,
                        minRadius=10,
                        maxRadius=min(roi.shape[0], roi.shape[1]) // 2
                    )
                    
                    confidence = min(std_dev / 50.0, 1.0)  # Normalize
                    
                    return {
                        "detected": True,
                        "confidence": confidence,
                        "bounding_box": [x_start, y_start, x_end, y_end],
                        "method": "region_based",
                        "has_circular_pattern": circles is not None
                    }
            
            return {
                "detected": False,
                "reason": "No logo-like region detected in expected locations"
            }
        
        except Exception as e:
            logger.error(f"Error in region-based logo detection: {e}")
            return {
                "detected": False,
                "error": str(e)
            }
    
    def detect_signature_region(
        self,
        image: np.ndarray
    ) -> Dict[str, Any]:
        """
        Detect signature region in certificate image.
        
        Looks for signature-like patterns in bottom-right region.
        
        Args:
            image: Certificate image
        
        Returns:
            Dictionary with signature detection results
        """
        try:
            h, w = image.shape[:2]
            
            # Check signature regions (bottom-right typically)
            for region in self.signature_regions:
                x_start = int(region[0] * w)
                y_start = int(region[1] * h)
                x_end = int(region[2] * w)
                y_end = int(region[3] * h)
                
                roi = image[y_start:y_end, x_start:x_end]
                
                if roi.size == 0:
                    continue
                
                # Convert to grayscale
                gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
                
                # Signature characteristics:
                # - Handwritten-like patterns (irregular edges)
                # - Medium contrast
                # - Connected components (signature strokes)
                
                # Apply threshold
                _, binary = cv2.threshold(gray_roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # Find contours (signature strokes)
                contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                # Filter contours by size (signature strokes)
                valid_contours = [c for c in contours if cv2.contourArea(c) > 50]
                
                if len(valid_contours) >= 3:  # Signatures have multiple strokes
                    # Calculate signature-like score
                    total_area = sum(cv2.contourArea(c) for c in valid_contours)
                    roi_area = roi.shape[0] * roi.shape[1]
                    coverage = total_area / roi_area if roi_area > 0 else 0
                    
                    # Signature typically covers 5-30% of region
                    if 0.05 <= coverage <= 0.30:
                        confidence = min(coverage * 5, 1.0)  # Normalize
                        
                        return {
                            "detected": True,
                            "confidence": confidence,
                            "bounding_box": [x_start, y_start, x_end, y_end],
                            "num_strokes": len(valid_contours),
                            "coverage": coverage
                        }
            
            return {
                "detected": False,
                "reason": "No signature-like pattern detected in expected regions"
            }
        
        except Exception as e:
            logger.error(f"Error detecting signature region: {e}")
            return {
                "detected": False,
                "error": str(e)
            }
    
    def verify_signature(
        self,
        image_path: str,
        signature_template_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify signature by comparing with template.
        
        Args:
            image_path: Path to certificate image
            signature_template_path: Path to signature template (optional)
        
        Returns:
            Dictionary with signature verification results
        """
        try:
            # Read image
            image = cv2.imread(str(image_path))
            if image is None:
                return {
                    "detected": False,
                    "verified": False,
                    "error": "Could not read image"
                }
            
            # Detect signature region
            signature_detection = self.detect_signature_region(image)
            
            if not signature_detection.get("detected"):
                return {
                    "detected": False,
                    "verified": False,
                    "explanation": signature_detection.get("reason", "Signature not detected")
                }
            
            # If template provided, compare
            if signature_template_path and Path(signature_template_path).exists():
                template = cv2.imread(str(signature_template_path))
                if template is not None:
                    # Extract signature region
                    bbox = signature_detection["bounding_box"]
                    signature_roi = image[bbox[1]:bbox[3], bbox[0]:bbox[2]]
                    
                    # Resize template to match ROI size
                    h, w = signature_roi.shape[:2]
                    template_resized = cv2.resize(template, (w, h))
                    
                    # Compare using feature matching
                    result = self.detect_logo_feature_matching(signature_roi, template_resized, min_matches=5)
                    
                    if result.get("detected"):
                        similarity = result.get("confidence", 0.0)
                        verified = similarity >= 0.6  # Threshold for verification
                        
                        return {
                            "detected": True,
                            "verified": verified,
                            "similarity": similarity,
                            "bounding_box": signature_detection["bounding_box"],
                            "explanation": f"Signature verified with {similarity:.2%} similarity" if verified else f"Signature similarity {similarity:.2%} below threshold"
                        }
                    else:
                        return {
                            "detected": True,
                            "verified": False,
                            "similarity": result.get("confidence", 0.0),
                            "bounding_box": signature_detection["bounding_box"],
                            "explanation": "Signature detected but does not match template"
                        }
            
            # No template, just report detection
            return {
                "detected": True,
                "verified": None,  # Cannot verify without template
                "confidence": signature_detection.get("confidence", 0.0),
                "bounding_box": signature_detection["bounding_box"],
                "explanation": "Signature detected but no template available for verification"
            }
        
        except Exception as e:
            logger.error(f"Error verifying signature: {e}")
            return {
                "detected": False,
                "verified": False,
                "error": str(e)
            }
    
    def verify_logo_and_signature(
        self,
        image_path: str,
        category: str,
        authority: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main function to verify both logo and signature.
        
        This is called by the verification pipeline.
        
        Args:
            image_path: Path to certificate image
            category: Certificate category
            authority: Issuing authority (optional)
        
        Returns:
            Dictionary with complete verification results
        """
        # Detect logo
        logo_result = self.detect_logo(image_path, category, authority)
        
        # Detect and verify signature
        signature_result = self.verify_signature(image_path)
        
        # Determine overall status
        logo_detected = logo_result.get("detected", False)
        signature_detected = signature_result.get("detected", False)
        signature_verified = signature_result.get("verified")
        
        # Status logic
        if logo_detected and signature_detected:
            if signature_verified is True:
                status = "pass"
            elif signature_verified is None:
                status = "warning"  # Detected but not verified
            else:
                status = "warning"  # Detected but verification failed
        elif logo_detected or signature_detected:
            status = "warning"  # Partial detection
        else:
            status = "fail"  # Neither detected
        
        # Generate explanation
        explanations = []
        if logo_detected:
            explanations.append(f"Logo detected (confidence: {logo_result.get('confidence', 0):.2%})")
        else:
            explanations.append("Logo not detected")
        
        if signature_detected:
            if signature_verified is True:
                explanations.append(f"Signature verified (similarity: {signature_result.get('similarity', 0):.2%})")
            elif signature_verified is None:
                explanations.append("Signature detected but not verified (no template)")
            else:
                explanations.append("Signature detected but verification failed")
        else:
            explanations.append("Signature not detected")
        
        explanation = "; ".join(explanations)
        
        return {
            "status": status,
            "logo": {
                "detected": logo_detected,
                "confidence": logo_result.get("confidence", 0.0),
                "bounding_box": logo_result.get("bounding_box"),
                "method": logo_result.get("method", "unknown")
            },
            "signature": {
                "detected": signature_detected,
                "verified": signature_verified,
                "confidence": signature_result.get("confidence") or signature_result.get("similarity", 0.0),
                "bounding_box": signature_result.get("bounding_box")
            },
            "explanation": explanation
        }
    
    def draw_detections(
        self,
        image_path: str,
        logo_bbox: Optional[List[int]] = None,
        signature_bbox: Optional[List[int]] = None,
        output_path: Optional[str] = None
    ) -> np.ndarray:
        """
        Draw bounding boxes for logo and signature on image.
        
        Args:
            image_path: Path to original image
            logo_bbox: Logo bounding box [x1, y1, x2, y2]
            signature_bbox: Signature bounding box [x1, y1, x2, y2]
            output_path: Optional path to save annotated image
        
        Returns:
            Annotated image (numpy array)
        """
        image = cv2.imread(str(image_path))
        if image is None:
            return None
        
        # Draw logo bounding box
        if logo_bbox and len(logo_bbox) == 4:
            cv2.rectangle(
                image,
                (logo_bbox[0], logo_bbox[1]),
                (logo_bbox[2], logo_bbox[3]),
                (0, 255, 0),
                2
            )
            cv2.putText(
                image,
                "Logo",
                (logo_bbox[0], logo_bbox[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )
        
        # Draw signature bounding box
        if signature_bbox and len(signature_bbox) == 4:
            cv2.rectangle(
                image,
                (signature_bbox[0], signature_bbox[1]),
                (signature_bbox[2], signature_bbox[3]),
                (255, 0, 0),
                2
            )
            cv2.putText(
                image,
                "Signature",
                (signature_bbox[0], signature_bbox[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2
            )
        
        if output_path:
            cv2.imwrite(str(output_path), image)
        
        return image


# Global instance
_logo_signature_verifier_instance: Optional[LogoSignatureVerifier] = None


def get_logo_signature_verifier() -> LogoSignatureVerifier:
    """Get or create logo/signature verifier instance (singleton)."""
    global _logo_signature_verifier_instance
    
    if _logo_signature_verifier_instance is None:
        _logo_signature_verifier_instance = LogoSignatureVerifier()
    
    return _logo_signature_verifier_instance


def verify_logo_and_signature(
    image_path: str,
    category: str,
    authority: Optional[str] = None
) -> Dict[str, Any]:
    """
    Convenience function to verify logo and signature.
    
    Args:
        image_path: Path to certificate image
        category: Certificate category
        authority: Issuing authority (optional)
    
    Returns:
        Verification result dictionary
    """
    verifier = get_logo_signature_verifier()
    return verifier.verify_logo_and_signature(image_path, category, authority)

"""
OCR Service Module
Extracts text from certificate images using Tesseract OCR.

Why this module exists:
- Academic: Shows understanding of OCR integration
- Industry: Reusable service module (best practice)
"""

import cv2
import pytesseract
import numpy as np
from PIL import Image
from pathlib import Path
from typing import Optional, Dict, Any
import logging

from app.core.settings import settings

logger = logging.getLogger(__name__)

# Configure Tesseract path
if Path(settings.tesseract_path).exists():
    pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path
else:
    logger.warning(f"Tesseract not found at {settings.tesseract_path}. Using system PATH.")


def extract_text_ocr(
    image_path: str,
    config: str = "--psm 6",
    lang: str = "eng"
) -> str:
    """
    Extract text from image using Tesseract OCR.
    
    Args:
        image_path: Path to image file (or numpy array)
        config: Tesseract PSM (Page Segmentation Mode)
            --psm 6: Assume uniform block of text (best for certificates)
            --psm 11: Sparse text
            --psm 12: OSD (Orientation and Script Detection)
        lang: Language code (default: 'eng' for English)
    
    Returns:
        Extracted text string (empty if error)
    
    Academic Note:
        PSM 6 is optimal for certificates (uniform text blocks).
        Other modes: 11 (sparse), 12 (OSD), 3 (auto).
    """
    try:
        # Handle both file path and numpy array
        if isinstance(image_path, (str, Path)):
            # Read image
            image = cv2.imread(str(image_path))
            if image is None:
                # Try PIL if OpenCV fails
                pil_image = Image.open(image_path)
                image = np.array(pil_image)
                if len(image.shape) == 3 and image.shape[2] == 3:
                    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            # Assume numpy array
            image = image_path
        
        # Extract text
        text = pytesseract.image_to_string(image, config=config, lang=lang)
        
        return text.strip()
    
    except Exception as e:
        logger.error(f"Error extracting text from {image_path}: {e}")
        return ""


def clean_ocr_text(text: str) -> str:
    """
    Clean OCR output by removing noise and normalizing format.
    
    Why post-processing:
    - Academic: Shows understanding of OCR limitations
    - Industry: Standard practice in production OCR systems
    
    Cleaning steps:
    1. Remove extra whitespace
    2. Normalize line breaks
    3. Remove empty lines
    4. (Optional) Fix common character confusions
    
    Args:
        text: Raw OCR output
    
    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    lines = [line.strip() for line in text.split('\n')]
    lines = [line for line in lines if line]  # Remove empty lines
    
    # Join lines
    cleaned = '\n'.join(lines)
    
    # Optional: Fix common character confusions
    # Be careful - only apply if context suggests it
    # Example: Replace '0' with 'O' only in certificate numbers (risky)
    # cleaned = cleaned.replace('0', 'O')  # NOT RECOMMENDED without context
    
    return cleaned


def extract_text_with_metadata(
    image_path: str,
    config: str = "--psm 6"
) -> Dict[str, Any]:
    """
    Extract text with additional metadata (confidence, bounding boxes).
    
    Why metadata:
    - Academic: Shows advanced OCR usage
    - Industry: Confidence scores help filter low-quality OCR
    
    Args:
        image_path: Path to image file
        config: Tesseract configuration
    
    Returns:
        Dictionary with:
        - text: Extracted text
        - cleaned_text: Post-processed text
        - confidence: Average confidence score (0-100)
        - word_count: Number of words extracted
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            image = np.array(Image.open(image_path))
            if len(image.shape) == 3:
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Extract text
        text = pytesseract.image_to_string(image, config=config)
        
        # Get detailed data (for confidence scores)
        data = pytesseract.image_to_data(image, config=config, output_type=pytesseract.Output.DICT)
        
        # Calculate average confidence
        confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Count words
        words = [word for word in data['text'] if word.strip()]
        word_count = len(words)
        
        # Clean text
        cleaned_text = clean_ocr_text(text)
        
        return {
            "text": text.strip(),
            "cleaned_text": cleaned_text,
            "confidence": avg_confidence,
            "word_count": word_count,
            "raw_data": data  # For advanced use cases
        }
    
    except Exception as e:
        logger.error(f"Error extracting text with metadata: {e}")
        return {
            "text": "",
            "cleaned_text": "",
            "confidence": 0,
            "word_count": 0,
            "raw_data": {}
        }


def extract_text_from_pdf(pdf_path: str) -> Dict[str, Any]:
    """
    Extract text from PDF file (converts to images first).
    
    Why PDF support:
    - Academic: Shows handling of multiple input formats
    - Industry: Many certificates are PDFs
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Dictionary with text from all pages
    """
    try:
        from pdf2image import convert_from_path
        
        # Convert PDF to images
        images = convert_from_path(pdf_path)
        
        all_text = []
        for i, image in enumerate(images):
            # Convert PIL to numpy array
            img_array = np.array(image)
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Extract text
            text = extract_text_ocr(img_bgr)
            cleaned = clean_ocr_text(text)
            
            all_text.append({
                "page": i + 1,
                "text": text,
                "cleaned_text": cleaned
            })
        
        # Combine all pages
        combined_text = "\n\n".join([page["cleaned_text"] for page in all_text])
        
        return {
            "text": combined_text,
            "cleaned_text": combined_text,
            "pages": all_text,
            "page_count": len(images)
        }
    
    except Exception as e:
        logger.error(f"Error extracting text from PDF {pdf_path}: {e}")
        return {
            "text": "",
            "cleaned_text": "",
            "pages": [],
            "page_count": 0
        }


# Convenience function for backend use
def process_certificate_image(image_path: str) -> Dict[str, Any]:
    """
    Main function to process certificate image and extract text.
    
    This is the function called by the verification pipeline.
    
    Args:
        image_path: Path to certificate image
    
    Returns:
        Dictionary with extracted text and metadata
    """
    # Check if PDF
    if str(image_path).lower().endswith('.pdf'):
        return extract_text_from_pdf(image_path)
    
    # Process as image
    return extract_text_with_metadata(image_path)

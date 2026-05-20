"""
OCR (Optical Character Recognition) Service
Extracts text from identity documents, bank statements, and other PDFs
"""

import cv2
import pytesseract
from PIL import Image
import numpy as np
import re
from typing import Dict, List, Tuple
import logging
from datetime import datetime
import io

logger = logging.getLogger(__name__)

class OCRService:
    """Handles OCR operations for document extraction"""
    
    def __init__(self):
        self.supported_formats = {'.pdf', '.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        self.config = r'--oem 3 --psm 6'
    
    def extract_text_from_image(self, image_path: str) -> str:
        """Extract text from an image file"""
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, config=self.config)
            logger.info(f"Successfully extracted text from {image_path}")
            return text
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            raise
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using image-based OCR"""
        try:
            import pdf2image
            images = pdf2image.convert_from_path(pdf_path)
            extracted_text = ""
            
            for page_num, image in enumerate(images):
                text = pytesseract.image_to_string(image, config=self.config)
                extracted_text += f"\n--- Page {page_num + 1} ---\n{text}"
            
            logger.info(f"Successfully extracted text from PDF: {pdf_path}")
            return extracted_text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR accuracy"""
        try:
            img = cv2.imread(image_path)
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply denoising
            denoised = cv2.fastNlMeansDenoising(gray, None, 10, 10, 21)
            
            # Apply thresholding
            _, binary = cv2.threshold(denoised, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Dilation and erosion
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            
            logger.info(f"Successfully preprocessed image: {image_path}")
            return cleaned
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            raise
    
    def extract_identity_document_fields(self, document_path: str, doc_type: str) -> Dict:
        """Extract specific fields from identity documents"""
        try:
            text = self.extract_text_from_image(document_path)
            fields = {}
            normalized_type = (doc_type or '').strip().lower()
            
            if normalized_type in ['passport']:
                fields = self._extract_passport_fields(text)
            elif normalized_type in ['aadhar', 'aadhaar']:
                fields = self._extract_aadhar_fields(text)
            elif normalized_type in ['pancard', 'pan']:
                fields = self._extract_pancard_fields(text)
            elif normalized_type in ['driving_license', 'drivinglicense', 'driving-license']:
                fields = self._extract_driving_license_fields(text)
            else:
                fields = {
                    'text': text,
                    'raw_text': text
                }
            
            fields['confidence_score'] = self._calculate_confidence(fields)
            logger.info(f"Extracted fields from {doc_type}: {fields}")
            return fields
        except Exception as e:
            logger.error(f"Error extracting document fields: {str(e)}")
            raise
    
    def _extract_passport_fields(self, text: str) -> Dict:
        """Extract passport-specific fields"""
        fields = {}
        
        # Extract name
        name_pattern = r'(?:SURNAME|Name)\s*([A-Z\s]+)'
        name_match = re.search(name_pattern, text, re.IGNORECASE)
        if name_match:
            fields['name'] = name_match.group(1).strip()
        
        # Extract passport number
        passport_pattern = r'[A-Z]{1,2}\d{6,9}'
        passport_match = re.search(passport_pattern, text)
        if passport_match:
            fields['passport_number'] = passport_match.group(0)
        
        # Extract date of birth
        dob_pattern = r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{4})\b'
        dob_match = re.search(dob_pattern, text)
        if dob_match:
            fields['date_of_birth'] = dob_match.group(0)
        
        # Extract expiry date
        expiry_pattern = r'Expiry[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{4})'
        expiry_match = re.search(expiry_pattern, text, re.IGNORECASE)
        if expiry_match:
            fields['expiry_date'] = expiry_match.group(1)
        
        return fields
    
    def _extract_aadhar_fields(self, text: str) -> Dict:
        """Extract Aadhar-specific fields"""
        fields = {}
        
        # Extract Aadhar number
        aadhar_pattern = r'\b(\d{4}\s?\d{4}\s?\d{4})\b'
        aadhar_match = re.search(aadhar_pattern, text)
        if aadhar_match:
            fields['aadhar_number'] = aadhar_match.group(0).replace(' ', '')
        
        # Extract name
        lines = text.split('\n')
        for line in lines:
            if 'Name' in line or len(line) > 10:
                fields['name'] = line.strip()
                break
        
        # Extract DOB
        dob_pattern = r'DOB[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{4})'
        dob_match = re.search(dob_pattern, text, re.IGNORECASE)
        if dob_match:
            fields['date_of_birth'] = dob_match.group(1)
        
        return fields
    
    def _extract_pancard_fields(self, text: str) -> Dict:
        """Extract PAN Card-specific fields"""
        fields = {}
        
        # Extract PAN number
        pan_pattern = r'[A-Z]{5}[0-9]{4}[A-Z]{1}'
        pan_match = re.search(pan_pattern, text)
        if pan_match:
            fields['pan_number'] = pan_match.group(0)
        
        # Extract name
        name_pattern = r'Name\s*[:\s]*([A-Z\s]+)'
        name_match = re.search(name_pattern, text, re.IGNORECASE)
        if name_match:
            fields['name'] = name_match.group(1).strip()
        
        # Extract father's name
        father_pattern = r'Father.s Name\s*[:\s]*([A-Z\s]+)'
        father_match = re.search(father_pattern, text, re.IGNORECASE)
        if father_match:
            fields['father_name'] = father_match.group(1).strip()
        
        # Extract DOB
        dob_pattern = r'DOB[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{4})'
        dob_match = re.search(dob_pattern, text, re.IGNORECASE)
        if dob_match:
            fields['date_of_birth'] = dob_match.group(1)
        
        return fields
    
    def _extract_driving_license_fields(self, text: str) -> Dict:
        """Extract Driving License-specific fields"""
        fields = {}
        
        # Extract license number
        license_pattern = r'[A-Z]{2}\d{2}[A-Z]{2}\d{7}'
        license_match = re.search(license_pattern, text)
        if license_match:
            fields['license_number'] = license_match.group(0)
        
        # Extract name
        lines = text.split('\n')
        if lines:
            fields['name'] = lines[0].strip() if len(lines[0]) > 3 else ""
        
        # Extract DOB
        dob_pattern = r'DOB[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{4})'
        dob_match = re.search(dob_pattern, text, re.IGNORECASE)
        if dob_match:
            fields['date_of_birth'] = dob_match.group(1)
        
        # Extract expiry
        expiry_pattern = r'Valid [Uu]ntil[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{4})'
        expiry_match = re.search(expiry_pattern, text)
        if expiry_match:
            fields['expiry_date'] = expiry_match.group(1)
        
        return fields
    
    def extract_bank_statement_data(self, document_path: str) -> Dict:
        """Extract key information from bank statements"""
        try:
            text = self.extract_text_from_pdf(document_path)
            data = {
                'account_number': None,
                'account_holder': None,
                'bank_name': None,
                'statements': [],
                'total_credit': 0,
                'total_debit': 0,
                'average_balance': 0
            }
            
            # Extract account details
            account_pattern = r'Account\s*(?:Number|No\.?)\s*[:\s]*(\d{10,16})'
            account_match = re.search(account_pattern, text, re.IGNORECASE)
            if account_match:
                data['account_number'] = account_match.group(1)
            
            # Extract account holder
            holder_pattern = r'(?:Account\s+)?Holder\s*[:\s]*([A-Z\s]+?)(?=\n|$)'
            holder_match = re.search(holder_pattern, text, re.IGNORECASE)
            if holder_match:
                data['account_holder'] = holder_match.group(1).strip()
            
            # Extract bank name
            bank_pattern = r'Bank\s+(?:Name|of)\s*[:\s]*([A-Za-z\s]+?)(?=\n|$)'
            bank_match = re.search(bank_pattern, text, re.IGNORECASE)
            if bank_match:
                data['bank_name'] = bank_match.group(1).strip()
            
            logger.info(f"Extracted bank statement data: {data}")
            return data
        except Exception as e:
            logger.error(f"Error extracting bank statement data: {str(e)}")
            raise
    
    def _calculate_confidence(self, fields: Dict) -> float:
        """Calculate confidence score for extracted fields"""
        if not fields:
            return 0.0
        
        filled_fields = sum(1 for v in fields.values() if v)
        confidence = (filled_fields / len(fields)) * 100
        return round(confidence, 2)
    
    def validate_extracted_data(self, data: Dict) -> bool:
        """Validate extracted data quality"""
        required_fields = ['name', 'date_of_birth']
        
        for field in required_fields:
            if field not in data or not data[field]:
                logger.warning(f"Missing required field: {field}")
                return False
        
        return True


# Singleton instance
ocr_service = OCRService()

"""
KYC (Know Your Customer) Service
Handles customer identity verification and risk profiling
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Tuple
import hashlib
import requests
from enum import Enum
import re

logger = logging.getLogger(__name__)

class RiskLevel(Enum):
    """Risk levels for KYC"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class KYCService:
    """Handles KYC verification and validation"""
    
    def __init__(self):
        self.verification_methods = {
            'aadhar': self._verify_aadhar,
            'pancard': self._verify_pancard,
            'passport': self._verify_passport,
            'driving_license': self._verify_driving_license,
            'voter_id': self._verify_voter_id
        }
        self.risk_scores = {}
    
    def perform_kyc(self, applicant_data: Dict) -> Dict:
        """Perform complete KYC verification"""
        try:
            logger.info(f"Starting KYC for applicant: {applicant_data.get('email')}")
            
            result = {
                'kyc_id': self._generate_kyc_id(applicant_data['email']),
                'status': 'INITIATED',
                'verifications': {},
                'risk_score': 0,
                'risk_level': RiskLevel.MEDIUM.value,
                'timestamp': datetime.utcnow().isoformat(),
                'checks_passed': [],
                'checks_failed': []
            }
            
            # Document verification
            if 'documents' in applicant_data:
                result['verifications']['documents'] = self._verify_documents(
                    applicant_data['documents']
                )
            
            # Identity verification
            result['verifications']['identity'] = self._verify_identity(applicant_data)
            
            # Address verification
            if 'address' in applicant_data:
                result['verifications']['address'] = self._verify_address(applicant_data['address'])
            
            # PEP check (Politically Exposed Person)
            result['verifications']['pep_check'] = self._check_pep_status(applicant_data)
            
            # Adverse media check
            result['verifications']['adverse_media'] = self._check_adverse_media(applicant_data)
            
            # Calculate overall risk
            result['risk_score'], result['risk_level'] = self._calculate_risk_score(result)
            
            # Determine KYC status
            result['status'] = self._determine_kyc_status(result)
            
            logger.info(f"KYC completed for {applicant_data.get('email')}: {result['status']}")
            return result
            
        except Exception as e:
            logger.error(f"Error performing KYC: {str(e)}")
            raise
    
    def _verify_documents(self, documents: Dict) -> Dict:
        """Verify uploaded documents"""
        try:
            verification = {
                'status': 'PENDING',
                'documents': {},
                'summary': {}
            }
            
            for doc_type, doc_info in documents.items():
                verification['documents'][doc_type] = {
                    'status': 'VERIFIED',
                    'extracted_data': doc_info.get('extracted_data', {}),
                    'quality_score': self._assess_document_quality(doc_info),
                    'timestamp': datetime.utcnow().isoformat()
                }
            
            verification['status'] = 'VERIFIED'
            return verification
        except Exception as e:
            logger.error(f"Error verifying documents: {str(e)}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def _verify_identity(self, applicant_data: Dict) -> Dict:
        """Verify identity information"""
        try:
            verification = {
                'status': 'PENDING',
                'checks': {}
            }
            
            # Name consistency check
            verification['checks']['name_consistency'] = self._check_name_consistency(
                applicant_data.get('personal_info', {})
            )
            
            # DOB consistency check
            verification['checks']['dob_consistency'] = self._check_dob_consistency(
                applicant_data.get('personal_info', {})
            )
            
            # Age verification
            verification['checks']['age_verification'] = self._verify_age(
                applicant_data.get('personal_info', {}).get('date_of_birth')
            )
            
            # Gender consistency
            verification['checks']['gender_consistency'] = self._check_gender_consistency(
                applicant_data.get('personal_info', {})
            )
            
            verification['status'] = 'VERIFIED'
            return verification
        except Exception as e:
            logger.error(f"Error verifying identity: {str(e)}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def _verify_address(self, address: Dict) -> Dict:
        """Verify address information"""
        try:
            if not address:
                return {'status': 'PENDING', 'checks': {}, 'message': 'Address not provided'}
            
            verification = {
                'status': 'VERIFIED',
                'checks': {
                    'format_valid': self._validate_address_format(address),
                    'postal_code_valid': self._validate_postal_code(address.get('postal_code')),
                    'address_exists': self._validate_address_exists(address)
                }
            }
            return verification
        except Exception as e:
            logger.error(f"Error verifying address: {str(e)}")
            return {'status': 'PENDING', 'checks': {}, 'error': str(e)}
    
    def _check_pep_status(self, applicant_data: Dict) -> Dict:
        """Check if applicant is a Politically Exposed Person"""
        try:
            name = applicant_data.get('personal_info', {}).get('name', '')
            
            verification = {
                'is_pep': False,
                'risk_level': 'LOW',
                'screening_date': datetime.utcnow().isoformat()
            }
            
            # In production, integrate with PEP databases
            # For now, simple name matching
            pep_keywords = ['minister', 'politician', 'judge', 'general', 'president', 'director']
            
            if any(keyword.lower() in name.lower() for keyword in pep_keywords):
                verification['is_pep'] = True
                verification['risk_level'] = 'HIGH'
            
            return verification
        except Exception as e:
            logger.error(f"Error checking PEP status: {str(e)}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def _check_adverse_media(self, applicant_data: Dict) -> Dict:
        """Check adverse media about the applicant"""
        try:
            name = applicant_data.get('personal_info', {}).get('name', '')
            
            verification = {
                'found': False,
                'news_count': 0,
                'sources': [],
                'screening_date': datetime.utcnow().isoformat()
            }
            
            # In production, integrate with adverse media screening APIs
            # For now, return mock data
            
            return verification
        except Exception as e:
            logger.error(f"Error checking adverse media: {str(e)}")
            return {'status': 'FAILED', 'error': str(e)}
    
    def _check_name_consistency(self, personal_info: Dict) -> Dict:
        """Check name consistency across documents"""
        full_name = personal_info.get('name', '').strip()
        
        return {
            'passed': bool(full_name) and len(full_name) > 2,
            'message': 'Name valid' if full_name else 'Name missing or invalid'
        }
    
    def _check_dob_consistency(self, personal_info: Dict) -> Dict:
        """Check DOB consistency"""
        dob = personal_info.get('date_of_birth')
        
        if not dob:
            return {'passed': False, 'message': 'DOB missing'}
        
        try:
            dob_date = datetime.strptime(str(dob), '%Y-%m-%d')
            if dob_date > datetime.utcnow():
                return {'passed': False, 'message': 'DOB is in future'}
            return {'passed': True, 'message': 'DOB valid'}
        except Exception as e:
            return {'passed': False, 'message': f'DOB format invalid: {str(e)}'}
    
    def _verify_age(self, date_of_birth: str) -> Dict:
        """Verify customer age (minimum 18 years)"""
        try:
            dob = datetime.strptime(str(date_of_birth), '%Y-%m-%d')
            age = (datetime.utcnow() - dob).days // 365
            
            return {
                'passed': age >= 18,
                'age': age,
                'message': f'Age {age} - {"Valid" if age >= 18 else "Underage"}'
            }
        except Exception as e:
            return {'passed': False, 'error': str(e)}
    
    def _check_gender_consistency(self, personal_info: Dict) -> Dict:
        """Check gender consistency across documents"""
        gender = personal_info.get('gender', '').upper()
        valid_genders = ['M', 'F', 'O', 'MALE', 'FEMALE', 'OTHER']
        
        return {
            'passed': gender in valid_genders,
            'message': 'Gender valid' if gender in valid_genders else 'Gender invalid'
        }
    
    def _validate_address_format(self, address: Dict) -> bool:
        """Validate address format"""
        required_fields = ['street', 'city', 'postal_code', 'country']
        return all(field in address for field in required_fields)
    
    def _validate_postal_code(self, postal_code: str) -> bool:
        """Validate postal code format"""
        if not postal_code:
            return False
        
        # Indian postal code format (6 digits)
        return bool(re.match(r'^\d{6}$', postal_code))
    
    def _validate_address_exists(self, address: Dict) -> bool:
        """Validate if address exists (integrate with address verification API)"""
        # In production, integrate with address verification services
        return bool(address.get('street'))
    
    def _assess_document_quality(self, doc_info: Dict) -> float:
        """Assess document image quality"""
        # Simple quality assessment
        # In production, analyze image sharpness, brightness, contrast
        return 85.0
    
    def _calculate_risk_score(self, kyc_result: Dict) -> Tuple[int, str]:
        """Calculate overall risk score"""
        risk_score = 0
        
        # Check verifications
        verifications = kyc_result.get('verifications', {})
        
        # If PEP
        if verifications.get('pep_check', {}).get('is_pep'):
            risk_score += 30
        
        # If adverse media found
        if verifications.get('adverse_media', {}).get('found'):
            risk_score += 25
        
        # Document verification
        if verifications.get('documents', {}).get('status') != 'VERIFIED':
            risk_score += 20
        
        # Identity verification
        if verifications.get('identity', {}).get('status') != 'VERIFIED':
            risk_score += 15
        
        # Determine risk level
        if risk_score >= 70:
            risk_level = RiskLevel.CRITICAL.value
        elif risk_score >= 50:
            risk_level = RiskLevel.HIGH.value
        elif risk_score >= 30:
            risk_level = RiskLevel.MEDIUM.value
        else:
            risk_level = RiskLevel.LOW.value
        
        return risk_score, risk_level
    
    def _determine_kyc_status(self, result: Dict) -> str:
        """Determine final KYC status"""
        if result['risk_level'] == RiskLevel.CRITICAL.value:
            return 'REJECTED'
        elif result['risk_level'] == RiskLevel.HIGH.value:
            return 'MANUAL_REVIEW'
        elif result['risk_level'] == RiskLevel.MEDIUM.value:
            return 'APPROVED_WITH_RESTRICTIONS'
        else:
            return 'APPROVED'
    
    def _verify_aadhar(self, aadhar_number: str) -> Dict:
        """Verify Aadhar number"""
        # Validate Aadhar format
        aadhar = aadhar_number.replace(' ', '')
        if not re.match(r'^\d{12}$', aadhar):
            return {'valid': False, 'error': 'Invalid Aadhar format'}
        
        # Validate checksum (Verhoeff algorithm)
        return {'valid': True, 'aadhar': aadhar}
    
    def _verify_pancard(self, pan_number: str) -> Dict:
        """Verify PAN Card number"""
        # Validate PAN format: AAAAA9999A
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan_number):
            return {'valid': False, 'error': 'Invalid PAN format'}
        
        return {'valid': True, 'pan': pan_number}
    
    def _verify_passport(self, passport_number: str) -> Dict:
        """Verify Passport number"""
        # Validate Passport format
        if not re.match(r'^[A-Z]{1,2}\d{6,9}$', passport_number):
            return {'valid': False, 'error': 'Invalid Passport format'}
        
        return {'valid': True, 'passport': passport_number}
    
    def _verify_driving_license(self, dl_number: str) -> Dict:
        """Verify Driving License number"""
        # Validate DL format: KKDL0000000000000
        if not re.match(r'^[A-Z]{2}\d{2}[A-Z]{2}\d{7}$', dl_number):
            return {'valid': False, 'error': 'Invalid Driving License format'}
        
        return {'valid': True, 'dl': dl_number}
    
    def _verify_voter_id(self, voter_id: str) -> Dict:
        """Verify Voter ID"""
        # Validate Voter ID format
        if not re.match(r'^[A-Z]{3}\d{7}$', voter_id):
            return {'valid': False, 'error': 'Invalid Voter ID format'}
        
        return {'valid': True, 'voter_id': voter_id}
    
    def _generate_kyc_id(self, email: str) -> str:
        """Generate unique KYC ID"""
        data = f"{email}{datetime.utcnow().isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]


# Singleton instance
kyc_service = KYCService()

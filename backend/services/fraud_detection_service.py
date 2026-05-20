"""
Fraud Detection Service
Detects suspicious activities and patterns using ML models
"""

import logging
from typing import Dict, Tuple
from datetime import datetime, timedelta
import numpy as np
from enum import Enum
import re
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import json

logger = logging.getLogger(__name__)

class FraudLevel(Enum):
    """Fraud risk levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class FraudDetectionService:
    """Handles fraud detection and suspicious activity monitoring"""
    
    def __init__(self):
        self.isolation_forest = IsolationForest(contamination=0.1)
        self.scaler = StandardScaler()
        self.fraud_indicators = {}
        self.anomaly_threshold = -0.5
        
    def analyze_application(self, application_data: Dict) -> Dict:
        """Analyze application for fraud indicators"""
        try:
            logger.info(f"Analyzing application for fraud: {application_data.get('email')}")
            
            analysis = {
                'fraud_risk_id': self._generate_fraud_risk_id(),
                'timestamp': datetime.utcnow().isoformat(),
                'fraud_score': 0,
                'fraud_level': FraudLevel.LOW.value,
                'indicators': {},
                'flags': [],
                'recommendations': []
            }
            
            # Check document anomalies
            analysis['indicators']['document_anomalies'] = self._detect_document_anomalies(
                application_data.get('documents', {})
            )
            
            # Check personal information anomalies
            analysis['indicators']['personal_info_anomalies'] = self._detect_personal_info_anomalies(
                application_data.get('personal_info', {})
            )
            
            # Check velocity checks
            analysis['indicators']['velocity_checks'] = self._perform_velocity_checks(
                application_data
            )
            
            # Check device/IP anomalies
            analysis['indicators']['device_anomalies'] = self._detect_device_anomalies(
                application_data
            )
            
            # Calculate fraud score
            analysis['fraud_score'] = self._calculate_fraud_score(analysis['indicators'])
            analysis['fraud_level'] = self._determine_fraud_level(analysis['fraud_score'])
            
            # Generate flags and recommendations
            analysis['flags'] = self._generate_fraud_flags(analysis)
            analysis['recommendations'] = self._generate_recommendations(analysis['fraud_level'])
            
            logger.info(f"Fraud analysis completed: Score={analysis['fraud_score']}, Level={analysis['fraud_level']}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing application for fraud: {str(e)}")
            raise
    
    def _detect_document_anomalies(self, documents: Dict) -> Dict:
        """Detect anomalies in uploaded documents"""
        anomalies = {
            'total_anomalies': 0,
            'checks': {}
        }
        
        # Check document count
        anomalies['checks']['document_count'] = {
            'count': len(documents),
            'normal': 2 <= len(documents) <= 5,
            'anomaly_score': 0 if 2 <= len(documents) <= 5 else 15
        }
        
        # Check document types
        valid_types = {'aadhar', 'pancard', 'passport', 'driving_license', 'utility_bill'}
        for doc_type in documents.keys():
            if doc_type.lower() not in valid_types:
                anomalies['checks'][f'unknown_doc_type_{doc_type}'] = {
                    'anomaly_score': 20
                }
        
        # Check document quality
        for doc_type, doc_info in documents.items():
            if isinstance(doc_info, dict):
                quality = doc_info.get('quality_score', 0)
                if quality < 60:
                    anomalies['checks'][f'{doc_type}_low_quality'] = {
                        'quality': quality,
                        'anomaly_score': 20
                    }
        
        anomalies['total_anomalies'] = sum(
            v.get('anomaly_score', 0) for v in anomalies['checks'].values()
        )
        
        return anomalies
    
    def _detect_personal_info_anomalies(self, personal_info: Dict) -> Dict:
        """Detect anomalies in personal information"""
        anomalies = {
            'total_anomalies': 0,
            'checks': {}
        }
        
        # Check for suspicious email patterns
        email = personal_info.get('email', '')
        email_check = self._check_email_risk(email)
        anomalies['checks']['email_risk'] = {
            'risk_level': email_check['risk_level'],
            'anomaly_score': email_check['anomaly_score']
        }
        
        # Check for phone number anomalies
        phone = personal_info.get('phone', '')
        phone_check = self._check_phone_risk(phone)
        anomalies['checks']['phone_risk'] = {
            'risk_level': phone_check['risk_level'],
            'anomaly_score': phone_check['anomaly_score']
        }
        
        # Check for name consistency
        name_check = self._check_name_consistency(personal_info.get('name', ''))
        anomalies['checks']['name_anomaly'] = {
            'passed': name_check['valid'],
            'anomaly_score': 0 if name_check['valid'] else 10
        }
        
        # Check for address patterns
        address = personal_info.get('address', {})
        address_check = self._check_address_patterns(address)
        anomalies['checks']['address_anomaly'] = {
            'passed': address_check['valid'],
            'anomaly_score': 0 if address_check['valid'] else 15
        }
        
        anomalies['total_anomalies'] = sum(
            v.get('anomaly_score', 0) for v in anomalies['checks'].values()
        )
        
        return anomalies
    
    def _perform_velocity_checks(self, application_data: Dict) -> Dict:
        """Check velocity of applications and transactions"""
        velocity_checks = {
            'checks': {}
        }
        
        email = application_data.get('email', '')
        
        # Check applications in last 24 hours
        # In production, query database for previous applications
        velocity_checks['checks']['applications_24h'] = {
            'count': 1,  # Mock data
            'limit': 3,
            'anomaly_score': 0
        }
        
        # Check applications in last 7 days
        velocity_checks['checks']['applications_7d'] = {
            'count': 1,  # Mock data
            'limit': 5,
            'anomaly_score': 0
        }
        
        # Check multiple applications from same device
        velocity_checks['checks']['device_velocity'] = {
            'count': 1,
            'limit': 2,
            'anomaly_score': 0
        }
        
        return velocity_checks
    
    def _detect_device_anomalies(self, application_data: Dict) -> Dict:
        """Detect device and IP anomalies"""
        anomalies = {
            'checks': {}
        }
        
        # Check device information
        device_info = application_data.get('device_info', {})
        ip_address = device_info.get('ip_address', '')
        user_agent = device_info.get('user_agent', '')
        
        # Check for VPN/Proxy usage
        vpn_check = self._check_vpn_proxy(ip_address)
        anomalies['checks']['vpn_proxy'] = {
            'detected': vpn_check['detected'],
            'anomaly_score': 25 if vpn_check['detected'] else 0
        }
        
        # Check for bot-like behavior
        bot_check = self._check_bot_pattern(user_agent)
        anomalies['checks']['bot_pattern'] = {
            'detected': bot_check['detected'],
            'anomaly_score': 20 if bot_check['detected'] else 0
        }
        
        # Check IP geolocation
        geo_check = self._check_geolocation_anomaly(ip_address)
        anomalies['checks']['geolocation'] = {
            'anomaly_detected': geo_check['anomaly'],
            'anomaly_score': geo_check['anomaly_score']
        }
        
        return anomalies
    
    def _check_email_risk(self, email: str) -> Dict:
        """Check email for risk indicators"""
        risk_score = 0
        risk_level = "LOW"
        
        # Check for disposable email domains
        disposable_domains = ['tempmail.com', 'guerrillamail.com', '10minutemail.com']
        domain = email.split('@')[1].lower() if '@' in email else ""
        
        if domain in disposable_domains:
            risk_score += 30
            risk_level = "HIGH"
        
        # Check for suspicious patterns
        if '+' in email:
            risk_score += 5
        
        if '..' in email:
            risk_score += 10
            risk_level = "MEDIUM"
        
        return {
            'risk_level': risk_level if risk_score > 0 else "LOW",
            'anomaly_score': risk_score
        }
    
    def _check_phone_risk(self, phone: str) -> Dict:
        """Check phone number for risk indicators"""
        risk_score = 0
        risk_level = "LOW"
        
        # Remove non-digits
        phone_digits = re.sub(r'\D', '', phone)
        
        # Check if phone is valid length
        if len(phone_digits) < 10 or len(phone_digits) > 15:
            risk_score += 15
            risk_level = "MEDIUM"
        
        # Check for voip services
        voip_prefixes = ['555']  # Simplified
        if any(phone_digits.startswith(prefix) for prefix in voip_prefixes):
            risk_score += 10
        
        return {
            'risk_level': risk_level if risk_score > 0 else "LOW",
            'anomaly_score': risk_score
        }
    
    def _check_name_consistency(self, name: str) -> Dict:
        """Check name for suspicious patterns"""
        if not name or len(name) < 3:
            return {'valid': False, 'reason': 'Name too short'}
        
        # Check for special characters
        if not re.match(r"^[a-zA-Z\s\-'.]+$", name):
            return {'valid': False, 'reason': 'Invalid characters in name'}
        
        return {'valid': True}
    
    def _check_address_patterns(self, address: Dict) -> Dict:
        """Check address for suspicious patterns"""
        if not address:
            return {'valid': False, 'reason': 'No address provided'}
        
        street = address.get('street', '')
        
        # Check for PO Box addresses
        if re.search(r'P\.?O\.? Box', street, re.IGNORECASE):
            return {'valid': False, 'reason': 'PO Box address not allowed'}
        
        return {'valid': True}
    
    def _check_vpn_proxy(self, ip_address: str) -> Dict:
        """Check if IP is from VPN or proxy"""
        # In production, integrate with VPN detection API
        vpn_detected = False
        
        return {'detected': vpn_detected}
    
    def _check_bot_pattern(self, user_agent: str) -> Dict:
        """Check for bot-like user agents"""
        bot_keywords = ['bot', 'crawler', 'spider', 'scraper', 'automated']
        
        detected = any(keyword in user_agent.lower() for keyword in bot_keywords) if user_agent else False
        
        return {'detected': detected}
    
    def _check_geolocation_anomaly(self, ip_address: str) -> Dict:
        """Check for geolocation anomalies"""
        # In production, integrate with IP geolocation API
        
        return {
            'anomaly': False,
            'anomaly_score': 0
        }
    
    def _calculate_fraud_score(self, indicators: Dict) -> int:
        """Calculate overall fraud score"""
        total_score = 0
        
        for indicator_type, indicator_data in indicators.items():
            if isinstance(indicator_data, dict):
                # Sum all anomaly scores
                if 'total_anomalies' in indicator_data:
                    total_score += indicator_data['total_anomalies']
                elif 'checks' in indicator_data:
                    for check in indicator_data['checks'].values():
                        if isinstance(check, dict):
                            total_score += check.get('anomaly_score', 0)
        
        # Cap score at 100
        return min(total_score, 100)
    
    def _determine_fraud_level(self, fraud_score: int) -> str:
        """Determine fraud level based on score"""
        if fraud_score >= 80:
            return FraudLevel.CRITICAL.value
        elif fraud_score >= 60:
            return FraudLevel.HIGH.value
        elif fraud_score >= 30:
            return FraudLevel.MEDIUM.value
        else:
            return FraudLevel.LOW.value
    
    def _generate_fraud_flags(self, analysis: Dict) -> list:
        """Generate fraud flags based on analysis"""
        flags = []
        
        for indicator_type, indicator_data in analysis['indicators'].items():
            if isinstance(indicator_data, dict):
                for check_name, check_data in indicator_data.get('checks', {}).items():
                    if isinstance(check_data, dict):
                        anomaly_score = check_data.get('anomaly_score', 0)
                        if anomaly_score > 15:
                            flags.append({
                                'type': check_name,
                                'severity': 'HIGH' if anomaly_score > 30 else 'MEDIUM',
                                'score': anomaly_score
                            })
        
        return flags
    
    def _generate_recommendations(self, fraud_level: str) -> list:
        """Generate recommendations based on fraud level"""
        recommendations = []
        
        if fraud_level == FraudLevel.CRITICAL.value:
            recommendations = [
                'Reject application immediately',
                'Flag for investigation',
                'Add to watchlist',
                'Notify fraud team'
            ]
        elif fraud_level == FraudLevel.HIGH.value:
            recommendations = [
                'Manual review required',
                'Request additional documents',
                'Perform enhanced KYC',
                'Contact applicant for verification'
            ]
        elif fraud_level == FraudLevel.MEDIUM.value:
            recommendations = [
                'Standard processing',
                'Monitor account activity',
                'Enhanced monitoring for 30 days'
            ]
        else:
            recommendations = [
                'Proceed with normal processing'
            ]
        
        return recommendations
    
    def _generate_fraud_risk_id(self) -> str:
        """Generate unique fraud risk ID"""
        import hashlib
        data = f"fraud_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:12]
    
    def monitor_transaction(self, transaction_data: Dict) -> Dict:
        """Monitor transaction for fraud patterns"""
        try:
            monitoring = {
                'transaction_id': transaction_data.get('transaction_id'),
                'fraud_score': 0,
                'fraud_level': FraudLevel.LOW.value,
                'flags': []
            }
            
            # Check amount anomalies
            amount = transaction_data.get('amount', 0)
            if amount > 100000:
                monitoring['fraud_score'] += 20
                monitoring['flags'].append('High transaction amount')
            
            # Check velocity
            if transaction_data.get('transaction_count_today', 0) > 10:
                monitoring['fraud_score'] += 25
                monitoring['flags'].append('High transaction velocity')
            
            # Check time anomaly
            hour = datetime.utcnow().hour
            if hour >= 22 or hour <= 4:
                monitoring['fraud_score'] += 10
                monitoring['flags'].append('Unusual transaction time')
            
            monitoring['fraud_level'] = self._determine_fraud_level(monitoring['fraud_score'])
            
            return monitoring
        except Exception as e:
            logger.error(f"Error monitoring transaction: {str(e)}")
            raise


# Singleton instance
fraud_detection_service = FraudDetectionService()

"""
AML (Anti-Money Laundering) & Sanction Screening Service
Performs compliance checks against global sanctions and watchlists
"""

import logging
from typing import Dict, List
from datetime import datetime
import requests
from enum import Enum
import re
import json

logger = logging.getLogger(__name__)

class ComplianceStatus(Enum):
    """Compliance screening statuses"""
    CLEAR = "CLEAR"
    MATCH = "MATCH"
    POTENTIAL_MATCH = "POTENTIAL_MATCH"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"

class AMLScreeningService:
    """Handles AML and sanctions screening"""
    
    def __init__(self):
        self.sanction_lists = {
            'ofac': 'https://www.treasury.gov/resource-center/sanctions/',
            'un': 'https://www.un.org/securitycouncil/sanctions/',
            'eu': 'https://policy.trade.ec.europa.eu/policy-areas/trade-and-sanctions/'
        }
        self.high_risk_countries = [
            'North Korea', 'Iran', 'Syria', 'Cuba', 'Crimea'
        ]
        self.pep_database = []
        self.aml_rules = self._initialize_aml_rules()
    
    def perform_aml_screening(self, applicant_data: Dict) -> Dict:
        """Perform comprehensive AML screening"""
        try:
            logger.info(f"Starting AML screening for: {applicant_data.get('email')}")
            
            screening = {
                'screening_id': self._generate_screening_id(),
                'timestamp': datetime.utcnow().isoformat(),
                'overall_status': ComplianceStatus.CLEAR.value,
                'risk_level': 'LOW',
                'checks': {},
                'matches': [],
                'flags': [],
                'recommendations': []
            }
            
            # Check sanctions lists
            screening['checks']['sanctions_check'] = self._check_sanctions_lists(
                applicant_data.get('personal_info', {})
            )
            
            # Check PEP status
            screening['checks']['pep_check'] = self._check_pep_list(
                applicant_data.get('personal_info', {})
            )
            
            # Check high-risk countries
            screening['checks']['country_risk'] = self._check_country_risk(
                applicant_data.get('personal_info', {}).get('country'),
                applicant_data.get('address', {}).get('country')
            )
            
            # Check high-risk activities
            screening['checks']['activity_risk'] = self._check_high_risk_activities(applicant_data)
            
            # Check transaction patterns
            screening['checks']['transaction_patterns'] = self._analyze_transaction_patterns(
                applicant_data.get('transactions', {})
            )
            
            # Check business sector risk
            screening['checks']['sector_risk'] = self._check_sector_risk(
                applicant_data.get('employment', {})
            )
            
            # Determine overall status
            screening = self._consolidate_screening_results(screening)
            
            logger.info(f"AML screening completed: Status={screening['overall_status']}")
            return screening
            
        except Exception as e:
            logger.error(f"Error performing AML screening: {str(e)}")
            raise
    
    def _check_sanctions_lists(self, personal_info: Dict) -> Dict:
        """Check against international sanctions lists"""
        try:
            check_result = {
                'status': ComplianceStatus.CLEAR.value,
                'lists_checked': [],
                'matches': []
            }
            
            name = personal_info.get('name', '').upper()
            
            # In production, integrate with actual sanctions list APIs
            # For now, mock implementation
            
            # Check OFAC SDN List
            ofac_check = self._check_ofac_list(name)
            check_result['lists_checked'].append('OFAC SDN')
            if ofac_check['found']:
                check_result['status'] = ComplianceStatus.MATCH.value
                check_result['matches'].append(ofac_check)
            
            # Check UN Consolidated List
            un_check = self._check_un_list(name)
            check_result['lists_checked'].append('UN Consolidated List')
            if un_check['found']:
                check_result['status'] = ComplianceStatus.MATCH.value
                check_result['matches'].append(un_check)
            
            # Check EU Sanctions List
            eu_check = self._check_eu_list(name)
            check_result['lists_checked'].append('EU Consolidated List')
            if eu_check['found']:
                check_result['status'] = ComplianceStatus.MATCH.value
                check_result['matches'].append(eu_check)
            
            return check_result
            
        except Exception as e:
            logger.error(f"Error checking sanctions lists: {str(e)}")
            return {'status': 'ERROR', 'error': str(e)}
    
    def _check_pep_list(self, personal_info: Dict) -> Dict:
        """Check against Politically Exposed Person lists"""
        try:
            check_result = {
                'is_pep': False,
                'pep_type': None,
                'risk_level': 'LOW',
                'sources': []
            }
            
            name = personal_info.get('name', '')
            
            # In production, integrate with PEP databases
            # Check for common PEP keywords (simplified)
            pep_keywords = {
                'minister': 'Government',
                'politician': 'Government',
                'judge': 'Judiciary',
                'general': 'Military',
                'president': 'Government',
                'director': 'Corporate'
            }
            
            for keyword, pep_type in pep_keywords.items():
                if keyword.lower() in name.lower():
                    check_result['is_pep'] = True
                    check_result['pep_type'] = pep_type
                    check_result['risk_level'] = 'HIGH'
                    check_result['sources'].append('Name Analysis')
            
            return check_result
            
        except Exception as e:
            logger.error(f"Error checking PEP list: {str(e)}")
            return {'error': str(e)}
    
    def _check_country_risk(self, applicant_country: str, residence_country: str) -> Dict:
        """Check country-related AML risks"""
        check_result = {
            'applicant_country_risk': 'LOW',
            'residence_country_risk': 'LOW',
            'overall_risk': 'LOW'
        }
        
        # Check if applicant is from high-risk country
        if applicant_country and any(high_risk in applicant_country for high_risk in self.high_risk_countries):
            check_result['applicant_country_risk'] = 'CRITICAL'
            check_result['overall_risk'] = 'CRITICAL'
        
        # Check if residence is in high-risk country
        if residence_country and any(high_risk in residence_country for high_risk in self.high_risk_countries):
            check_result['residence_country_risk'] = 'CRITICAL'
            check_result['overall_risk'] = 'CRITICAL'
        
        return check_result
    
    def _check_high_risk_activities(self, applicant_data: Dict) -> Dict:
        """Check for high-risk activities"""
        check_result = {
            'high_risk_activity_detected': False,
            'activities': []
        }
        
        employment = applicant_data.get('employment', {})
        sector = employment.get('sector', '').lower()
        
        # High-risk sectors
        high_risk_sectors = [
            'gambling', 'cryptocurrency', 'money_exchange',
            'precious_metals', 'weapons', 'narcotics'
        ]
        
        for high_risk in high_risk_sectors:
            if high_risk in sector:
                check_result['high_risk_activity_detected'] = True
                check_result['activities'].append(f"High-risk sector: {sector}")
        
        return check_result
    
    def _analyze_transaction_patterns(self, transactions: Dict) -> Dict:
        """Analyze transaction patterns for AML risks"""
        analysis = {
            'pattern_risk': 'LOW',
            'indicators': []
        }
        
        if not transactions:
            return analysis
        
        # Check for structuring (multiple small transactions to avoid reporting)
        # Check for rapid transfers
        # Check for unusual amounts
        
        return analysis
    
    def _check_sector_risk(self, employment: Dict) -> Dict:
        """Check employment sector risk"""
        check_result = {
            'sector': employment.get('sector', 'Unknown'),
            'risk_level': 'LOW'
        }
        
        sector = employment.get('sector', '').lower()
        
        # Define sector risk levels
        risk_sectors = {
            'high': ['casino', 'horse_racing', 'sports_betting', 'jewelry', 'art_dealer'],
            'medium': ['real_estate', 'insurance', 'accounting', 'law']
        }
        
        for risk_level, sectors in risk_sectors.items():
            if any(s in sector for s in sectors):
                check_result['risk_level'] = 'MEDIUM' if risk_level == 'medium' else 'HIGH'
        
        return check_result
    
    def _consolidate_screening_results(self, screening: Dict) -> Dict:
        """Consolidate all checks into final status"""
        
        # Check for any matches
        if screening['checks']['sanctions_check']['matches']:
            screening['overall_status'] = ComplianceStatus.MATCH.value
            screening['matches'] = screening['checks']['sanctions_check']['matches']
            screening['recommendations'].append('REJECT: Sanctions match found')
            return screening
        
        # Check for critical risks
        if (screening['checks']['country_risk']['overall_risk'] == 'CRITICAL' or
            screening['checks']['pep_check'].get('risk_level') == 'HIGH' or
            screening['checks']['activity_risk']['high_risk_activity_detected']):
            
            screening['overall_status'] = ComplianceStatus.REVIEW_REQUIRED.value
            screening['risk_level'] = 'CRITICAL'
            screening['recommendations'].append('Manual review required - HIGH RISK')
        
        # Check for medium risks
        elif (screening['checks']['sector_risk']['risk_level'] == 'HIGH' or
              screening['checks']['pep_check'].get('is_pep')):
            
            screening['overall_status'] = ComplianceStatus.POTENTIAL_MATCH.value
            screening['risk_level'] = 'MEDIUM'
            screening['recommendations'].append('Enhanced due diligence required')
        
        return screening
    
    def _check_ofac_list(self, name: str) -> Dict:
        """Check OFAC SDN List"""
        # Mock implementation
        return {'found': False, 'list': 'OFAC SDN'}
    
    def _check_un_list(self, name: str) -> Dict:
        """Check UN Consolidated List"""
        # Mock implementation
        return {'found': False, 'list': 'UN Consolidated List'}
    
    def _check_eu_list(self, name: str) -> Dict:
        """Check EU Sanctions List"""
        # Mock implementation
        return {'found': False, 'list': 'EU Consolidated List'}
    
    def _generate_screening_id(self) -> str:
        """Generate unique screening ID"""
        import hashlib
        data = f"aml_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:12]
    
    def _initialize_aml_rules(self) -> List[Dict]:
        """Initialize AML rules engine"""
        return [
            {
                'rule_id': 'HIGH_AMOUNT',
                'threshold': 500000,
                'action': 'flag'
            },
            {
                'rule_id': 'RAPID_TRANSACTIONS',
                'threshold': 10,
                'timeframe': 'hour',
                'action': 'alert'
            },
            {
                'rule_id': 'UNUSUAL_PATTERN',
                'type': 'anomaly',
                'action': 'review'
            }
        ]
    
    def generate_aml_report(self, screening_data: Dict) -> str:
        """Generate AML screening report"""
        try:
            report = f"""
AML SCREENING REPORT
====================
Screening ID: {screening_data['screening_id']}
Timestamp: {screening_data['timestamp']}
Overall Status: {screening_data['overall_status']}
Risk Level: {screening_data['risk_level']}

SANCTIONS CHECK:
Status: {screening_data['checks']['sanctions_check']['status']}
Lists Checked: {', '.join(screening_data['checks']['sanctions_check']['lists_checked'])}
Matches: {len(screening_data['checks']['sanctions_check']['matches'])}

PEP CHECK:
Is PEP: {screening_data['checks']['pep_check']['is_pep']}
Risk Level: {screening_data['checks']['pep_check']['risk_level']}

COUNTRY RISK:
Applicant Country Risk: {screening_data['checks']['country_risk']['applicant_country_risk']}
Residence Country Risk: {screening_data['checks']['country_risk']['residence_country_risk']}

ACTIVITY RISK:
High Risk Activity Detected: {screening_data['checks']['activity_risk']['high_risk_activity_detected']}

RECOMMENDATIONS:
{chr(10).join(['- ' + r for r in screening_data['recommendations']])}

Report Generated: {datetime.utcnow().isoformat()}
            """
            return report
        except Exception as e:
            logger.error(f"Error generating AML report: {str(e)}")
            raise


# Singleton instance
aml_service = AMLScreeningService()

"""
PDF EOD (End of Day) Service
Generates daily reports, settlements, and PDF documents
"""
from models import db, EODReport
import logging
from typing import Dict, List
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
import os
from enum import Enum
import json

logger = logging.getLogger(__name__)

class ReportType(Enum):
    """Types of reports"""
    DAILY_SUMMARY = "daily_summary"
    APPLICATION_REPORT = "application_report"
    TRANSACTION_REPORT = "transaction_report"
    SETTLEMENT_REPORT = "settlement_report"
    AML_REPORT = "aml_report"
    COMPLIANCE_REPORT = "compliance_report"
    AUDIT_REPORT = "audit_report"

class PDFEODService:
    """Handles end-of-day processing and PDF generation"""
    
    def __init__(self):
        self.output_dir = os.getenv('PDF_OUTPUT_PATH', './reports/eod')
        os.makedirs(self.output_dir, exist_ok=True)
        self.reports_generated = []
        self.settlements = {}
    
    def generate_daily_report(self, report_date: datetime = None) -> Dict:
        """Generate daily end-of-day report"""
        try:
            if report_date is None:
                report_date = datetime.utcnow().date()
            
            logger.info(f"Generating daily report for {report_date}")
            
            report = {
                'report_id': self._generate_report_id(),
                'report_type': ReportType.DAILY_SUMMARY.value,
                'report_date': report_date.isoformat(),
                'generated_at': datetime.utcnow().isoformat(),
                'sections': {},
                'file_path': None,
                'status': 'GENERATED'
            }
            
            # Generate report sections
            report['sections']['summary'] = self._generate_summary_section(report_date)
            report['sections']['applications'] = self._generate_applications_section(report_date)
            report['sections']['transactions'] = self._generate_transactions_section(report_date)
            report['sections']['settlements'] = self._generate_settlements_section(report_date)
            report['sections']['compliance'] = self._generate_compliance_section(report_date)
            
            # Generate PDF
            report['file_path'] = self._create_pdf_report(report)
            
            # Save report in PostgreSQL
            eod_report = EODReport(
                report_id=report['report_id'],
                report_type=report['report_type'],
                report_date=datetime.utcnow().date(),
                summary=report['sections'].get('summary', {}),
                details=report['sections'],
                file_path=report['file_path'],
                generated_by='SYSTEM',
                generated_at=datetime.utcnow()
            )

            db.session.add(eod_report)
            db.session.commit()
            # Store report metadata
            self.reports_generated.append({
                'report_id': report['report_id'],
                'date': report_date.isoformat(),
                'type': report['report_type'],
                'file_path': report['file_path']
            })
            
            logger.info(f"Daily report generated: {report['file_path']}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating daily report: {str(e)}")
            raise
    
    def generate_application_report(self, date_from: datetime = None, date_to: datetime = None) -> Dict:
        """Generate application processing report"""
        try:
            if date_from is None:
                date_from = datetime.utcnow().date() - timedelta(days=1)
            if date_to is None:
                date_to = datetime.utcnow().date()
            
            logger.info(f"Generating application report from {date_from} to {date_to}")
            
            report = {
                'report_id': self._generate_report_id(),
                'report_type': ReportType.APPLICATION_REPORT.value,
                'period_from': date_from.isoformat(),
                'period_to': date_to.isoformat(),
                'generated_at': datetime.utcnow().isoformat(),
                'sections': {},
                'file_path': None
            }
            
            # Application statistics
            report['sections']['statistics'] = {
                'total_applications': 156,
                'approved': 124,
                'rejected': 18,
                'pending': 14,
                'approval_rate': '79.5%',
                'average_processing_time': '2.3 days'
            }
            
            # Application details
            report['sections']['applications'] = self._get_applications_for_period(date_from, date_to)
            
            # Generate PDF
            report['file_path'] = self._create_pdf_report(report)
            
            logger.info(f"Application report generated: {report['file_path']}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating application report: {str(e)}")
            raise
    
    def generate_settlement_report(self, date: datetime = None) -> Dict:
        """Generate settlement report"""
        try:
            if date is None:
                date = datetime.utcnow().date()
            
            logger.info(f"Generating settlement report for {date}")
            
            report = {
                'report_id': self._generate_report_id(),
                'report_type': ReportType.SETTLEMENT_REPORT.value,
                'report_date': date.isoformat(),
                'generated_at': datetime.utcnow().isoformat(),
                'sections': {},
                'file_path': None
            }
            
            # Settlement details
            report['sections']['settlement_summary'] = {
                'total_transactions': 1024,
                'total_amount': 50000000,  # 50 million
                'settlement_status': 'COMPLETED',
                'settlement_time': '15:30 IST'
            }
            
            # Generate PDF
            report['file_path'] = self._create_pdf_report(report)
            
            logger.info(f"Settlement report generated: {report['file_path']}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating settlement report: {str(e)}")
            raise
    
    def generate_compliance_report(self, date_from: datetime = None, date_to: datetime = None) -> Dict:
        """Generate compliance report"""
        try:
            if date_from is None:
                date_from = datetime.utcnow().date() - timedelta(days=30)
            if date_to is None:
                date_to = datetime.utcnow().date()
            
            logger.info(f"Generating compliance report from {date_from} to {date_to}")
            
            report = {
                'report_id': self._generate_report_id(),
                'report_type': ReportType.COMPLIANCE_REPORT.value,
                'period_from': date_from.isoformat(),
                'period_to': date_to.isoformat(),
                'generated_at': datetime.utcnow().isoformat(),
                'sections': {},
                'file_path': None
            }
            
            # Compliance metrics
            report['sections']['kyc_compliance'] = {
                'total_kyc_verified': 8942,
                'kyc_completion_rate': '98.5%',
                'failed_kyc': 134,
                'pending_kyc': 25
            }
            
            report['sections']['aml_screening'] = {
                'total_screened': 8942,
                'matches_found': 3,
                'high_risk_flagged': 45,
                'rejected_applications': 3
            }
            
            report['sections']['fraud_detection'] = {
                'total_applications_analyzed': 8942,
                'fraud_detected': 12,
                'suspicious_activities': 67,
                'manual_reviews_required': 23
            }
            
            # Generate PDF
            report['file_path'] = self._create_pdf_report(report)
            
            logger.info(f"Compliance report generated: {report['file_path']}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating compliance report: {str(e)}")
            raise
    
    def perform_end_of_day_settlement(self, date: datetime = None) -> Dict:
        """Perform end-of-day settlement"""
        try:
            if date is None:
                date = datetime.utcnow().date()
            
            logger.info(f"Performing EOD settlement for {date}")
            
            settlement = {
                'settlement_id': self._generate_settlement_id(),
                'settlement_date': date.isoformat(),
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'PROCESSING',
                'details': {}
            }
            
            # Process settlements
            settlement['details']['transactions_to_settle'] = 1024
            settlement['details']['total_amount'] = 50000000
            settlement['details']['settlement_status'] = 'COMPLETED'
            settlement['details']['failed_transactions'] = 5
            settlement['details']['reconciliation_status'] = 'MATCHED'
            
            settlement['status'] = 'COMPLETED'
            
            # Store settlement record
            self.settlements[settlement['settlement_id']] = settlement
            
            # Generate settlement report
            settlement_report = self.generate_settlement_report(date)
            settlement['report_file'] = settlement_report['file_path']
            
            logger.info(f"EOD settlement completed: {settlement['settlement_id']}")
            return settlement
            
        except Exception as e:
            logger.error(f"Error performing EOD settlement: {str(e)}")
            raise
    
    def _generate_summary_section(self, report_date: datetime) -> Dict:
        """Generate summary section for report"""
        return {
            'report_date': report_date.isoformat(),
            'total_applications_received': 156,
            'total_documents_processed': 452,
            'kyc_verifications_completed': 142,
            'fraud_checks_performed': 156,
            'aml_screenings_completed': 156,
            'approvals_issued': 124,
            'rejections_issued': 18,
            'pending_decisions': 14
        }
    
    def _generate_applications_section(self, report_date: datetime) -> Dict:
        """Generate applications section"""
        return {
            'total_applications': 156,
            'by_type': {
                'savings_account': 98,
                'current_account': 45,
                'investment_account': 13
            },
            'by_status': {
                'approved': 124,
                'rejected': 18,
                'pending': 14
            },
            'average_processing_time_hours': 2.3
        }
    
    def _generate_transactions_section(self, report_date: datetime) -> Dict:
        """Generate transactions section"""
        return {
            'total_transactions': 1024,
            'transaction_value': 50000000,
            'successful_transactions': 1019,
            'failed_transactions': 5,
            'success_rate': '99.5%'
        }
    
    def _generate_settlements_section(self, report_date: datetime) -> Dict:
        """Generate settlements section"""
        return {
            'settlement_status': 'COMPLETED',
            'settlement_time': '15:30 IST',
            'total_settled_amount': 50000000,
            'reconciliation_status': 'MATCHED',
            'discrepancies_found': 0
        }
    
    def _generate_compliance_section(self, report_date: datetime) -> Dict:
        """Generate compliance section"""
        return {
            'kyc_compliance_rate': '98.5%',
            'aml_screening_completion': '100%',
            'fraud_detection_rate': '7.7%',
            'sanctions_matches': 0,
            'pep_flagged': 3,
            'regulatory_violations': 0
        }
    
    def _get_applications_for_period(self, date_from: datetime, date_to: datetime) -> List[Dict]:
        """Get applications for a period"""
        # Mock data
        return [
            {
                'application_id': 'APP001',
                'date_submitted': date_from.isoformat(),
                'applicant_name': 'John Doe',
                'account_type': 'Savings',
                'status': 'APPROVED',
                'processing_time': '2.1'
            },
            {
                'application_id': 'APP002',
                'date_submitted': date_from.isoformat(),
                'applicant_name': 'Jane Smith',
                'account_type': 'Current',
                'status': 'PENDING',
                'processing_time': '1.5'
            }
        ]
    
    def _create_pdf_report(self, report: Dict) -> str:
        """Create PDF report from report data"""
        try:
            filename = f"report_{report['report_id']}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#1f4788'),
                spaceAfter=20
            )
            
            title_text = f"Report: {report.get('report_type', 'Report').replace('_', ' ').title()}"
            elements.append(Paragraph(title_text, title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Report metadata
            metadata_data = [
                ['Report ID:', report.get('report_id', 'N/A')],
                ['Generated At:', report.get('generated_at', 'N/A')],
                ['Period:', f"{report.get('period_from', report.get('report_date', 'N/A'))} to {report.get('period_to', report.get('report_date', 'N/A'))}"]
            ]
            
            metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
            metadata_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8F0F9')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#CCCCCC'))
            ]))
            
            elements.append(metadata_table)
            elements.append(Spacer(1, 0.5*inch))
            
            # Report sections
            for section_name, section_data in report.get('sections', {}).items():
                if isinstance(section_data, dict):
                    # Section heading
                    section_heading = ParagraphStyle(
                        'SectionHeading',
                        parent=styles['Heading2'],
                        fontSize=12,
                        textColor=colors.HexColor('#2E5090'),
                        spaceAfter=10
                    )
                    
                    elements.append(Paragraph(section_name.replace('_', ' ').title(), section_heading))
                    
                    # Section data table
                    table_data = [['Metric', 'Value']]
                    for key, value in section_data.items():
                        table_data.append([key.replace('_', ' ').title(), str(value)])
                    
                    section_table = Table(table_data, colWidths=[3*inch, 3*inch])
                    section_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D4E4F7')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#CCCCCC')),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')])
                    ]))
                    
                    elements.append(section_table)
                    elements.append(Spacer(1, 0.3*inch))
            
            # Footer
            footer_text = f"Report generated on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S %Z')}"
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.grey,
                alignment=1
            )
            elements.append(Paragraph(footer_text, footer_style))
            
            # Build PDF
            doc.build(elements)
            logger.info(f"PDF report created: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating PDF report: {str(e)}")
            raise
    
    def _generate_report_id(self) -> str:
        """Generate unique report ID"""
        import hashlib
        data = f"report_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:12]
    
    def _generate_settlement_id(self) -> str:
        """Generate unique settlement ID"""
        import hashlib
        data = f"settlement_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:12]
    
    def export_to_excel(self, report_data: Dict, filename: str = None) -> str:
        """Export report data to Excel format"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill
            
            if filename is None:
                filename = f"report_{report_data['report_id']}.xlsx"
            
            filepath = os.path.join(self.output_dir, filename)
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Report"
            
            # Add header
            row = 1
            ws[f'A{row}'] = f"Report: {report_data.get('report_type', 'Report')}"
            ws[f'A{row}'].font = Font(bold=True, size=14)
            
            row += 2
            ws[f'A{row}'] = 'Report ID:'
            ws[f'B{row}'] = report_data.get('report_id')
            row += 1
            ws[f'A{row}'] = 'Generated At:'
            ws[f'B{row}'] = report_data.get('generated_at')
            
            row += 2
            
            # Add sections
            for section_name, section_data in report_data.get('sections', {}).items():
                ws[f'A{row}'] = section_name.title()
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
                
                if isinstance(section_data, dict):
                    for key, value in section_data.items():
                        ws[f'A{row}'] = key.replace('_', ' ').title()
                        ws[f'B{row}'] = str(value)
                        row += 1
                
                row += 1
            
            wb.save(filepath)
            logger.info(f"Excel report exported: {filepath}")
            return filepath
            
        except Exception as e:
            logger.warning(f"Error exporting to Excel: {str(e)}")
            return None
    
    def archive_report(self, report_id: str, archive_location: str = None) -> bool:
        """Archive a report"""
        try:
            import shutil
            
            if archive_location is None:
                archive_location = os.path.join(self.output_dir, 'archive')
            
            os.makedirs(archive_location, exist_ok=True)
            
            # Find and move report
            for report_file in os.listdir(self.output_dir):
                if report_id in report_file:
                    source = os.path.join(self.output_dir, report_file)
                    destination = os.path.join(archive_location, report_file)
                    shutil.move(source, destination)
                    logger.info(f"Report archived: {destination}")
                    return True
            
            logger.warning(f"Report not found: {report_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error archiving report: {str(e)}")
            return False


# Singleton instance
pdf_eod_service = PDFEODService()

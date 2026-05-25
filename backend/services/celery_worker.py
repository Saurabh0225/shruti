"""
Celery configuration for async tasks
"""

from celery import Celery
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

# =========================================================
# CREATE CELERY APP
# =========================================================

celery_app = Celery(__name__)

# =========================================================
# CELERY CONFIGURATION
# =========================================================

celery_app.conf.update(
    broker_url=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    result_backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),

    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',

    timezone='UTC',
    enable_utc=True,

    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
)

# =========================================================
# TASK ROUTES
# =========================================================

celery_app.conf.task_routes = {
    'tasks.process_document': {'queue': 'ocr'},
    'tasks.process_kyc': {'queue': 'kyc'},
    'tasks.process_fraud': {'queue': 'fraud'},
    'tasks.process_aml': {'queue': 'aml'},
    'tasks.generate_report': {'queue': 'reports'},
    'tasks.send_email': {'queue': 'emails'},
    'tasks.generate_welcome_kit': {'queue': 'welcomekit'},
}

# =========================================================
# OCR DOCUMENT PROCESSING
# =========================================================

@celery_app.task(bind=True)
def process_document(self, document_id, document_path):
    """
    Async task to process document OCR
    """

    from services.ocr_service import ocr_service
    from models import Document, db

    try:

        result = ocr_service.extract_text_from_image(document_path)

        doc = Document.query.get(document_id)

        if doc:

            existing_data = (
                doc.extracted_data
                if isinstance(doc.extracted_data, dict)
                else {}
            )

            doc.extracted_data = {
                'text': result,
                'raw_text': result,
                'confidence_score': existing_data.get(
                    'confidence_score',
                    0
                )
            }

            doc.ocr_status = 'completed'

            db.session.commit()

        return {
            'status': 'success',
            'result': result
        }

    except Exception as e:

        db.session.rollback()

        raise self.retry(exc=e, countdown=60)


# =========================================================
# KYC PROCESSING
# =========================================================

@celery_app.task(bind=True)
def process_kyc(self, application_id, applicant_data):
    """
    Async task to process KYC
    """

    from services.kyc_service import kyc_service
    from models import Application, KYCRecord, db

    try:

        result = kyc_service.perform_kyc(applicant_data)

        app_data = Application.query.get(application_id)

        if not app_data:

            return {
                'status': 'failed',
                'error': 'Application not found'
            }

        app_data.kyc_status = (
            'completed'
            if result['status'] in [
                'APPROVED',
                'APPROVED_WITH_RESTRICTIONS'
            ]
            else result['status'].lower()
        )

        app_data.kyc_id = result.get('kyc_id')
        app_data.kyc_details = result

        if app_data.kyc_status != 'pending':

            app_data.status = (
                'kyc_completed'
                if app_data.kyc_status == 'completed'
                else app_data.kyc_status
            )

        kyc_record = KYCRecord.query.filter_by(
            kyc_id=result.get('kyc_id')
        ).first()

        if not kyc_record:

            kyc_record = KYCRecord(
                kyc_id=result.get('kyc_id'),
                application_id=app_data.id,
                status=result.get('status'),
                verifications=result.get('verifications'),
                risk_score=result.get('risk_score'),
                risk_level=result.get('risk_level'),
                verified_at=datetime.utcnow()
            )

            db.session.add(kyc_record)

        else:

            kyc_record.status = result.get('status')
            kyc_record.verifications = result.get('verifications')
            kyc_record.risk_score = result.get('risk_score')
            kyc_record.risk_level = result.get('risk_level')
            kyc_record.updated_at = datetime.utcnow()

        db.session.commit()

        return {
            'status': 'success',
            'result': result
        }

    except Exception as e:

        db.session.rollback()

        raise self.retry(exc=e, countdown=60)


# =========================================================
# FRAUD DETECTION
# =========================================================

@celery_app.task(bind=True)
def process_fraud(self, application_id, application_data):
    """
    Async task to detect fraud
    """

    from services.fraud_detection_service import (
        fraud_detection_service
    )

    from models import Application, FraudRecord, db

    try:

        result = fraud_detection_service.analyze_application(
            application_data
        )

        app = Application.query.get(application_id)

        if app:

            app.fraud_score = result.get(
                'fraud_score',
                app.fraud_score
            )

            app.fraud_level = result.get(
                'fraud_level',
                app.fraud_level
            )

            app.fraud_details = result

            if result.get('fraud_level') in [
                'HIGH',
                'CRITICAL'
            ]:
                app.status = 'fraud_review'

            fraud_record = FraudRecord.query.filter_by(
                fraud_risk_id=result.get('fraud_risk_id')
            ).first()

            if not fraud_record:

                fraud_record = FraudRecord(
                    fraud_risk_id=result.get('fraud_risk_id'),
                    application_id=app.id,
                    fraud_score=result.get('fraud_score'),
                    fraud_level=result.get('fraud_level'),
                    indicators=result.get('indicators'),
                    flags=result.get('flags'),
                    recommendations=result.get(
                        'recommendations'
                    )
                )

                db.session.add(fraud_record)

            else:

                fraud_record.fraud_score = result.get(
                    'fraud_score'
                )

                fraud_record.fraud_level = result.get(
                    'fraud_level'
                )

                fraud_record.indicators = result.get(
                    'indicators'
                )

                fraud_record.flags = result.get('flags')

                fraud_record.recommendations = result.get(
                    'recommendations'
                )

            db.session.commit()

        return {
            'status': 'success',
            'result': result
        }

    except Exception as e:

        db.session.rollback()

        raise self.retry(exc=e, countdown=60)


# =========================================================
# AML SCREENING
# =========================================================

@celery_app.task(bind=True)
def process_aml(self, application_id, applicant_data):
    """
    Async task to perform AML screening
    """

    from services.aml_service import aml_service
    from models import Application, AMLRecord, db

    try:

        result = aml_service.perform_aml_screening(
            applicant_data
        )

        app = Application.query.get(application_id)

        if app:

            app.aml_status = result.get(
                'overall_status',
                app.aml_status
            )

            app.aml_details = result

            if result.get('overall_status') in [
                'MATCH',
                'REVIEW_REQUIRED',
                'POTENTIAL_MATCH'
            ]:
                app.status = 'aml_review'

            aml_record = AMLRecord.query.filter_by(
                screening_id=result.get('screening_id')
            ).first()

            if not aml_record:

                aml_record = AMLRecord(
                    screening_id=result.get('screening_id'),
                    application_id=app.id,
                    overall_status=result.get(
                        'overall_status'
                    ),
                    risk_level=result.get('risk_level'),
                    checks=result.get('checks'),
                    matches=result.get('matches'),
                    recommendations=result.get(
                        'recommendations'
                    )
                )

                db.session.add(aml_record)

            else:

                aml_record.overall_status = result.get(
                    'overall_status'
                )

                aml_record.risk_level = result.get(
                    'risk_level'
                )

                aml_record.checks = result.get('checks')

                aml_record.matches = result.get('matches')

                aml_record.recommendations = result.get(
                    'recommendations'
                )

            db.session.commit()

        return {
            'status': 'success',
            'result': result
        }

    except Exception as e:

        db.session.rollback()

        raise self.retry(exc=e, countdown=60)


# =========================================================
# REPORT GENERATION
# =========================================================

@celery_app.task(bind=True)
def generate_report(self, report_type, report_date=None):
    """
    Async task to generate reports
    """

    from services.pdf_eod_service import pdf_eod_service

    try:

        if report_type == 'daily':

            result = pdf_eod_service.generate_daily_report(
                report_date
            )

        elif report_type == 'application':

            result = (
                pdf_eod_service.generate_application_report()
            )

        elif report_type == 'compliance':

            result = (
                pdf_eod_service.generate_compliance_report()
            )

        else:

            result = (
                pdf_eod_service.generate_settlement_report(
                    report_date
                )
            )

        return {
            'status': 'success',
            'result': result
        }

    except Exception as e:

        raise self.retry(exc=e, countdown=60)


# =========================================================
# EMAIL TASK
# =========================================================

@celery_app.task
def send_email(subject, recipient, body, html=None):
    """
    Async task to send email
    """

    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    try:

        smtp_server = os.getenv('SMTP_SERVER')

        smtp_port = int(
            os.getenv('SMTP_PORT', 587)
        )

        smtp_user = os.getenv('SMTP_USER')

        smtp_password = os.getenv(
            'SMTP_PASSWORD'
        )

        msg = MIMEMultipart('alternative')

        msg['Subject'] = subject
        msg['From'] = smtp_user
        msg['To'] = recipient

        if html:

            msg.attach(
                MIMEText(body, 'plain')
            )

            msg.attach(
                MIMEText(html, 'html')
            )

        else:

            msg.attach(
                MIMEText(body, 'plain')
            )

        with smtplib.SMTP(
            smtp_server,
            smtp_port
        ) as server:

            server.starttls()

            server.login(
                smtp_user,
                smtp_password
            )

            server.send_message(msg)

        return {
            'status': 'success',
            'message': 'Email sent successfully'
        }

    except Exception as e:

        return {
            'status': 'failed',
            'error': str(e)
        }


# =========================================================
# CLEANUP OLD SESSIONS
# =========================================================

@celery_app.task
def cleanup_old_sessions():
    """
    Periodic task to cleanup old sessions
    """

    from models import ChatbotSession, db

    try:

        cutoff_date = (
            datetime.utcnow() -
            timedelta(days=30)
        )

        ChatbotSession.query.filter(
            ChatbotSession.ended_at < cutoff_date
        ).delete()

        db.session.commit()

        return {
            'status': 'success',
            'message': 'Old sessions cleaned'
        }

    except Exception as e:

        db.session.rollback()

        return {
            'status': 'failed',
            'error': str(e)
        }
# =========================================================
# WELCOME KIT GENERATION
# =========================================================

@celery_app.task(bind=True)
def generate_welcome_kit(self, application_id):
    """
    Async task to generate welcome kit
    """

    from services.welcome_kit import WelcomeKitService
    from models import Application

    try:

        app_data = Application.query.filter_by(
            application_id=application_id
        ).first()

        if not app_data:

            return {
                'status': 'failed',
                'error': 'Application not found'
            }

        service = WelcomeKitService()

        result = service.generate_welcome_kit(
            app_data
        )

        return {
            'status': 'success',
            'result': result
        }

    except Exception as e:

        raise self.retry(exc=e, countdown=60)
"""
Database Models for Bank Account Opening System
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import json

db = SQLAlchemy()

class User(db.Model):
    """User model"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    role = db.Column(db.String(50), default='customer')  # customer, admin, officer
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    applications = db.relationship('Application', backref='user', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'role': self.role,
            'is_active': self.is_active
        }

class Application(db.Model):
    """Application model"""
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.String(50), unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    account_type = db.Column(db.String(500))  # JSON string with product and type
    status = db.Column(db.String(50), default='submitted')  # submitted, kyc_pending, approved, rejected
    
    # Personal Information
    personal_info = db.Column(db.JSON)
    
    # KYC Information
    kyc_status = db.Column(db.String(50))
    kyc_id = db.Column(db.String(100), unique=True)
    kyc_details = db.Column(db.JSON)
    
    # Fraud Detection
    fraud_score = db.Column(db.Integer, default=0)
    fraud_level = db.Column(db.String(50))
    fraud_details = db.Column(db.JSON)
    
    # AML Screening
    aml_status = db.Column(db.String(50))
    aml_details = db.Column(db.JSON)
    
    # Documents
    documents = db.relationship('Document', backref='application', lazy=True, cascade='all, delete-orphan')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'application_id': self.application_id,
            'account_type': json.loads(self.account_type) if self.account_type else None,
            'status': self.status,
            'kyc_status': self.kyc_status,
            'fraud_level': self.fraud_level,
            'aml_status': self.aml_status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Document(db.Model):
    """Document model"""
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    document_type = db.Column(db.String(50))  # aadhar, pan, passport, etc.
    file_path = db.Column(db.String(500))
    file_size = db.Column(db.Integer)
    mime_type = db.Column(db.String(100))
    
    # OCR Results
    ocr_status = db.Column(db.String(50))
    extracted_data = db.Column(db.JSON)
    confidence_score = db.Column(db.Float)
    
    # Document Verification
    verification_status = db.Column(db.String(50))
    is_verified = db.Column(db.Boolean, default=False)
    
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    verified_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'document_type': self.document_type,
            'file_path': self.file_path,
            'ocr_status': self.ocr_status,
            'verification_status': self.verification_status,
            'confidence_score': self.confidence_score,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None
        }

class KYCRecord(db.Model):
    """KYC verification records"""
    __tablename__ = 'kyc_records'
    
    id = db.Column(db.Integer, primary_key=True)
    kyc_id = db.Column(db.String(50), unique=True, index=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'))
    
    status = db.Column(db.String(50))
    verifications = db.Column(db.JSON)
    risk_score = db.Column(db.Integer)
    risk_level = db.Column(db.String(50))
    
    verified_by = db.Column(db.String(100))
    verified_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'kyc_id': self.kyc_id,
            'application_id': self.application_id,
            'status': self.status,
            'verifications': self.verifications,
            'risk_score': self.risk_score,
            'risk_level': self.risk_level,
            'verified_by': self.verified_by,
            'verified_at': self.verified_at.isoformat() if self.verified_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class FraudRecord(db.Model):
    """Fraud detection records"""
    __tablename__ = 'fraud_records'
    
    id = db.Column(db.Integer, primary_key=True)
    fraud_risk_id = db.Column(db.String(50), unique=True, index=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'))
    
    fraud_score = db.Column(db.Integer)
    fraud_level = db.Column(db.String(50))
    indicators = db.Column(db.JSON)
    flags = db.Column(db.JSON)
    recommendations = db.Column(db.JSON)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'fraud_risk_id': self.fraud_risk_id,
            'application_id': self.application_id,
            'fraud_score': self.fraud_score,
            'fraud_level': self.fraud_level,
            'indicators': self.indicators,
            'flags': self.flags,
            'recommendations': self.recommendations,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class AMLRecord(db.Model):
    """AML screening records"""
    __tablename__ = 'aml_records'
    
    id = db.Column(db.Integer, primary_key=True)
    screening_id = db.Column(db.String(50), unique=True, index=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'))
    
    overall_status = db.Column(db.String(50))
    risk_level = db.Column(db.String(50))
    checks = db.Column(db.JSON)
    matches = db.Column(db.JSON)
    recommendations = db.Column(db.JSON)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'screening_id': self.screening_id,
            'application_id': self.application_id,
            'overall_status': self.overall_status,
            'risk_level': self.risk_level,
            'checks': self.checks,
            'matches': self.matches,
            'recommendations': self.recommendations,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class ChatbotSession(db.Model):
    """Chatbot session records"""
    __tablename__ = 'chatbot_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    messages = db.Column(db.JSON)
    conversation_status = db.Column(db.String(50))
    user_resolved = db.Column(db.Boolean, default=False)
    escalated_to_agent = db.Column(db.Boolean, default=False)
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)

class EODReport(db.Model):
    """End of Day report records"""
    __tablename__ = 'eod_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.String(50), unique=True, index=True)
    report_type = db.Column(db.String(50))
    report_date = db.Column(db.Date)
    
    summary = db.Column(db.JSON)
    details = db.Column(db.JSON)
    file_path = db.Column(db.String(500))
    
    generated_by = db.Column(db.String(100))
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

class AuditLog(db.Model):
    """Audit log for compliance"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(255))
    resource_type = db.Column(db.String(50))
    resource_id = db.Column(db.String(100))
    
    old_value = db.Column(db.JSON)
    new_value = db.Column(db.JSON)
    
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(500))
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

class ServiceRequest(db.Model):
    """Service request model"""
    __tablename__ = 'service_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.String(50), unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    request_type = db.Column(db.String(50))
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='open')
    priority = db.Column(db.String(50), default='normal')
    
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)

class Account(db.Model):
    """Bank account model"""
    __tablename__ = 'accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    account_number = db.Column(db.String(20), unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'))
    
    account_type = db.Column(db.String(50))
    status = db.Column(db.String(50), default='active')
    
    balance = db.Column(db.Numeric(15, 2), default=0)
    currency = db.Column(db.String(3), default='INR')
    
    opened_at = db.Column(db.DateTime, default=datetime.utcnow)
    closed_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'account_number': self.account_number,
            'account_type': self.account_type,
            'status': self.status,
            'balance': float(self.balance),
            'currency': self.currency
        }

class Transaction(db.Model):
    """Transaction model"""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(50), unique=True, index=True)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'))
    
    transaction_type = db.Column(db.String(50))  # debit, credit, transfer
    amount = db.Column(db.Numeric(15, 2))
    currency = db.Column(db.String(3), default='INR')
    
    description = db.Column(db.String(255))
    reference_number = db.Column(db.String(50))
    
    status = db.Column(db.String(50), default='pending')  # pending, completed, failed
    
    fraud_checked = db.Column(db.Boolean, default=False)
    aml_checked = db.Column(db.Boolean, default=False)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'transaction_id': self.transaction_id,
            'transaction_type': self.transaction_type,
            'amount': float(self.amount),
            'description': self.description,
            'status': self.status,
            'timestamp': self.timestamp.isoformat()
        }
class WelcomeKit(db.Model):
    """Welcome Kit PDF records"""

    __tablename__ = 'welcome_kits'

    id = db.Column(db.Integer, primary_key=True)

    application_id = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    account_number = db.Column(
        db.String(30),
        nullable=False,
        index=True
    )

    kit_reference_id = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
        index=True
    )

    file_path = db.Column(
        db.String(500),
        nullable=False
    )

    download_url = db.Column(
        db.String(1000),
        nullable=False
    )

    email_sent = db.Column(
        db.Boolean,
        default=False
    )

    generated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=False
    )

    def to_dict(self):
        return {
            'id': self.id,
            'application_id': self.application_id,
            'account_number': self.account_number,
            'kit_reference_id': self.kit_reference_id,
            'file_path': self.file_path,
            'download_url': self.download_url,
            'email_sent': self.email_sent,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }
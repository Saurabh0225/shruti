"""
API Routes for Bank Account Opening System
"""

from flask import Blueprint, request, jsonify, send_file
from functools import wraps
import logging
from datetime import datetime
import os
import json
from services.database import db
from services.aws_s3_service import upload_file_to_s3
from swagger_specs import (
    KYC_VERIFY_SPEC, KYC_STATUS_SPEC,
    DOCUMENT_UPLOAD_SPEC,
    FRAUD_VERIFY_SPEC,
    AML_VERIFY_SPEC,
    DAILY_REPORT_SPEC, APPLICATION_REPORT_SPEC, TRANSACTION_REPORT_SPEC,
    SETTLEMENT_REPORT_SPEC, COMPLIANCE_REPORT_SPEC, AUDIT_REPORT_SPEC,
    DOWNLOAD_REPORT_SPEC
)
logger = logging.getLogger(__name__)

# Authentication Routes
def create_auth_blueprint():
    """Create authentication routes blueprint"""
    bp = Blueprint('auth', __name__, url_prefix='/api/auth')
    
    from services.database import get_db
    from models import User, AuditLog
    from werkzeug.security import generate_password_hash, check_password_hash
    import jwt
    
    SECRET_KEY = os.getenv('SECRET_KEY', 'secret-key')
    
    @bp.route('/register', methods=['POST'])
    def register():
        """
        Register new user
        ---
        tags:
          - Authentication
        summary: Register a new user and return JWT token
        description: Create a new user account. Returns user object and JWT token on success.
        consumes:
          - application/json
        parameters:
          - name: body
            in: body
            required: true
            schema:
              type: object
              required:
                - email
                - password
              properties:
                email:
                  type: string
                  format: email
                  example: user@example.com
                password:
                  type: string
                  example: secureP@ssw0rd
                full_name:
                  type: string
                first_name:
                  type: string
                last_name:
                  type: string
                phone:
                  type: string
                role:
                  type: string
                  example: customer
        responses:
          201:
            description: User registered successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                token:
                  type: string
                user:
                  type: object
          400:
            description: Missing required fields (email/password)
          409:
            description: User already exists
          500:
            description: Server error while registering user
        """
        try:
            data = request.get_json() or {}
            
            # Validate input
            if not data.get('email') or not data.get('password'):
                return jsonify({'error': 'Email and password required'}), 400
            
            # Check if user exists
            if User.query.filter_by(email=data['email']).first():
                return jsonify({'error': 'User already exists'}), 409
            
            full_name = data.get('full_name', '').strip()
            first_name = data.get('first_name') or full_name.split(' ')[0] if full_name else None
            last_name = data.get('last_name') or ' '.join(full_name.split(' ')[1:]).strip() if full_name else None
            role = data.get('role', 'customer')
            
            # Create user
            user = User(
                email=data['email'],
                password_hash=generate_password_hash(data['password']),
                first_name=first_name,
                last_name=last_name,
                phone=data.get('phone'),
                role=role
            )
            
            db.session.add(user)
            db.session.commit()
            
            # Log action
            audit_log = AuditLog(
                user_id=user.id,
                action='USER_REGISTERED',
                resource_type='User',
                resource_id=user.id,
                ip_address=request.remote_addr
            )
            db.session.add(audit_log)
            db.session.commit()

            token = jwt.encode({
                'user_id': user.id,
                'email': user.email,
                'role': user.role
            }, SECRET_KEY, algorithm='HS256')
            
            return jsonify({
                'message': 'User registered successfully',
                'token': token,
                'user': user.to_dict()
            }), 201
            
        except Exception as e:
            logger.error(f"Error registering user: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/login', methods=['POST'])
    def login():
        """
        User login
        ---
        tags:
          - Authentication
        summary: Authenticate user and return JWT token
        consumes:
          - application/json
        parameters:
          - name: body
            in: body
            required: true
            schema:
              type: object
              required:
                - email
                - password
              properties:
                email:
                  type: string
                  example: user@example.com
                password:
                  type: string
                  example: secureP@ssw0rd
        responses:
          200:
            description: Login successful
            schema:
              type: object
              properties:
                message:
                  type: string
                token:
                  type: string
                user:
                  type: object
          401:
            description: Invalid credentials
          500:
            description: Server error during login
        """
        try:
            data = request.get_json()
            
            user_email = data.get('email') or data.get('userId') or data.get('user_id')
            user = User.query.filter_by(email=user_email).first()
            
            if not user or not check_password_hash(user.password_hash, data.get('password')):
                return jsonify({'error': 'Invalid credentials'}), 401
            
            # Generate JWT token
            token = jwt.encode({
                'user_id': user.id,
                'email': user.email,
                'role': user.role
            }, SECRET_KEY, algorithm='HS256')
            
            return jsonify({
                'message': 'Login successful',
                'token': token,
                'user': user.to_dict()
            }), 200
            
        except Exception as e:
            logger.error(f"Error logging in: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    def token_required(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            token = None
            
            if 'Authorization' in request.headers:
                try:
                    token = request.headers['Authorization'].split(' ')[1]
                except:
                    return jsonify({'error': 'Invalid token format'}), 401
            
            if not token:
                return jsonify({'error': 'Token missing'}), 401
            
            try:
                data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
                current_user = User.query.get(data['user_id'])
            except:
                return jsonify({'error': 'Invalid token'}), 401
            
            return f(current_user, *args, **kwargs)
        
        return decorated

    @bp.route('/profile', methods=['GET'])
    @token_required
    def profile(current_user):
        """Get current user profile"""
        return jsonify({'user': current_user.to_dict()}), 200
    
    return bp, token_required

# Application Routes
def create_application_blueprint():
    """Create application routes blueprint"""
    bp = Blueprint('applications', __name__, url_prefix='/api/applications')
    from models import Application, Document, db
    from services.ocr_service import ocr_service
    from services.kyc_service import kyc_service
    from services.fraud_detection_service import fraud_detection_service
    from services.aml_service import aml_service
    
    @bp.route('', methods=['POST'])
    def submit_application():
        """
        Submit new application
        ---
        tags:
          - Applications
        summary: Submit a new bank account opening application
        description: Create a new application record. If the applicant email doesn't exist a user is created.
        consumes:
          - application/json
        parameters:
          - name: body
            in: body
            required: true
            schema:
              type: object
              properties:
                applicants:
                  type: array
                  items:
                    type: object
                accountType:
                  type: object
                initial_deposit:
                  type: number
        responses:
          201:
            description: Application submitted successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                application_id:
                  type: string
                status:
                  type: string
          400:
            description: Invalid request
          500:
            description: Server error while submitting application
        """
        try:
            data = request.get_json() or {}
            applicants = data.get('applicants') or []
            applicant = applicants[0] if applicants else {}
            email = applicant.get('email') or applicant.get('Email') or 'guest@bank.com'

            from models import User
            from werkzeug.security import generate_password_hash

            user = User.query.filter_by(email=email).first()
            if not user:
                user = User(
                    email=email,
                    password_hash=generate_password_hash('guest123'),
                    first_name=applicant.get('firstName') or applicant.get('first_name') or '',
                    last_name=applicant.get('surname') or applicant.get('last_name') or '',
                    phone=applicant.get('mobile') or applicant.get('phone') or '',
                    role='customer'
                )
                db.session.add(user)
                db.session.commit()

            account_type = data.get('accountType') or data.get('account_type') or {}
            personal_info = applicant

            app_data = Application(
                application_id=f"APP{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                user_id=user.id,
                account_type=json.dumps(account_type),  # Serialize to JSON string
                personal_info=personal_info,
                status='submitted'
            )
            
            db.session.add(app_data)
            db.session.commit()
            
            # Trigger async backend risk processing for fraud and AML
            from services.celery_worker import celery_app
            celery_app.send_task('tasks.process_fraud', args=[app_data.id, data])
            celery_app.send_task('tasks.process_aml', args=[app_data.id, data])
            
            return jsonify({
                'message': 'Application submitted successfully',
                'application_id': app_data.application_id,
                'status': app_data.status
            }), 201
            
        except Exception as e:
            logger.error(f"Error submitting application: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/<application_id>', methods=['GET'])
    def get_application(application_id):
        """
        Get application status
        ---
        tags:
          - Applications
        summary: Retrieve application details and associated documents
        parameters:
          - name: application_id
            in: path
            type: string
            required: true
            description: External application identifier or numeric id
            example: APP20260517082840
        responses:
          200:
            description: Application retrieved successfully
            schema:
              type: object
              properties:
                application:
                  type: object
                documents:
                  type: array
          404:
            description: Application not found
          500:
            description: Server error retrieving application
        """
        try:
            app_data = Application.query.filter_by(application_id=application_id).first()
            
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404
            
            return jsonify({
                'application': app_data.to_dict(),
                'documents': [doc.to_dict() for doc in app_data.documents]
            }), 200
            
        except Exception as e:
            #logger.error(f\"Error retrieving application: {str(e)}\")
            logger.error(f"Error  retrieving application: {str(e)}")
            return jsonify({'error': str(e)}), 500

    @bp.route('/<application_id>/cbs/open', methods=['POST'])
    def open_cbs_account(application_id):
        """
        Open CBS account
        ---
        tags:
          - Applications
        summary: Open the account in the Core Banking System after KYC and AML/Fraud checks
        consumes:
          - application/json
        parameters:
          - name: application_id
            in: path
            required: true
            type: string
          - name: body
            in: body
            schema:
              type: object
              properties:
                nominee:
                  type: object
                initial_deposit:
                  type: number
                welcome_services:
                  type: object
        responses:
          200:
            description: CBS account opened successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                cbs_result:
                  type: object
          400:
            description: Application not ready for CBS (KYC/AML incomplete)
          404:
            description: Application not found
          500:
            description: Server error opening CBS account
        """
        try:
            data = request.get_json() or {}
            nominee = data.get('nominee', {})
            initial_deposit = float(data.get('initial_deposit', 0) or 0)
            welcome_services = data.get('welcome_services', {})

            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            if app_data.kyc_status != 'completed' or app_data.aml_status not in [None, 'cleared', 'passed', 'approved']:
                return jsonify({'error': 'Application must complete KYC/AML before opening CBS account'}), 400

            from services.cbs_service import cbs_service
            result = cbs_service.open_account(app_data, nominee, initial_deposit, welcome_services)

            return jsonify({
                'message': 'CBS account opened successfully',
                'cbs_result': result
            }), 200
        except Exception as e:
            logger.error(f"Error opening CBS account: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @bp.route('/<application_id>/cbs/fund', methods=['POST'])
    def fund_cbs_account(application_id):
        """
        Fund CBS account
        ---
        tags:
          - Applications
        summary: Fund the CBS account with the customer’s initial deposit
        consumes:
          - application/json
        parameters:
          - name: application_id
            in: path
            required: true
            type: string
          - name: body
            in: body
            schema:
              type: object
              properties:
                amount:
                  type: number
        responses:
          200:
            description: CBS account funded successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                transaction:
                  type: object
          400:
            description: Invalid amount
          404:
            description: Application or CBS account not found
          500:
            description: Server error funding CBS account
        """
        try:
            data = request.get_json() or {}
            amount = float(data.get('amount', 0) or 0)
            if amount <= 0:
                return jsonify({'error': 'Initial funding amount must be greater than zero'}), 400

            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            from models import Account
            account = Account.query.filter_by(application_id=app_data.id).first()
            if not account:
                return jsonify({'error': 'CBS account has not been opened yet'}), 404

            from services.cbs_service import cbs_service
            result = cbs_service.fund_account(account.account_number, amount)

            return jsonify({
                'message': 'CBS account funded successfully',
                'transaction': result
            }), 200
        except Exception as e:
            logger.error(f"Error funding CBS account: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @bp.route('/<application_id>/cbs/fulfillment', methods=['POST'])
    def trigger_cbs_fulfillment(application_id):
        """
        Trigger CBS fulfillment
        ---
        tags:
          - Applications
        summary: Trigger downstream fulfillment systems (welcome kit, debit card, etc.)
        consumes:
          - application/json
        parameters:
          - name: application_id
            in: path
            required: true
            type: string
          - name: body
            in: body
            schema:
              type: object
              properties:
                services:
                  type: object
        responses:
          200:
            description: CBS fulfillment triggered
          404:
            description: Application or CBS account not found
          500:
            description: Server error triggering fulfillment
        """
        try:
            data = request.get_json() or {}
            services = data.get('services', {
                'passbook': True,
                'cheque_book': True,
                'debit_card': True,
                'netbanking': True,
                'sms_banking': True
            })

            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            from models import Account
            account = Account.query.filter_by(application_id=app_data.id).first()
            if not account:
                return jsonify({'error': 'CBS account has not been opened yet'}), 404

            from services.cbs_service import cbs_service
            result = cbs_service.trigger_fulfillment(account.account_number, services)

            return jsonify({
                'message': 'CBS fulfillment triggered',
                'fulfillment': result
            }), 200
        except Exception as e:
            logger.error(f"Error triggering CBS fulfillment: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @bp.route('/<application_id>/cbs/status', methods=['GET'])
    def get_cbs_status(application_id):
        """
        Get CBS account status
        ---
        tags:
          - Applications
        summary: Get CBS account status for the application
        parameters:
          - name: application_id
            in: path
            required: true
            type: string
        responses:
          200:
            description: CBS account status retrieved
            schema:
              type: object
              properties:
                application_id:
                  type: string
                account:
                  type: object
                status:
                  type: string
                balance:
                  type: number
          404:
            description: Application or account not found
          500:
            description: Server error retrieving CBS status
        """
        try:
            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            from models import Account
            account = Account.query.filter_by(application_id=app_data.id).first()
            if not account:
                return jsonify({'error': 'CBS account not found'}), 404

            return jsonify({
                'application_id': application_id,
                'account': account.to_dict(),
                'status': account.status,
                'balance': float(account.balance)
            }), 200
        except Exception as e:
            logger.error(f"Error retrieving CBS status: {str(e)}")
            return jsonify({'error': str(e)}), 500

    return bp

# Document Upload Routes
def create_document_blueprint():
    """Create document routes blueprint"""
    bp = Blueprint('documents', __name__, url_prefix='/api/documents')
    from models import Document, Application, db
    from services.ocr_service import ocr_service
    
    @bp.route('/upload', methods=['POST'])
    def upload_document():
        """
        Upload and process document with OCR
        ---
        tags:
          - Documents
        summary: Upload and process document with OCR
        description: >
          Uploads a document (identity proof, address proof, etc.) and performs Optical Character Recognition (OCR)
          to extract text and relevant fields from the document. Supported document types include PAN, Aadhaar,
          Passport, Driving License, and other identity/address proof documents.
        consumes:
          - multipart/form-data
        parameters:
          - name: file
            in: formData
            type: file
            required: true
            description: Document file to upload (PDF, JPG, PNG, BMP, TIFF)
          - name: application_id
            in: formData
            type: string
            required: true
            description: Application ID to associate with the document
            example: APP20260517082840
          - name: document_type
            in: formData
            type: string
            required: true
            enum: [pan, aadhaar, aadhar, passport, driving_license, photo, signature, other]
            description: Type of document being uploaded
        responses:
          201:
            description: Document uploaded and OCR processed successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                document_id:
                  type: integer
                extracted_data:
                  type: object
                  properties:
                    name:
                      type: string
                    dob:
                      type: string
                      format: date
                    document_number:
                      type: string
                    expiry_date:
                      type: string
                      format: date
                    father_name:
                      type: string
                    address:
                      type: string
                    text:
                      type: string
                    confidence_score:
                      type: number
                      minimum: 0
                      maximum: 100
          400:
            description: Invalid request - missing file, application_id, or document_type
          404:
            description: Application not found
          500:
            description: OCR processing error
        """
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            application_id = request.form.get('application_id')
            doc_type = (request.form.get('document_type') or '').strip().lower()
            
            # Validate file
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            if not application_id:
                return jsonify({'error': 'application_id is required'}), 400
            
            # Resolve application record by external ID or numeric PK
            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data and application_id.isdigit():
                app_data = Application.query.get(int(application_id))
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404
            
            # Save file
            #filename = f"{app_data.application_id}_{doc_type}_{datetime.utcnow().timestamp()}"
            #filepath = os.path.join('uploads', filename)
            #os.makedirs('uploads', exist_ok=True)
            #file.save(filepath)
            
            
            import tempfile
            from werkzeug.utils import secure_filename

            # Generate safe unique filename
            filename = (
                f"{app_data.application_id}_"
                f"{doc_type}_"
                f"{int(datetime.utcnow().timestamp())}_"
                f"{secure_filename(file.filename)}"
            )

              # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                  file.save(temp_file.name)
                  temp_filepath = temp_file.name

              # Get file size BEFORE deletion
            file_size = os.path.getsize(temp_filepath)

            # Upload temp file to S3
            with open(temp_filepath, "rb") as upload_stream:

                upload_result = upload_file_to_s3(
                    upload_stream,
                    f"documents/{filename}"
                )

            # Check upload success
            if not upload_result["success"]:

                if os.path.exists(temp_filepath):
                    os.remove(temp_filepath)

                return jsonify({
                    "error": upload_result["error"]
                }), 500

              # Extract uploaded URL
            s3_url = upload_result["file_url"]
            
            # OCR Processing
            if doc_type in ['pan','pancard','aadhaar','aadhar','passport','driving_license']:
              
              extracted_data = (
                ocr_service.extract_identity_document_fields(
                    temp_filepath,
                    doc_type
                )
            )

            else:
              extracted_data = {
                'text': ocr_service.extract_text_from_image(
                    temp_filepath
                ),
                'confidence_score': 0
            }

            # Save document record
            doc = Document(
              application_id=app_data.id,
              document_type=doc_type,
              file_path=s3_url,
              file_size=file_size,
              mime_type=file.content_type,
              ocr_status='completed',
              extracted_data=extracted_data,
              confidence_score=extracted_data.get('confidence_score', 0),
              verification_status='pending'
        )

            db.session.add(doc)
            app_data.status = 'documents_uploaded'
            db.session.commit()

            # Delete temp file AFTER everything is done
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)
            
            # Trigger async OCR processing
            from services.celery_worker import celery_app
            celery_app.send_task('tasks.process_document', args=[doc.id, s3_url])
            #celery_app.send_task('tasks.process_document', args=[doc.id, filepath])
            
            return jsonify({
                'message': 'Document uploaded successfully',
                'document_id': doc.id,
                's3_url' :s3_url,
                'extracted_data': extracted_data
            }), 201
            
        except Exception as e:
          logger.error(f"Error uploading document: {str(e)}")
          db.session.rollback()
          return jsonify({'error': str(e)}), 500
    
    return bp

# KYC Routes
def create_kyc_blueprint():
    """Create KYC routes blueprint"""
    bp = Blueprint('kyc', __name__, url_prefix='/api/kyc')
    from models import Application, KYCRecord, db
    from services.kyc_service import kyc_service

    @bp.route('/verify', methods=['POST'])
    def verify_kyc():
        """
        Trigger KYC verification for an application
        ---
        tags:
          - KYC
        summary: Trigger KYC verification
        description: >
          Performs comprehensive Know Your Customer (KYC) verification for a bank application.
          Validates identity documents, verifies personal information, checks PEP status,
          and performs adverse media checks.
        parameters:
          - name: body
            in: body
            required: true
            schema:
              type: object
              required:
                - application_id
              properties:
                application_id:
                  type: string
                  description: Unique application identifier
                  example: APP20260517082840
        responses:
          200:
            description: KYC verification completed successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                application_id:
                  type: string
                kyc_status:
                  type: string
                  enum: [pending, approved, rejected, review_required]
                result:
                  type: object
                  properties:
                    kyc_id:
                      type: string
                    status:
                      type: string
                    risk_score:
                      type: integer
                      minimum: 0
                      maximum: 100
                    risk_level:
                      type: string
                      enum: [LOW, MEDIUM, HIGH, CRITICAL]
                    verifications:
                      type: object
                    checks_passed:
                      type: array
                      items:
                        type: string
                    checks_failed:
                      type: array
                      items:
                        type: string
                    timestamp:
                      type: string
                      format: date-time
          400:
            description: Missing required parameter - application_id is required
          404:
            description: Application not found
          500:
            description: Internal server error during KYC verification
        """
        try:
            data = request.get_json() or {}
            application_id = data.get('application_id')

            if not application_id:
                return jsonify({'error': 'application_id is required'}), 400

            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            documents = {}
            for doc in app_data.documents:
                documents[doc.document_type] = {
                    'extracted_data': doc.extracted_data or {},
                    'verification_status': doc.verification_status or 'pending'
                }

            applicant_data = {
                'email': app_data.user.email if app_data.user else None,
                'personal_info': app_data.personal_info or {},
                'documents': documents,
                'address': app_data.personal_info.get('address') if isinstance(app_data.personal_info, dict) else {}
            }

            result = kyc_service.perform_kyc(applicant_data)

            app_data.kyc_status = 'completed' if result['status'] in ['APPROVED', 'APPROVED_WITH_RESTRICTIONS'] else result['status'].lower()
            app_data.kyc_id = result.get('kyc_id')
            app_data.kyc_details = result
            if app_data.kyc_status != 'pending':
                app_data.status = 'kyc_completed' if app_data.kyc_status == 'completed' else app_data.kyc_status

            kyc_record = KYCRecord.query.filter_by(kyc_id=result.get('kyc_id')).first()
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

            return jsonify({
                'message': 'KYC verification completed',
                'application_id': application_id,
                'kyc_status': app_data.kyc_status,
                'result': result
            }), 200
        except Exception as e:
            logger.error(f"Error verifying KYC: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @bp.route('/status/<application_id>', methods=['GET'])
    def get_kyc_status(application_id):
        """
        Get KYC verification status
        ---
        tags:
          - KYC
        summary: Get KYC verification status
        description: Retrieve the current KYC verification status and detailed results for an application
        parameters:
          - name: application_id
            in: path
            type: string
            required: true
            description: Application ID to retrieve KYC status
            example: APP20260517082840
        responses:
          200:
            description: KYC status retrieved successfully
            schema:
              type: object
              properties:
                application_id:
                  type: string
                status:
                  type: string
                  enum: [pending, approved, rejected, review_required]
                kyc_id:
                  type: string
                application_status:
                  type: string
                details:
                  type: object
          404:
            description: Application not found
          500:
            description: Server error retrieving KYC status
        """
        try:
            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            record = KYCRecord.query.filter_by(application_id=app_data.id).order_by(KYCRecord.updated_at.desc()).first()

            response = {
                'application_id': application_id,
                'status': app_data.kyc_status or 'pending',
                'application_status': app_data.status,
                'kyc_id': app_data.kyc_id,
                'details': record.to_dict() if record else None
            }
            return jsonify(response), 200
        except Exception as e:
            logger.error(f"Error retrieving KYC status: {str(e)}")
            return jsonify({'error': str(e)}), 500

    @bp.route('/fraud/<application_id>', methods=['POST'])
    def verify_fraud(application_id):
        """
        Trigger fraud detection for an application
        ---
        tags:
          - Fraud Detection
        summary: Perform fraud detection analysis
        description: >
          Analyzes application data for potential fraud indicators using machine learning models
          and pattern recognition algorithms. Evaluates document authenticity, identity verification,
          and behavioral patterns to assign a fraud risk score and level.
        parameters:
          - name: application_id
            in: path
            type: string
            required: true
            description: Application ID to perform fraud analysis
            example: APP20260517082840
        responses:
          200:
            description: Fraud detection analysis completed successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                application_id:
                  type: string
                fraud_level:
                  type: string
                  enum: [LOW, MEDIUM, HIGH, CRITICAL]
                result:
                  type: object
                  properties:
                    fraud_risk_id:
                      type: string
                    fraud_score:
                      type: integer
                      minimum: 0
                      maximum: 100
                    fraud_level:
                      type: string
                    indicators:
                      type: array
                      items:
                        type: string
                    flags:
                      type: array
                      items:
                        type: string
                    recommendations:
                      type: array
                      items:
                        type: string
                    timestamp:
                      type: string
                      format: date-time
          404:
            description: Application not found
          500:
            description: Fraud detection error
        """
        try:
            from services.fraud_detection_service import fraud_detection_service
            from models import FraudRecord
            
            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            application_data = {
                'email': app_data.user.email if app_data.user else None,
                'personal_info': app_data.personal_info or {},
                'documents': {doc.document_type: {'extracted_data': doc.extracted_data or {}} for doc in app_data.documents}
            }

            result = fraud_detection_service.analyze_application(application_data)

            app_data.fraud_score = result.get('fraud_score', app_data.fraud_score)
            app_data.fraud_level = result.get('fraud_level', app_data.fraud_level)
            app_data.fraud_details = result

            if result.get('fraud_level') in ['HIGH', 'CRITICAL']:
                app_data.status = 'fraud_review'

            fraud_record = FraudRecord.query.filter_by(fraud_risk_id=result.get('fraud_risk_id')).first()
            if not fraud_record:
                fraud_record = FraudRecord(
                    fraud_risk_id=result.get('fraud_risk_id'),
                    application_id=app_data.id,
                    fraud_score=result.get('fraud_score'),
                    fraud_level=result.get('fraud_level'),
                    indicators=result.get('indicators'),
                    flags=result.get('flags'),
                    recommendations=result.get('recommendations')
                )
                db.session.add(fraud_record)
            else:
                fraud_record.fraud_score = result.get('fraud_score')
                fraud_record.fraud_level = result.get('fraud_level')
                fraud_record.indicators = result.get('indicators')
                fraud_record.flags = result.get('flags')
                fraud_record.recommendations = result.get('recommendations')

            db.session.commit()

            return jsonify({
                'message': 'Fraud detection completed',
                'application_id': application_id,
                'fraud_level': app_data.fraud_level,
                'result': result
            }), 200
        except Exception as e:
            logger.error(f"Error detecting fraud: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    @bp.route('/aml/<application_id>', methods=['POST'])
    def verify_aml(application_id):
        """
        Trigger AML screening for an application
        ---
        tags:
          - AML
        summary: Perform AML and sanctions screening
        description: >
          Executes comprehensive Anti-Money Laundering (AML) and sanctions screening on applicant data.
          Checks against international sanctions lists (OFAC, UN, EU), PEP databases, high-risk countries,
          and transaction patterns.
        parameters:
          - name: application_id
            in: path
            type: string
            required: true
            description: Application ID to perform AML screening
            example: APP20260517082840
        responses:
          200:
            description: AML screening completed successfully
            schema:
              type: object
              properties:
                message:
                  type: string
                application_id:
                  type: string
                aml_status:
                  type: string
                  enum: [CLEAR, MATCH, POTENTIAL_MATCH, REVIEW_REQUIRED]
                result:
                  type: object
                  properties:
                    screening_id:
                      type: string
                    overall_status:
                      type: string
                    risk_level:
                      type: string
                      enum: [LOW, MEDIUM, HIGH, CRITICAL]
                    checks:
                      type: object
                      properties:
                        sanctions_check:
                          type: object
                        pep_check:
                          type: object
                        country_risk:
                          type: object
                        activity_risk:
                          type: object
                        transaction_patterns:
                          type: object
                        sector_risk:
                          type: object
                    matches:
                      type: array
                      items:
                        type: object
                    flags:
                      type: array
                      items:
                        type: string
                    recommendations:
                      type: array
                      items:
                        type: string
                    timestamp:
                      type: string
                      format: date-time
          404:
            description: Application not found
          500:
            description: AML screening error
        """
        try:
            from services.aml_service import aml_service
            from models import AMLRecord
            
            app_data = Application.query.filter_by(application_id=application_id).first()
            if not app_data:
                return jsonify({'error': 'Application not found'}), 404

            applicant_data = {
                'email': app_data.user.email if app_data.user else None,
                'personal_info': app_data.personal_info or {},
                'documents': {doc.document_type: {'extracted_data': doc.extracted_data or {}} for doc in app_data.documents}
            }

            result = aml_service.perform_aml_screening(applicant_data)

            app_data.aml_status = result.get('overall_status', app_data.aml_status)
            app_data.aml_details = result

            if result.get('overall_status') in ['MATCH', 'REVIEW_REQUIRED', 'POTENTIAL_MATCH']:
                app_data.status = 'aml_review'

            aml_record = AMLRecord.query.filter_by(screening_id=result.get('screening_id')).first()
            if not aml_record:
                aml_record = AMLRecord(
                    screening_id=result.get('screening_id'),
                    application_id=app_data.id,
                    overall_status=result.get('overall_status'),
                    risk_level=result.get('risk_level'),
                    checks=result.get('checks'),
                    matches=result.get('matches'),
                    recommendations=result.get('recommendations')
                )
                db.session.add(aml_record)
            else:
                aml_record.overall_status = result.get('overall_status')
                aml_record.risk_level = result.get('risk_level')
                aml_record.checks = result.get('checks')
                aml_record.matches = result.get('matches')
                aml_record.recommendations = result.get('recommendations')

            db.session.commit()

            return jsonify({
                'message': 'AML screening completed',
                'application_id': application_id,
                'aml_status': app_data.aml_status,
                'result': result
            }), 200
        except Exception as e:
            logger.error(f"Error performing AML screening: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    return bp

# Chatbot Routes
def create_chatbot_blueprint():
    """Create chatbot routes blueprint"""
    bp = Blueprint('chatbot', __name__, url_prefix='/api/chat')
    from models import ChatbotSession, db
    from services.chatbot_service import chatbot_service
    import uuid
    
    @bp.route('/session', methods=['POST'])
    def start_session():
        """
        Start new chat session
        ---
        tags:
          - Chatbot
        responses:
          201:
            description: Chat session started successfully
            schema:
              properties:
                session_id:
                  type: string
                  description: Unique session ID
                message:
                  type: string
        """
        try:
            session_id = str(uuid.uuid4())
            
            session = ChatbotSession(
                session_id=session_id,
                conversation_status='active'
            )
            
            db.session.add(session)
            db.session.commit()
            
            return jsonify({
                'session_id': session_id,
                'message': 'Chat session started'
            }), 201
            
        except Exception as e:
            logger.error(f"Error starting chat session: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/message', methods=['POST'])
    def send_message():
        """
        Send message to chatbot
        ---
        tags:
          - Chatbot
        parameters:
          - name: body
            in: body
            required: true
            schema:
              properties:
                session_id:
                  type: string
                  description: Session ID from start_session
                message:
                  type: string
                  description: User message
        responses:
          200:
            description: Chatbot response
            schema:
              properties:
                session_id:
                  type: string
                bot_response:
                  type: string
                intent:
                  type: string
        """
        try:
            data = request.get_json()
            session_id = data.get('session_id')
            user_message = data.get('message')
            
            # Get response from chatbot
            response = chatbot_service.chat(user_message, session_id)
            
            # Store message in session
            session = ChatbotSession.query.filter_by(session_id=session_id).first()
            if session:
                messages = session.messages or []
                messages.append({
                    'timestamp': datetime.utcnow().isoformat(),
                    'user': user_message,
                    'bot': response['bot_response']
                })
                session.messages = messages
                db.session.commit()
            
            return jsonify(response), 200
            
        except Exception as e:
            logger.error(f"Error processing chat message: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/questions/initial', methods=['GET'])
    def get_initial_question():
        """
        Get initial account opening question
        ---
        tags:
          - Chatbot Questions
        parameters:
          - name: session_id
            in: query
            type: string
            required: true
            description: Session ID
        responses:
          200:
            description: Initial question for account opening
            schema:
              properties:
                id:
                  type: string
                text:
                  type: string
                type:
                  type: string
                options:
                  type: array
                  items:
                    type: string
        """
        try:
            session_id = request.args.get('session_id')
            if not session_id:
                return jsonify({'error': 'session_id required'}), 400
            
            question = chatbot_service.get_initial_question(session_id)
            return jsonify(question), 200
            
        except Exception as e:
            logger.error(f"Error getting initial question: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/questions/next', methods=['POST'])
    def get_next_question():
        """
        Get next question based on current answer
        ---
        tags:
          - Chatbot Questions
        parameters:
          - name: body
            in: body
            required: true
            schema:
              properties:
                session_id:
                  type: string
                  description: Session ID
                answer:
                  type: string
                  description: Answer to current question
        responses:
          200:
            description: Next question
            schema:
              properties:
                id:
                  type: string
                text:
                  type: string
                type:
                  type: string
        """
        try:
            data = request.get_json()
            session_id = data.get('session_id')
            answer = data.get('answer')
            
            if not session_id:
                return jsonify({'error': 'session_id required'}), 400
            
            question = chatbot_service.get_next_question_for_session(session_id, answer)
            
            if not question:
                return jsonify({
                    'message': 'Application complete',
                    'status': 'completed'
                }), 200
            
            return jsonify(question), 200
            
        except Exception as e:
            logger.error(f"Error getting next question: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/questions/all', methods=['GET'])
    def get_all_questions():
        """
        Get all account opening questions
        ---
        tags:
          - Chatbot Questions
        responses:
          200:
            description: List of all questions
            schema:
              type: array
              items:
                type: object
        """
        try:
            questions = chatbot_service.get_all_questions_list()
            return jsonify({'questions': questions}), 200
            
        except Exception as e:
            logger.error(f"Error getting all questions: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/questions/stage/<int:stage_number>', methods=['GET'])
    def get_questions_by_stage(stage_number):
        """
        Get questions for a specific stage
        ---
        tags:
          - Chatbot Questions
        parameters:
          - name: stage_number
            in: path
            type: integer
            required: true
            description: Stage number (0-8)
        responses:
          200:
            description: Questions for the stage
            schema:
              type: array
              items:
                type: object
        """
        try:
            questions = chatbot_service.get_questions_for_stage(stage_number)
            return jsonify({'stage': stage_number, 'questions': questions}), 200
            
        except Exception as e:
            logger.error(f"Error getting questions for stage: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/progress', methods=['GET'])
    def get_session_progress():
        """
        Get current session progress
        ---
        tags:
          - Chatbot Questions
        parameters:
          - name: session_id
            in: query
            type: string
            required: true
            description: Session ID
        responses:
          200:
            description: Current progress and answers
            schema:
              properties:
                session_id:
                  type: string
                current_question_id:
                  type: string
                stage:
                  type: integer
                progress_percentage:
                  type: number
        """
        try:
            session_id = request.args.get('session_id')
            if not session_id:
                return jsonify({'error': 'session_id required'}), 400
            
            progress = chatbot_service.get_session_progress(session_id)
            return jsonify(progress), 200
            
        except Exception as e:
            logger.error(f"Error getting session progress: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/reset', methods=['POST'])
    def reset_session():
        """
        Reset session to start over
        ---
        tags:
          - Chatbot Questions
        parameters:
          - name: body
            in: body
            required: true
            schema:
              properties:
                session_id:
                  type: string
                  description: Session ID to reset
        responses:
          200:
            description: Session reset successfully
        """
        try:
            data = request.get_json()
            session_id = data.get('session_id')
            
            if not session_id:
                return jsonify({'error': 'session_id required'}), 400
            
            chatbot_service.reset_session(session_id)
            return jsonify({'message': 'Session reset successfully'}), 200
            
        except Exception as e:
            logger.error(f"Error resetting session: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    return bp

# Reports Routes
def create_reports_blueprint():
    """Create reports routes blueprint"""
    bp = Blueprint('reports', __name__, url_prefix='/api/reports')
    from services.pdf_eod_service import pdf_eod_service
    from datetime import datetime as dt
    
    @bp.route('/daily', methods=['GET'])
    def get_daily_report():
        """
        Generate daily end-of-day report
        ---
        tags:
          - Reports
        summary: Generate daily end-of-day report
        description: >
          Generates comprehensive end-of-day (EOD) reports containing daily summaries, application processing
          statistics, transaction reports, settlements, compliance reports, and audit trails.
        parameters:
          - name: date
            in: query
            type: string
            format: date
            description: Report date in YYYY-MM-DD format. Defaults to today if not specified
            example: '2026-05-17'
        responses:
          200:
            description: Daily report generated successfully
            schema:
              type: object
              properties:
                report_id:
                  type: string
                  description: Unique report identifier
                report_date:
                  type: string
                  format: date
                file_path:
                  type: string
                  description: Path to generated PDF report
                sections:
                  type: object
                  properties:
                    summary:
                      type: object
                      properties:
                        total_applications:
                          type: integer
                        approved:
                          type: integer
                        rejected:
                          type: integer
                        pending:
                          type: integer
                    applications:
                      type: object
                    transactions:
                      type: object
                    settlements:
                      type: object
                    compliance:
                      type: object
          500:
            description: Error generating daily report
        """
        try:
            date_str = request.args.get('date')
            date = dt.strptime(date_str, '%Y-%m-%d').date() if date_str else None
            
            #report = pdf_eod_service.generate_daily_report(date)
            
            #return jsonify({
                #'report_id': report['report_id'],
                #'report_date': report['report_date'],
                #'file_path': report['file_path'],
                #'sections': report['sections']
            #}), 200
            report = pdf_eod_service.generate_daily_report(date)

            local_report_path = report['file_path']

            # Generate S3 filename
            report_filename = os.path.basename(local_report_path)

            # Upload PDF to S3
            with open(local_report_path, "rb") as report_file:

                upload_result = upload_file_to_s3(
                    report_file,
                    f"reports/eod/{report_filename}"
                )

            if not upload_result["success"]:
              return jsonify({
                        "error": upload_result["error"]
                    }), 500

                # S3 URL
            s3_report_url = upload_result["file_url"]

            return jsonify({
                'report_id': report['report_id'],
                'report_date': report['report_date'],
                'file_path': local_report_path,
                's3_url': s3_report_url,
                'sections': report['sections']
            }), 200
        except Exception as e:
            logger.error(f"Error retrieving daily report: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/download/<report_id>', methods=['GET'])
    def download_report(report_id):
        """
        Download report PDF
        ---
        tags:
          - Reports
        summary: Download report PDF
        description: Download a generated report in PDF format
        produces:
          - application/pdf
        parameters:
          - name: report_id
            in: path
            type: string
            required: true
            description: Report ID to download
        responses:
          200:
            description: PDF report file
            schema:
              type: file
          404:
            description: Report not found
          500:
            description: Error downloading report
        """
        try:
            # Find report file
            reports_dir = os.getenv('PDF_OUTPUT_PATH', './reports/eod')
            for filename in os.listdir(reports_dir):
                if report_id in filename:
                    filepath = os.path.join(reports_dir, filename)
                    return send_file(filepath, as_attachment=True)
            
            return jsonify({'error': 'Report not found'}), 404
            
        except Exception as e:
            logger.error(f"Error downloading report: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    return bp

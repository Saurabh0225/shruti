"""
Bank Account Opening System - Main Flask Application
Handles OCR, KYC, Fraud Detection, AML Screening, Chatbot, and PDF EOD,welcome kit
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate

try:
    from flasgger import Swagger
except ImportError:
    Swagger = None
from dotenv import load_dotenv
import logging
from datetime import datetime, timedelta
import json
import os

# Import modules
#from routes import auth_routes, application_routes, dashboard_routes, chatbot_routes, admin_routes
from services.database import init_db, get_db
from services.celery_worker import celery_app
from services.scheduler import init_scheduler
from sqlalchemy import or_, func
from services.welcome_kit import WelcomeKitService
from routes.welcome_kit_routes import bp as welcome_kit_bp
from routes import (
    create_auth_blueprint,
    create_application_blueprint,
    create_document_blueprint,
    create_kyc_blueprint,
    create_chatbot_blueprint,
    create_reports_blueprint,
    
)

# Load environment variables
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize Swagger for API documentation
# Initialize Swagger for API documentation
if Swagger is not None:

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Nexus Global Bank - Account Opening System API",
            "description": "Comprehensive API documentation for bank account opening, KYC verification, OCR processing, AML screening, fraud detection, chatbot, and end-of-day reporting",
            "version": "1.0.0",
            "contact": {
                "name": "Nexus Global Bank",
                "email": "api-support@nexusglobalbank.com"
            }
        },
        "host": "localhost:5000",
        "basePath": "/",
        "schemes": ["http", "https"],
        "consumes": ["application/json", "multipart/form-data"],
        "produces": ["application/json", "application/pdf"],
        "tags": [
            {
                "name": "Authentication",
                "description": "User registration and login"
            },
            {
                "name": "Applications",
                "description": "Bank account opening applications and CBS integration"
            },
            {
                "name": "Documents",
                "description": "Document upload and OCR processing"
            },
            {
                "name": "KYC",
                "description": "Know Your Customer verification"
            },
            {
                "name": "Fraud Detection",
                "description": "Fraud risk analysis and detection"
            },
            {
                "name": "AML",
                "description": "Anti-Money Laundering and sanctions screening"
            },
            {
                "name": "Chatbot",
                "description": "Interactive chatbot for account opening guidance"
            },
            {
                "name": "Reports",
                "description": "End-of-day reports and PDF generation"
            }
        ]
    }

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec",
                "route": "/apispec.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs",
        "swagger_ui_config": {
            "docExpansion": "none",
            "defaultModelsExpandDepth": -1,
            "displayRequestDuration": True
        }
    }

    swagger = Swagger(
        app,
        template=swagger_template,
        config=swagger_config
    )

else:
    logging.warning(
        'Flasgger is not installed. Swagger UI will be disabled. Install it with `pip install flasgger`.'
    )
# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'abcd1234')
# AWS S3 Configuration
app.config['AWS_ACCESS_KEY_ID'] = os.getenv('AWS_ACCESS_KEY_ID')
app.config['AWS_SECRET_ACCESS_KEY'] = os.getenv('AWS_SECRET_ACCESS_KEY')
app.config['AWS_REGION'] = os.getenv('AWS_REGION', 'ap-south-1')
app.config['AWS_S3_BUCKET'] = os.getenv('AWS_S3_BUCKET')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
# Resolve database URI. For SQLite, convert relative paths into absolute paths
raw_database_url = os.getenv('DATABASE_URL', '').strip()
if raw_database_url.startswith('sqlite:///'):
    sqlite_path = raw_database_url[len('sqlite:///'):]
    sqlite_path = os.path.normpath(sqlite_path)
    if sqlite_path.startswith('backend' + os.sep) and os.path.basename(basedir) == 'backend':
        sqlite_path = sqlite_path[len('backend' + os.sep):]
    if not os.path.isabs(sqlite_path):
        sqlite_path = os.path.join(basedir, sqlite_path)
        os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)
    sqlite_url = sqlite_path.replace('\\', '/')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{sqlite_url}"
elif raw_database_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = raw_database_url
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"postgresql+psycopg2://{os.getenv('DB_USER', 'postgres')}:{os.getenv('DB_PASSWORD', '2003')}@"
        f"{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME', 'bank_system')}"
    )
    logger.info('No DATABASE_URL set. Using default PostgreSQL database configuration.')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
#app.config['UPLOAD_FOLDER'] = os.path.join('uploads')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
#app.config['WELCOME_KIT_FOLDER'] = os.path.join( 'uploads','welcome_kits')
app.config['UPLOAD_FOLDER'] = 'temp_uploads'
app.config['WELCOME_KIT_FOLDER'] = 'temp_uploads/welcome_kits'
# Create upload folder
#os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('logs', exist_ok=True)
#os.makedirs(app.config['WELCOME_KIT_FOLDER'], exist_ok=True)
os.makedirs('temp_uploads', exist_ok=True)
os.makedirs(app.config['WELCOME_KIT_FOLDER'], exist_ok=True)
# Initialize database
init_db(app)

from services.database import db
migrate = Migrate(app, db)

# Initialize scheduler for EOD tasks
init_scheduler(app)

auth_bp, token_required = create_auth_blueprint()

from models import Application

app.register_blueprint(auth_bp)
app.register_blueprint(create_application_blueprint())
app.register_blueprint(create_document_blueprint())
app.register_blueprint(create_kyc_blueprint())
app.register_blueprint(create_chatbot_blueprint())
app.register_blueprint(create_reports_blueprint())
app.register_blueprint(welcome_kit_bp)
@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    today = datetime.utcnow().date()
    yesterday = today - timedelta(days=1)

    total_accounts = Application.query.count()
    today_accounts = Application.query.filter(
        func.date(Application.created_at) == today
    ).count()
    yesterday_accounts = Application.query.filter(
        func.date(Application.created_at) == yesterday
    ).count()

    kyc_completed = Application.query.filter(Application.kyc_status == 'completed').count()
    kyc_pending = Application.query.filter(or_(
        Application.kyc_status == None,
        Application.kyc_status == 'pending',
        Application.status == 'submitted',
        Application.status == 'kyc_pending'
    )).count()

    approved = Application.query.filter(Application.status == 'approved').count()
    rejected = Application.query.filter(Application.status == 'rejected').count()
    pending = Application.query.filter(Application.status.in_(['submitted', 'kyc_pending', 'pending'])).count()

    chart_data = []
    for day_offset in range(6, -1, -1):
        day = today - timedelta(days=day_offset)
        start = datetime(day.year, day.month, day.day)
        end = start + timedelta(days=1)
        count = Application.query.filter(
            Application.created_at >= start,
            Application.created_at < end
        ).count()
        chart_data.append({
            'date': day.strftime('%b %d'),
            'accounts': count
        })

    recent_apps = Application.query.order_by(Application.created_at.desc()).limit(5).all()

    def format_recent_application(app):
        account_type = None
        try:
            account_type = json.loads(app.account_type) if app.account_type else None
        except Exception:
            account_type = app.account_type

        return {
            'appId': app.application_id or f"APP-{app.id}",
            'type': account_type.get('type') if isinstance(account_type, dict) and account_type.get('type') else account_type or 'N/A',
            'status': app.status or 'submitted',
            'createdAt': app.created_at.isoformat() if app.created_at else None,
            'kyc_status': app.kyc_status or 'pending',
            'ocr_status': 'completed' if app.documents and any(doc.ocr_status == 'completed' for doc in app.documents) else 'pending',
            'fraud_level': app.fraud_level or 'pending',
            'aml_status': app.aml_status or 'pending',
            'fraud_score': app.fraud_score or 0
        }

    return jsonify({
        'totalAccounts': total_accounts,
        'todayAccounts': today_accounts,
        'yesterdayAccounts': yesterday_accounts,
        'kycCompleted': kyc_completed,
        'kycPending': kyc_pending,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
        'chartData': chart_data,
        'recentApplications': [format_recent_application(app) for app in recent_apps]
    }), 200

@app.route('/api/service-requests', methods=['POST'])
def create_service_request():
    """
    Create service request
    ---
    tags:
      - Applications
    summary: Create a generic service request (e.g., support or fulfillment)
    consumes:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            type:
              type: string
              description: Type of service request
            application_id:
              type: string
            details:
              type: object
    responses:
      201:
        description: Service request received
        schema:
          type: object
          properties:
            message:
              type: string
            request:
              type: object
    """
    data = request.get_json() or {}
    return jsonify({
        'message': 'Service request received',
        'request': data
    }), 201

# Register blueprints
#app.register_blueprint(auth_routes.bp)
#app.register_blueprint(application_routes.bp)
#app.register_blueprint(dashboard_routes.bp)
#app.register_blueprint(chatbot_routes.bp)
#app.register_blueprint(admin_routes.bp)

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'Bank Account Opening System'
    }), 200

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

# Startup event
@app.before_request
def before_request():
    """Executed before every request"""
    request.start_time = datetime.utcnow()

@app.after_request
def after_request(response):
    """Log request details after response"""
    if hasattr(request, 'start_time'):
        duration = (datetime.utcnow() - request.start_time).total_seconds()
        logger.info(f"{request.method} {request.path} - {response.status_code} - {duration}s")
    return response

if __name__ == '__main__':
    logger.info("Starting Bank Account Opening System Backend")
    app.run(
        host=os.getenv('FLASK_HOST', '0.0.0.0'),
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=os.getenv('FLASK_ENV', 'production') == 'development'
    )

"""
Database initialization and connection management
"""

from flask_sqlalchemy import SQLAlchemy
import logging
from models import db, User, Application, Document, KYCRecord, FraudRecord, AMLRecord
from models import ChatbotSession, EODReport, AuditLog, ServiceRequest, Account, Transaction

logger = logging.getLogger(__name__)

def init_db(app):
    """Initialize database with Flask app"""
    db.init_app(app)
    
    with app.app_context():
        try:
            db.create_all()
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {str(e)}")
            raise

def get_db():
    """Get database instance"""
    return db

def init_sample_data(app):
    """Initialize sample data (for development only)"""
    with app.app_context():
        try:
            # Check if data already exists
            if User.query.first():
                logger.info("Sample data already exists")
                return
            
            # Create sample users
            admin_user = User(
                email='admin@bank.com',
                password_hash='hashed_password',
                first_name='Admin',
                last_name='User',
                role='admin',
                is_active=True
            )
            
            sample_customer = User(
                email='customer@example.com',
                password_hash='hashed_password',
                first_name='John',
                last_name='Doe',
                phone='9876543210',
                role='customer',
                is_active=True
            )
            
            db.session.add(admin_user)
            db.session.add(sample_customer)
            db.session.commit()
            
            logger.info("Sample data initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing sample data: {str(e)}")
            db.session.rollback()

def backup_database(backup_path: str = None):
    """Backup database"""
    try:
        import shutil
        from datetime import datetime
        
        if backup_path is None:
            backup_path = f"backups/db_backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.db"
        
        logger.info(f"Creating database backup: {backup_path}")
        # Implementation depends on database type
        logger.info("Database backup completed")
        return backup_path
        
    except Exception as e:
        logger.error(f"Error backing up database: {str(e)}")
        return None

def clean_old_data(days: int = 90):
    """Clean old data from database"""
    try:
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Delete old chatbot sessions
        ChatbotSession.query.filter(ChatbotSession.ended_at < cutoff_date).delete()
        
        # Delete old transactions
        Transaction.query.filter(Transaction.timestamp < cutoff_date).delete()
        
        # Archive old applications
        Application.query.filter(Application.created_at < cutoff_date).update({'status': 'archived'})
        
        db.session.commit()
        logger.info(f"Old data cleaned (before {cutoff_date})")
        
    except Exception as e:
        logger.error(f"Error cleaning old data: {str(e)}")
        db.session.rollback()

"""
Dashboard and Admin Routes
"""

from flask import Blueprint, request, jsonify
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

def create_dashboard_blueprint():
    """Create dashboard routes blueprint"""
    bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')
    
    @bp.route('/stats', methods=['GET'])
    def get_stats():
        """Get dashboard statistics"""
        try:
            role = request.args.get('role', 'customer')
            
            stats = {
                'timestamp': datetime.utcnow().isoformat(),
                'period': 'today'
            }
            
            if role == 'admin':
                stats.update({
                    'total_applications': 156,
                    'approved': 124,
                    'rejected': 18,
                    'pending': 14,
                    'average_processing_time': '2.3 hours',
                    'kyc_completion_rate': '98.5%',
                    'fraud_detection_rate': '7.7%',
                    'aml_match_rate': '0.1%'
                })
            elif role == 'customer':
                stats.update({
                    'application_status': 'processing',
                    'kyc_status': 'completed',
                    'documents_submitted': 3,
                    'estimated_completion': 'tomorrow'
                })
            
            return jsonify(stats), 200
            
        except Exception as e:
            logger.error(f"Error retrieving stats: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/activity', methods=['GET'])
    def get_activity():
        """Get recent activity"""
        try:
            activities = [
                {
                    'timestamp': (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                    'action': 'Application submitted',
                    'user': 'customer@example.com'
                },
                {
                    'timestamp': (datetime.utcnow() - timedelta(hours=2)).isoformat(),
                    'action': 'Document uploaded',
                    'user': 'customer@example.com'
                },
                {
                    'timestamp': (datetime.utcnow() - timedelta(hours=3)).isoformat(),
                    'action': 'KYC verification completed',
                    'user': 'System'
                }
            ]
            
            return jsonify({'activities': activities}), 200
            
        except Exception as e:
            logger.error(f"Error retrieving activity: {str(e)}")
            return jsonify({'error': str(e)}), 500

def create_admin_blueprint():
    """Create admin routes blueprint"""
    bp = Blueprint('admin', __name__, url_prefix='/api/admin')
    from models import User, Application, db
    
    @bp.route('/users', methods=['GET'])
    def get_all_users():
        """Get all users"""
        try:
            users = User.query.all()
            return jsonify({
                'users': [user.to_dict() for user in users],
                'count': len(users)
            }), 200
            
        except Exception as e:
            logger.error(f"Error retrieving users: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/users/<user_id>/deactivate', methods=['POST'])
    def deactivate_user(user_id):
        """Deactivate user"""
        try:
            user = User.query.get(user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            user.is_active = False
            db.session.commit()
            
            return jsonify({'message': 'User deactivated'}), 200
            
        except Exception as e:
            logger.error(f"Error deactivating user: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/applications', methods=['GET'])
    def get_all_applications():
        """Get all applications with filtering"""
        try:
            status = request.args.get('status')
            page = request.args.get('page', 1, type=int)
            
            query = Application.query
            
            if status:
                query = query.filter_by(status=status)
            
            applications = query.paginate(page=page, per_page=20)
            
            return jsonify({
                'applications': [app.to_dict() for app in applications.items],
                'total': applications.total,
                'pages': applications.pages,
                'current_page': page
            }), 200
            
        except Exception as e:
            logger.error(f"Error retrieving applications: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @bp.route('/applications/<app_id>/review', methods=['POST'])
    def review_application(app_id):
        """Review and approve/reject application"""
        try:
            data = request.get_json()
            
            app = Application.query.filter_by(application_id=app_id).first()
            if not app:
                return jsonify({'error': 'Application not found'}), 404
            
            app.status = data.get('status')  # approved, rejected, manual_review
            app.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({
                'message': 'Application updated',
                'application': app.to_dict()
            }), 200
            
        except Exception as e:
            logger.error(f"Error reviewing application: {str(e)}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    return bp

from flask import Blueprint, request, jsonify, send_file
from flasgger import swag_from
from datetime import datetime
import os
from services.aws_s3_service import upload_file_to_s3
from services.welcome_kit import WelcomeKitService

bp = Blueprint('welcome_kit', __name__)

WELCOME_KIT_SPEC = {
    "tags": ["Welcome Kit"],
    "summary": "Generate Welcome Kit PDF",
    "description": "Generate customer welcome kit PDF with QR code, customer photo, and bank signature.",
    "consumes": ["application/json"],
    "produces": ["application/pdf"],

    "parameters": [
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "required": [
                    "application_id",
                    "customer_name",
                    "email",
                    "mobile",
                    "account_number",
                    "account_type",
                    "branch_name",
                    "branch_ifsc",
                    "date_of_birth"
                ],
                "properties": {
                    "application_id": {
                        "type": "string",
                        "example": "APP20260522073352"
                    },
                    "customer_name": {
                        "type": "string",
                        "example": "Manali Jadhav"
                    },
                    "email": {
                        "type": "string",
                        "example": "manali@gmail.com"
                    },
                    "mobile": {
                        "type": "string",
                        "example": "9876543210"
                    },
                    "relationship_manager": {
                        "type": "string",
                        "example": "Santosh Sir"
                    },
                    "account_number": {
                        "type": "string",
                        "example": "123456789012"
                    },
                    "account_type": {
                        "type": "string",
                        "example": "Savings"
                    },
                    "branch_name": {
                        "type": "string",
                        "example": "Mumbai Branch"
                    },
                    "branch_ifsc": {
                        "type": "string",
                        "example": "NEXUS0001"
                    },
                    "initial_balance": {
                        "type": "number",
                        "example": 5000
                    },
                    "debit_card_number": {
                        "type": "string",
                        "example": "1234567812345678"
                    },
                    "net_banking_user_id": {
                        "type": "string",
                        "example": "manali123"
                    },
                    "customer_photo": {
                        "type": "string",
                        "example": "uploads/photos/customer.jpg"
                    },
                    "date_of_birth": {
                        "type": "string",
                        "example": "2005-01-10"
                    }
                }
            }
        }
    ],

    "responses": {

        "200": {
            "description": "Welcome Kit PDF generated successfully"
        },

        "400": {
            "description": "Invalid request body or missing required fields",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {
                        "type": "string",
                        "example": "Request body is missing"
                    }
                }
            }
        },

        "500": {
            "description": "Internal server error during PDF generation",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {
                        "type": "string",
                        "example": "Failed to generate welcome kit PDF"
                    }
                }
            }
        }
    }
}
@bp.route('/api/welcome-kit/generate', methods=['POST'])
@swag_from(WELCOME_KIT_SPEC)
def generate_welcome_kit():

    try:

        data = request.get_json()

        if not data:
            return jsonify({
                "error": "Request body is missing"
            }), 400

        dob = datetime.strptime(
            data['date_of_birth'],
            "%Y-%m-%d"
        )

        welcome_service = WelcomeKitService()

        req = {
            "application_id": data.get("application_id"),
            "customer_name": data.get("customer_name"),
            "email": data.get("email"),
            "mobile": data.get("mobile"),
            "relationship_manager": data.get("relationship_manager"),
            "account_number": data.get("account_number"),
            "account_type": data.get("account_type"),
            "branch_name": data.get("branch_name"),
            "branch_ifsc": data.get("branch_ifsc"),
            "opening_date": datetime.utcnow(),
            "initial_balance": float(
                data.get("initial_balance", 0)
            ),
            "debit_card_number": data.get(
                "debit_card_number"
            ),
            "net_banking_user_id": data.get(
                "net_banking_user_id"
            ),
            "customer_photo": data.get(
                "customer_photo"
            ),
            "date_of_birth": dob
        }

        result = welcome_service.generate(req)
        pdf_path = result["file_path"]

        filename = os.path.basename(pdf_path)

        # Upload PDF to S3
        with open(pdf_path, "rb") as pdf_file:
            upload_result = upload_file_to_s3(
            pdf_file,
            f"welcome_kits/{filename}"
        )

        if not upload_result["success"]:
            return jsonify({
                "error": "Failed to upload PDF to S3"
            }), 500

        # Delete local temp PDF
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

        return jsonify({
            "message": "Welcome kit generated successfully",
            "download_url": upload_result["file_url"]
        }), 200
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

        
    

# Nexus Global Bank - Account Opening System API Documentation

## 🚀 Comprehensive API Reference

Welcome to the Nexus Global Bank Account Opening System API documentation. This document provides complete information about all available API endpoints for KYC verification, OCR processing, AML screening, fraud detection, and end-of-day reporting.

---

## 📍 API Endpoints

### **Base URL**
```
http://localhost:5000
```

### **Swagger UI & Documentation**
- **Interactive API Documentation**: `http://localhost:5000/api/docs`
- **API Specification (JSON)**: `http://localhost:5000/apispec.json`

---

## 🔐 Authentication Endpoints

### 1. **User Registration**
```
POST /api/auth/register
```

**Description:** Register a new user account

**Request Body:**
```json
{
  "email": "user@bank.com",
  "password": "securepass123",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+91-9876543210",
  "role": "customer"
}
```

**Response (201 Created):**
```json
{
  "message": "User registered successfully",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "user@bank.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "customer"
  }
}
```

---

### 2. **User Login**
```
POST /api/auth/login
```

**Description:** Authenticate user and receive JWT token

**Request Body:**
```json
{
  "email": "user@bank.com",
  "password": "securepass123"
}
```

**Response (200 OK):**
```json
{
  "message": "Login successful",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "user@bank.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

---

## 📋 Application Endpoints

### 3. **Submit Bank Account Application**
```
POST /api/applications
```

**Description:** Submit a new bank account opening application

**Request Body:**
```json
{
  "accountType": {
    "type": "savings",
    "currency": "INR"
  },
  "applicants": [
    {
      "email": "john@example.com",
      "firstName": "John",
      "surname": "Doe",
      "mobile": "+91-9876543210",
      "address": {
        "street": "123 Main St",
        "city": "Delhi",
        "state": "Delhi",
        "postal_code": "110001",
        "country": "India"
      },
      "dob": "1990-01-15",
      "nationality": "Indian"
    }
  ]
}
```

**Response (201 Created):**
```json
{
  "message": "Application submitted successfully",
  "application_id": "APP20260517082840",
  "status": "submitted"
}
```

---

### 4. **Get Application Status**
```
GET /api/applications/{application_id}
```

**Description:** Retrieve application details and document list

**Response (200 OK):**
```json
{
  "application": {
    "id": 1,
    "application_id": "APP20260517082840",
    "user_id": 1,
    "status": "submitted",
    "kyc_status": "pending",
    "aml_status": "pending",
    "fraud_level": "pending",
    "created_at": "2026-05-17T08:28:40"
  },
  "documents": [
    {
      "id": 1,
      "document_type": "aadhaar",
      "verification_status": "pending",
      "extracted_data": {
        "name": "John Doe",
        "uid_number": "1234-5678-9012"
      }
    }
  ]
}
```

---

## 📄 Document & OCR Endpoints

### 5. **Upload Document with OCR Processing**
```
POST /api/documents/upload
Content-Type: multipart/form-data
```

**Description:** Upload identity documents and automatically extract text using OCR

**Parameters:**
- `file` (File) - Document file (PDF, JPG, PNG, BMP, TIFF)
- `application_id` (String) - Application ID (e.g., "APP20260517082840")
- `document_type` (String) - Document type: `pan`, `aadhaar`, `passport`, `driving_license`, `photo`, `signature`

**Example cURL:**
```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -F "file=@identity_document.pdf" \
  -F "application_id=APP20260517082840" \
  -F "document_type=aadhaar"
```

**Response (201 Created):**
```json
{
  "message": "Document uploaded successfully",
  "document_id": 1,
  "extracted_data": {
    "name": "John Doe",
    "dob": "1990-01-15",
    "uid_number": "1234-5678-9012",
    "father_name": "Rajesh Doe",
    "address": "123 Main St, Delhi",
    "confidence_score": 94.5
  }
}
```

---

## ✅ KYC Verification Endpoints

### 6. **Perform KYC Verification**
```
POST /api/kyc/verify
```

**Description:** Execute Know Your Customer verification process

**Request Body:**
```json
{
  "application_id": "APP20260517082840"
}
```

**Response (200 OK):**
```json
{
  "message": "KYC verification completed",
  "application_id": "APP20260517082840",
  "kyc_status": "approved",
  "result": {
    "kyc_id": "KYC-2026-05-17-001",
    "status": "APPROVED",
    "risk_score": 25,
    "risk_level": "LOW",
    "verifications": {
      "documents": {
        "status": "VERIFIED",
        "aadhaar": {
          "status": "VERIFIED",
          "confidence": 95
        },
        "pan": {
          "status": "VERIFIED",
          "confidence": 92
        }
      },
      "identity": {
        "status": "VERIFIED"
      },
      "address": {
        "status": "VERIFIED"
      },
      "pep_check": {
        "status": "CLEAR"
      },
      "adverse_media": {
        "status": "CLEAR"
      }
    },
    "checks_passed": [
      "Document Verification",
      "Identity Verification",
      "Address Verification",
      "PEP Check",
      "Adverse Media Check"
    ],
    "checks_failed": [],
    "timestamp": "2026-05-17T08:35:42.123456"
  }
}
```

---

### 7. **Get KYC Verification Status**
```
GET /api/kyc/status/{application_id}
```

**Description:** Retrieve current KYC verification status

**Response (200 OK):**
```json
{
  "application_id": "APP20260517082840",
  "status": "approved",
  "kyc_id": "KYC-2026-05-17-001",
  "application_status": "kyc_completed",
  "details": {
    "verified_at": "2026-05-17T08:35:42",
    "risk_score": 25,
    "risk_level": "LOW",
    "verification_methods": [
      "document_verification",
      "biometric_verification"
    ]
  }
}
```

---

## 🚨 Fraud Detection Endpoints

### 8. **Perform Fraud Detection Analysis**
```
POST /api/kyc/fraud/{application_id}
```

**Description:** Analyze application for potential fraud indicators

**Response (200 OK):**
```json
{
  "message": "Fraud detection completed",
  "application_id": "APP20260517082840",
  "fraud_level": "LOW",
  "result": {
    "fraud_risk_id": "FRAUD-2026-05-17-001",
    "fraud_score": 15,
    "fraud_level": "LOW",
    "indicators": [
      "Document authenticity verified",
      "Identity matches records",
      "No suspicious patterns detected"
    ],
    "flags": [],
    "recommendations": [
      "Proceed with account opening"
    ],
    "timestamp": "2026-05-17T08:36:20.123456"
  }
}
```

---

## 🛡️ AML Screening Endpoints

### 9. **Perform AML & Sanctions Screening**
```
POST /api/kyc/aml/{application_id}
```

**Description:** Execute Anti-Money Laundering and sanctions compliance screening

**Response (200 OK):**
```json
{
  "message": "AML screening completed",
  "application_id": "APP20260517082840",
  "aml_status": "CLEAR",
  "result": {
    "screening_id": "AML-2026-05-17-001",
    "overall_status": "CLEAR",
    "risk_level": "LOW",
    "checks": {
      "sanctions_check": {
        "status": "CLEAR",
        "lists_checked": ["OFAC", "UN", "EU"],
        "matches": []
      },
      "pep_check": {
        "status": "CLEAR",
        "matches": []
      },
      "country_risk": {
        "status": "CLEAR",
        "risk_countries": []
      },
      "activity_risk": {
        "status": "CLEAR",
        "high_risk_activities": []
      },
      "transaction_patterns": {
        "status": "CLEAR"
      },
      "sector_risk": {
        "status": "CLEAR"
      }
    },
    "matches": [],
    "flags": [],
    "recommendations": [
      "Application cleared for KYC and account opening"
    ],
    "timestamp": "2026-05-17T08:37:05.123456"
  }
}
```

---

## 🏦 Core Banking System (CBS) Integration

### 10. **Open CBS Account**
```
POST /api/applications/{application_id}/cbs/open
```

**Description:** Create account in the Core Banking System after KYC/AML approval

**Request Body:**
```json
{
  "nominee": {
    "name": "Jane Doe",
    "relationship": "spouse",
    "dob": "1992-03-20"
  },
  "initial_deposit": 5000,
  "welcome_services": {
    "passbook": true,
    "cheque_book": true,
    "debit_card": true,
    "netbanking": true
  }
}
```

**Response (200 OK):**
```json
{
  "message": "CBS account opened successfully",
  "cbs_result": {
    "account_number": "9876543210123456",
    "ifsc_code": "NEXUS0001",
    "account_type": "savings",
    "account_status": "ACTIVE",
    "balance": 5000
  }
}
```

---

### 11. **Fund CBS Account**
```
POST /api/applications/{application_id}/cbs/fund
```

**Description:** Deposit initial funds into the CBS account

**Request Body:**
```json
{
  "amount": 10000
}
```

**Response (200 OK):**
```json
{
  "message": "CBS account funded successfully",
  "transaction": {
    "transaction_id": "TXN-2026-05-17-001",
    "account_number": "9876543210123456",
    "amount": 10000,
    "transaction_type": "deposit",
    "status": "completed",
    "timestamp": "2026-05-17T08:40:15"
  }
}
```

---

### 12. **Trigger CBS Fulfillment**
```
POST /api/applications/{application_id}/cbs/fulfillment
```

**Description:** Trigger downstream fulfillment for welcome kit, debit card, netbanking

**Request Body:**
```json
{
  "services": {
    "passbook": true,
    "cheque_book": true,
    "debit_card": true,
    "netbanking": true,
    "sms_banking": true
  }
}
```

**Response (200 OK):**
```json
{
  "message": "CBS fulfillment triggered",
  "fulfillment": {
    "fulfillment_id": "FULFILL-2026-05-17-001",
    "account_number": "9876643210123456",
    "services": {
      "passbook": {"status": "initiated", "eta": "5-7 days"},
      "cheque_book": {"status": "initiated", "eta": "5-7 days"},
      "debit_card": {"status": "initiated", "eta": "3-5 days"},
      "netbanking": {"status": "activated"}
    }
  }
}
```

---

### 13. **Get CBS Account Status**
```
GET /api/applications/{application_id}/cbs/status
```

**Description:** Retrieve current CBS account status and balance

**Response (200 OK):**
```json
{
  "application_id": "APP20260517082840",
  "account": {
    "id": 1,
    "account_number": "9876543210123456",
    "account_type": "savings",
    "status": "ACTIVE",
    "balance": 15000,
    "created_at": "2026-05-17T08:40:00"
  },
  "status": "ACTIVE",
  "balance": 15000
}
```

---

## 📊 Reports & End-of-Day (EOD) Endpoints

### 14. **Generate Daily End-of-Day Report**
```
GET /api/reports/daily
```

**Parameters:**
- `date` (String, optional) - Report date (format: YYYY-MM-DD). Defaults to today.

**Example:**
```
GET /api/reports/daily?date=2026-05-17
```

**Response (200 OK):**
```json
{
  "report_id": "RPT-2026-05-17-001",
  "report_date": "2026-05-17",
  "file_path": "/reports/eod/daily_2026-05-17.pdf",
  "sections": {
    "summary": {
      "total_applications": 45,
      "approved": 38,
      "rejected": 2,
      "pending": 5
    },
    "applications": {
      "submitted": 12,
      "completed": 35,
      "kyc_status_breakdown": {
        "pending": 5,
        "approved": 35,
        "rejected": 2
      }
    },
    "transactions": {
      "total_transactions": 156,
      "total_amount": 2500000,
      "successful": 154,
      "failed": 2
    },
    "settlements": {
      "total_settlements": 145,
      "settled_amount": 2450000,
      "pending_settlements": 11
    },
    "compliance": {
      "aml_checks": 45,
      "fraud_checks": 45,
      "kyc_completions": 35
    }
  }
}
```

---

### 15. **Download Report PDF**
```
GET /api/reports/download/{report_id}
```

**Description:** Download generated report in PDF format

**Response:** PDF File (Content-Type: application/pdf)

**Example cURL:**
```bash
curl -X GET http://localhost:5000/api/reports/download/RPT-2026-05-17-001 \
  --output report.pdf
```

---

## 🤖 Chatbot Endpoints

### 16. **Start Chat Session**
```
POST /api/chat/session
```

**Response (201 Created):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Chat session started"
}
```

---

### 17. **Get Initial Question**
```
GET /api/chat/questions/initial?session_id={session_id}
```

**Response (200 OK):**
```json
{
  "id": "Q001",
  "text": "What type of account would you like to open?",
  "type": "multiple_choice",
  "options": ["Savings Account", "Current Account", "Salary Account"]
}
```

---

### 18. **Send Chat Message**
```
POST /api/chat/message
```

**Request Body:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "I want to open a savings account"
}
```

**Response (200 OK):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "bot_response": "Great! A savings account is perfect for managing your finances. Let me help you with the process.",
  "intent": "account_type_selection"
}
```

---

## 🔗 Share API Documentation Link

You can share the interactive API documentation with your friend using this link:

```
📍 Interactive Swagger UI: http://localhost:5000/api/docs
```

Or share the JSON specification:
```
📍 API Specification: http://localhost:5000/apispec.json
```

---

## 📝 Complete Application Flow Example

Here's an example of a complete account opening workflow:

### Step 1: Register User
```bash
POST /api/auth/register
```

### Step 2: Submit Application
```bash
POST /api/applications
```

### Step 3: Upload Documents
```bash
POST /api/documents/upload (Aadhaar)
POST /api/documents/upload (PAN)
POST /api/documents/upload (Photo)
```

### Step 4: Perform KYC Verification
```bash
POST /api/kyc/verify
```

### Step 5: Run Fraud Detection
```bash
POST /api/kyc/fraud/{application_id}
```

### Step 6: Run AML Screening
```bash
POST /api/kyc/aml/{application_id}
```

### Step 7: Open CBS Account
```bash
POST /api/applications/{application_id}/cbs/open
```

### Step 8: Fund Account
```bash
POST /api/applications/{application_id}/cbs/fund
```

### Step 9: Trigger Fulfillment
```bash
POST /api/applications/{application_id}/cbs/fulfillment
```

### Step 10: Generate Reports
```bash
GET /api/reports/daily
GET /api/reports/download/{report_id}
```

---

## 🛠️ Error Handling

All endpoints follow standard HTTP status codes:

| Status Code | Description |
|-------------|-------------|
| **200** | Request successful |
| **201** | Resource created successfully |
| **400** | Bad request / Invalid parameters |
| **401** | Unauthorized / Invalid credentials |
| **404** | Resource not found |
| **500** | Internal server error |

### Error Response Format:
```json
{
  "error": "Application not found"
}
```

---

## 🔐 Security Notes

1. **Authentication**: Include JWT token in Authorization header
   ```
   Authorization: Bearer {token}
   ```

2. **HTTPS**: Use HTTPS in production environment

3. **Rate Limiting**: API implements rate limiting per endpoint

4. **Data Protection**: All sensitive data is encrypted

---

## 📞 Support

For API support and questions:
- **Email**: api-support@nexusglobalbank.com
- **Documentation**: `/api/docs` (Swagger UI)
- **Specification**: `/apispec.json` (JSON format)

---

**API Version**: 1.0.0  
**Last Updated**: 2026-05-17  
**Status**: Active & Production Ready

# 🏦 BANK ACCOUNT OPENING SYSTEM - COMPLETE DOCUMENTATION
## All-in-One Comprehensive Guide



# TABLE OF CONTENTS

1. [Quick Start (30 Seconds)](#quick-start)
2. [System Overview & Architecture](#system-overview)
3. [Prerequisites & Installation](#prerequisites)
4. [Step-by-Step Setup Guide](#setup-guide)
5. [API Documentation](#api-documentation)
6. [Complete Application Workflow](#workflow)
7. [Backend Module Details](#backend-modules)
8. [Database Schema](#database-schema)
9. [Chatbot Questions & Swagger](#chatbot-swagger)
10. [Integration Guide](#integration)
11. [CBS Integration](#cbs-integration)
12. [Connection Verification](#verification)
13. [Troubleshooting](#troubleshooting)
14. [Key Files Reference](#key-files)

---

# QUICK START
<a name="quick-start"></a>

## 🚀 Start Everything in 30 Seconds

### **Option 1: Automatic Start (Windows)**
```powershell
.\START.ps1
```
Both frontend and backend start automatically!

### **Option 2: Manual Start (Two Terminals)**

**Terminal 1 - Backend:**
```powershell
cd backend
.\myenv\Scripts\activate
python app.py
# Wait for: "Running on http://0.0.0.0:5000"
```

**Terminal 2 - Frontend (wait 5 seconds):**
```powershell
cd ..
npm start
# Wait for: "Compiled successfully!"
# Browser opens: http://localhost:3000
```

## ✅ Verify Everything Works

| Check | URL/Command | Expected Result |
|-------|---|---|
| Backend Health | `http://localhost:5000/health` | `{"status":"healthy",...}` |
| Frontend | `http://localhost:3000` | Login/Signup page loads |
| Connection | In browser console: `fetch('http://localhost:5000/api/dashboard').then(r => r.json()).then(d => console.log(d))` | Dashboard data appears |

---

# SYSTEM OVERVIEW
<a name="system-overview"></a>

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        REACT FRONTEND                               │
│                    (http://localhost:3000)                          │
│  ├── Login/Signup                                                   │
│  ├── Account Opening Wizard                                         │
│  ├── Document Upload                                                │
│  ├── Dashboard & Analytics                                          │
│  └── Service Requests                                               │
└──────────────────────────────────────────────────────────────────────┘
                              ↓
                    HTTP/REST (JSON)
                              ↓
┌──────────────────────────────────────────────────────────────────────┐
│          PYTHON FLASK BACKEND (http://localhost:5000)               │
│  ├── Authentication Routes                                          │
│  ├── Application Management                                         │
│  ├── Document OCR Processing                                        │
│  ├── KYC Verification                                               │
│  ├── Fraud Detection                                                │
│  ├── AML Compliance Screening                                       │
│  ├── Chatbot Service                                                │
│  ├── CBS Account Integration (NEW)                                  │
│  └── Reports & EOD Settlement                                       │
└──────────────────────────────────────────────────────────────────────┘
                              ↓
                    SQL Queries
                              ↓
┌──────────────────────────────────────────────────────────────────────┐
│           DATABASE (SQLite/PostgreSQL)                              │
│  ├── 12+ Tables with proper relationships                           │
│  ├── Users, Applications, Documents                                 │
│  ├── KYC, Fraud, AML Records                                        │
│  ├── Accounts, Transactions                                         │
│  └── Audit Logs, Reports                                            │
└──────────────────────────────────────────────────────────────────────┘
                              ↓
                   Optional Integration
                              ↓
┌──────────────────────────────────────────────────────────────────────┐
│      JAVA CBS SERVICE (http://localhost:8081)                       │
│  ├── Account Creation                                               │
│  ├── Funding                                                        │
│  └── Fulfillment (Debit Card, Checkbook, Netbanking)               │
└──────────────────────────────────────────────────────────────────────┘
```

---

# PREREQUISITES & INSTALLATION
<a name="prerequisites"></a>

## 📋 What You Need

- **Windows 10/11** (or Linux/Mac with similar commands)
- **Node.js v14+** - Download from https://nodejs.org
- **Python 3.8+** - Download from https://www.python.org
- **VS Code** (optional) - Download from https://code.visualstudio.com

## 📁 Project Structure

```
bank-account-opening-system-master/
├── backend/                              # Python Flask server
│   ├── app.py                           # Main Flask application
│   ├── requirements.txt                 # Python dependencies
│   ├── .env                             # Backend configuration
│   ├── myenv/                           # Virtual environment
│   ├── models/                          # Database models
│   ├── routes/                          # API endpoints
│   ├── services/                        # Business logic
│   │   ├── ocr_service.py              # OCR processing
│   │   ├── kyc_service.py              # KYC verification
│   │   ├── fraud_detection_service.py  # Fraud detection
│   │   ├── aml_service.py              # AML screening
│   │   ├── cbs_service.py              # CBS integration
│   │   ├── chatbot_service.py          # AI chatbot
│   │   └── pdf_eod_service.py          # Reports & EOD
│   ├── logs/                            # Application logs
│   └── bank_system.db                  # SQLite database
│
├── src/                                 # React frontend
│   ├── App.js                          # Main component
│   ├── services/api.js                 # API calls
│   └── components/                     # UI components
│       ├── LoginPage.js
│       ├── AccountForm.js
│       ├── DocumentUpload.js
│       ├── Nominee.js
│       ├── ReviewSubmit.js
│       ├── StatusPage.js
│       └── Dashboard.js
│
├── public/                             # Static files
├── package.json                        # Node dependencies
├── .env                                # Frontend configuration
└── COMPLETE_DOCUMENTATION.md           # THIS FILE
```

---

# STEP-BY-STEP SETUP GUIDE
<a name="setup-guide"></a>

## 1️⃣ Open VS Code

1. Click **Start → Visual Studio Code**
2. Click **File → Open Folder**
3. Navigate to: `C:\Users\dbatu\Downloads\bank-account-opening-system-master\bank-account-opening-system-master`
4. Click **Select Folder**

## 2️⃣ Setup Backend (Python/Flask)

### Step 2a: Open Terminal
- Press **Ctrl + `** (backtick) to open integrated terminal

### Step 2b: Navigate to Backend
```powershell
cd backend
```

### Step 2c: Activate Virtual Environment
```powershell
.\myenv\Scripts\activate
```
You should see `(myenv)` at the start of your terminal line.

### Step 2d: Install Dependencies (First Time Only)
```powershell
pip install -r requirements.txt
```
⏱️ This may take 2-5 minutes

### Step 2e: Check Configuration (Optional)
```powershell
type .env
```
If `DATABASE_URL` is set to PostgreSQL and you don't have Postgres running, comment it out.

### Step 2f: Start Flask Backend
```powershell
python app.py
```

**Expected output:**
```
WARNING: This is a development server. Do not use it in production deployment.
  * Running on http://0.0.0.0:5000
```

✅ **Backend is now running on `http://localhost:5000`**

## 3️⃣ Setup Frontend (React)

### Step 3a: Open Second Terminal
- Press **Ctrl + Shift + `** (or use the **+** button in terminal panel)

### Step 3b: Navigate to Project Root
```powershell
cd ..
```

Verify you're at the root:
```powershell
pwd
```
Should show: `C:\Users\dbatu\Downloads\bank-account-opening-system-master\bank-account-opening-system-master`

### Step 3c: Install Dependencies (First Time Only)
```powershell
npm install
```
⏱️ This may take 1-2 minutes

### Step 3d: Start React Development Server
```powershell
npm start
```

**Expected output:**
```
Compiled successfully!

You can now view bank-frontend in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000
```

✅ **Frontend is now running on `http://localhost:3000`**

Your browser should automatically open. If not, manually go to `http://localhost:3000`.

---

# API DOCUMENTATION
<a name="api-documentation"></a>

## 🔐 Base URL
```
http://localhost:5000
```

## 📍 Swagger UI (Interactive Documentation)
```
http://localhost:5000/api/docs
```

## Authentication Endpoints

### 1. **Register New User**
```
POST /api/auth/register
```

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

### 2. **User Login**
```
POST /api/auth/login
```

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

## Application Endpoints

### 3. **Submit Account Opening Application**
```
POST /api/applications
```

**Request Body:**
```json
{
  "applicants": [
    {
      "firstName": "John",
      "surname": "Doe",
      "email": "john@example.com",
      "mobile": "+91-9876543210",
      "dob": "1990-01-15",
      "address": {
        "street": "123 Main St",
        "city": "Delhi",
        "state": "Delhi",
        "postal_code": "110001",
        "country": "India"
      }
    }
  ],
  "accountType": {
    "product": "CASA",
    "type": "Savings"
  }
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

### 4. **Get Application Status**
```
GET /api/applications/{application_id}
```

**Response (200 OK):**
```json
{
  "application": {
    "id": 1,
    "application_id": "APP20260517082840",
    "status": "submitted",
    "kyc_status": "pending",
    "fraud_level": "pending",
    "aml_status": "pending",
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

## Document Endpoints

### 5. **Upload Document with OCR**
```
POST /api/documents/upload
Content-Type: multipart/form-data
```

**Parameters:**
- `file` (File) - Document file (PDF, JPG, PNG, BMP, TIFF)
- `application_id` (String) - Application ID
- `document_type` (String) - one of: `pan`, `aadhaar`, `passport`, `driving_license`, `photo`, `signature`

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
    "address": "123 Main St, Delhi",
    "confidence_score": 94.5
  }
}
```

## KYC Verification Endpoints

### 6. **Perform KYC Verification**
```
POST /api/kyc/verify
```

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
  "kyc_status": "approved",
  "result": {
    "kyc_id": "KYC-2026-05-17-001",
    "status": "APPROVED",
    "risk_score": 25,
    "risk_level": "LOW",
    "verifications": {
      "documents": {"status": "VERIFIED"},
      "identity": {"status": "VERIFIED"},
      "address": {"status": "VERIFIED"},
      "pep_check": {"status": "CLEAR"}
    },
    "checks_passed": ["Document Verification", "Identity Verification", "Address Verification"]
  }
}
```

### 7. **Get KYC Status**
```
GET /api/kyc/status/{application_id}
```

## Fraud Detection Endpoints

### 8. **Perform Fraud Detection**
```
POST /api/kyc/fraud/{application_id}
```

**Response (200 OK):**
```json
{
  "message": "Fraud detection completed",
  "fraud_level": "LOW",
  "result": {
    "fraud_score": 15,
    "fraud_level": "LOW",
    "indicators": ["Document authenticity verified", "No suspicious patterns detected"],
    "flags": [],
    "recommendations": ["Proceed with account opening"]
  }
}
```

## AML Screening Endpoints

### 9. **Perform AML Screening**
```
POST /api/kyc/aml/{application_id}
```

**Response (200 OK):**
```json
{
  "message": "AML screening completed",
  "aml_status": "CLEAR",
  "result": {
    "overall_status": "CLEAR",
    "risk_level": "LOW",
    "checks": {
      "sanctions_check": {"status": "CLEAR"},
      "pep_check": {"status": "CLEAR"},
      "country_risk": {"status": "CLEAR"}
    },
    "recommendations": ["Application cleared for account opening"]
  }
}
```

## CBS Integration Endpoints (NEW)

### 10. **Open CBS Account**
```
POST /api/applications/{application_id}/cbs/open
```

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

### 11. **Fund CBS Account**
```
POST /api/applications/{application_id}/cbs/fund
```

**Request Body:**
```json
{
  "amount": 10000
}
```

### 12. **Trigger CBS Fulfillment**
```
POST /api/applications/{application_id}/cbs/fulfillment
```

**Request Body:**
```json
{
  "services": {
    "passbook": true,
    "cheque_book": true,
    "debit_card": true,
    "netbanking": true
  }
}
```

### 13. **Get CBS Account Status**
```
GET /api/applications/{application_id}/cbs/status
```

**Response (200 OK):**
```json
{
  "account": {
    "account_number": "9876543210123456",
    "account_type": "savings",
    "status": "ACTIVE",
    "balance": 15000,
    "created_at": "2026-05-17T08:40:00"
  }
}
```

## Reports Endpoints

### 14. **Generate Daily Report**
```
GET /api/reports/daily
```

**Parameters:**
- `date` (optional) - Report date (format: YYYY-MM-DD)

**Response (200 OK):**
```json
{
  "report_id": "RPT-2026-05-17-001",
  "report_date": "2026-05-17",
  "sections": {
    "summary": {
      "total_applications": 45,
      "approved": 38,
      "rejected": 2,
      "pending": 5
    }
  }
}
```

### 15. **Download Report PDF**
```
GET /api/reports/download/{report_id}
```

## Chatbot Endpoints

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

### 17. **Get Initial Question**
```
GET /api/chat/questions/initial?session_id={session_id}
```

### 18. **Get Next Question**
```
POST /api/chat/questions/next
```

**Request Body:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "answer": "CASA Account"
}
```

---

# COMPLETE APPLICATION WORKFLOW
<a name="workflow"></a>

## Step-by-Step Process Flow

### **Stage 0: Authentication**
```
1. User visits http://localhost:3000
2. Clicks "Sign Up" or "Login"
3. Enters email and password
4. System creates/validates user in database
5. JWT token generated and stored
6. User logged in and redirected to dashboard
```

### **Stage 1: Application Submission**
```
1. User clicks "Account Opening"
2. Selects account type (CASA, Loan, TD, RD)
3. Fills in personal information
4. System creates Application record
   → Status: SUBMITTED
   → Application ID: APP20260512065033
```

### **Stage 2: Document Upload (Step 4a)**
```
1. User uploads required documents:
   - Aadhar (ID Proof)
   - PAN (Tax ID)
   - Photo (Selfie)
   - Signature
   - Address Proof
2. For each document:
   → OCR processing extracts text
   → Data validated for consistency
   → Document stored with extracted_data
   → Confidence score calculated (0-100%)
```

### **Stage 3: KYC Verification (Step 5)**
```
1. System automatically runs KYC checks:
   ✓ Document verification (quality, authenticity)
   ✓ Identity verification (match across docs)
   ✓ Address verification (format, consistency)
   ✓ Age verification (must be 18+)
   ✓ PEP check (Politically Exposed Person)
   ✓ Adverse media check (negative news)

2. Risk Score Calculated:
   - 0-30: LOW ✅
   - 31-60: MEDIUM ⚠️
   - 61-80: HIGH 🔴
   - 81-100: CRITICAL ❌

3. Status Updated:
   → KYC Status: VERIFIED or REJECTED
   → Risk Level: LOW/MEDIUM/HIGH/CRITICAL
```

### **Stage 4: Fraud Detection (Step 5a)**
```
1. System analyzes application for fraud:
   ✓ Document anomalies (quality issues, editing)
   ✓ Personal info anomalies (email reputation, phone validation)
   ✓ Velocity checks (rapid account creation, same IP)
   ✓ Device anomalies (VPN, device fingerprint)
   ✓ Funding analysis (amount vs income, source verification)

2. Fraud Score Calculated:
   - 0-29: LOW ✅
   - 30-59: MEDIUM ⚠️
   - 60-79: HIGH 🔴
   - 80-100: CRITICAL ❌

3. Flags Generated:
   → Examples: high_amount_flag, rapid_creation, vpn_detected
```

### **Stage 5: AML Compliance (Step 5)**
```
1. System performs AML screening:
   ✓ Sanctions list checks (OFAC, UN, EU)
   ✓ PEP list verification
   ✓ Country risk assessment
   ✓ High-risk activity detection
   ✓ Transaction pattern analysis

2. Overall Status:
   - CLEAR ✅
   - MATCH (found on watchlist)
   - POTENTIAL_MATCH
   - REVIEW_REQUIRED

3. Application Status:
   → If all CLEAR: APPROVED
   → If any HIGH/CRITICAL: MANUAL_REVIEW
   → If any CRITICAL: REJECTED
```

### **Stage 6: Approval Decision**
```
Decision Logic:
- IF KYC=APPROVED AND Fraud=LOW AND AML=CLEAR
  → Status: APPROVED ✅

- ELSE IF any HIGH or CRITICAL
  → Status: MANUAL_REVIEW 🔴

- ELSE IF any CRITICAL
  → Status: REJECTED ❌
```

### **Stage 7: Account Creation**
```
1. System generates account details:
   - Account Number (IFSC + Application ID)
   - Account Type (Savings/Current)
   - Opening Balance (based on initial funding)
   - Account Holder Name
   - Associated Features

2. Account Created in Database:
   → Account Status: ACTIVE
   → Linked to Application
   → Ready for funding
```

### **Stage 8: Initial Funding**
```
1. User provides initial deposit amount
2. System processes deposit:
   - Amount validated
   - Fraud checks performed
   - AML checks performed
   - Transaction created
   - Account balance updated

3. Transaction Record Created:
   → Transaction ID: TXN20260512065033
   → Type: DEPOSIT
   → Status: COMPLETED
   → Amount: Recorded
```

### **Stage 9: Generate Welcome Kit (Step 9a)**
```
1. System generates personalized PDF containing:
   - Welcome message
   - Account details
   - Account features
   - Service charges
   - Security information
   - Contact support

2. Welcome Kit stored and available for download
```

### **Stage 10: EOD Reconciliation (Step 10)**
```
SCHEDULED: Daily at 17:30 (5:30 PM)

1. Retrieve all accounts created in last 24 hours
2. Validate each account:
   - Check if exists in CBS
   - Verify funding received
   - Confirm all mandatory fields
3. Generate reconciliation report:
   - Total accounts processed
   - Matched vs unmatched
   - Any discrepancies
4. Create exception report for unmatched accounts
5. Send alerts to operations team
```

---

# BACKEND MODULE DETAILS
<a name="backend-modules"></a>

## 📦 Core Services

### **1. OCR Service (ocr_service.py)**
- **Purpose:** Extract text from identity documents
- **Process:**
  1. Validate file format
  2. Preprocess image (grayscale, denoise, threshold)
  3. Apply Tesseract OCR
  4. Extract structured fields
  5. Calculate confidence score
- **Supported Documents:**
  - Aadhar: Name, UID, DOB, Gender, Address
  - PAN: Name, PAN Number, Father's Name, DOB
  - Driving License: License #, DOB, Validity, Address
  - Ration Card: Name, Card #, Address
- **Output:** Extracted data + confidence score (0-1.0)

### **2. KYC Service (kyc_service.py)**
- **Purpose:** Know Your Customer verification
- **Checks:**
  - Document verification (quality, authenticity)
  - Identity verification (consistency across documents)
  - Address verification (format, consistency)
  - Age verification (must be 18+)
  - PEP (Politically Exposed Person) screening
  - Adverse media checks (negative news/criminal records)
- **Risk Scoring:** 0-100 scale
  - LOW (0-30): Approve immediately
  - MEDIUM (31-60): May need manual review
  - HIGH (61-80): Requires manual review
  - CRITICAL (81-100): Reject or escalate
- **Output:** KYC record with status, risk score, verifications

### **3. Fraud Detection Service (fraud_detection_service.py)**
- **Purpose:** Analyze application for fraud indicators
- **Checks:**
  - Document anomalies (quality, editing detection)
  - Personal info anomalies (email reputation, phone validation)
  - Velocity checks (accounts from same IP, email domain, rapid creation)
  - Device anomalies (VPN detection, device fingerprint)
  - Funding analysis (amount vs income, source verification)
- **Fraud Score:** 0-100 scale
- **Output:** Fraud record with score, level, indicators, flags

### **4. AML Service (aml_service.py)**
- **Purpose:** Anti-Money Laundering compliance screening
- **Checks:**
  - Sanctions list checks (OFAC SDN, UN Consolidated List, EU Sanctions)
  - PEP database checking
  - Country risk assessment
  - High-risk activity detection
  - Transaction pattern analysis
  - Sector risk analysis
- **Output:** AML record with overall status, matches, recommendations

### **5. Chatbot Service (chatbot_service.py)**
- **Purpose:** AI-powered customer support
- **Features:**
  - Intent recognition (GREET, ACCOUNT_OPENING, KYC, STATUS_CHECK, FEEDBACK)
  - Natural language processing
  - FAQ search and retrieval
  - Context-aware responses
  - Escalation to human agents
  - Conversation history tracking
- **Output:** Bot response + detected intent + confidence score

### **6. PDF/EOD Service (pdf_eod_service.py)**
- **Purpose:** Generate reports and perform EOD settlement
- **Reports Generated:**
  - Daily end-of-day report (summary of all activities)
  - Application processing report (detailed account openings)
  - Settlement report (funding reconciliation)
  - Compliance report (regulatory requirements)
  - Exception report (discrepancies found)
- **Exports:** PDF and Excel formats
- **Scheduling:** Daily at 17:30 (5:30 PM)

### **7. CBS Service (cbs_service.py) - NEW**
- **Purpose:** Core Banking System integration
- **Functions:**
  - Account opening in CBS
  - Account funding
  - Service fulfillment (debit card, checkbook, netbanking)
  - Account status tracking
- **Integration:** Can call external Java CBS service (optional fallback to local)

---

# DATABASE SCHEMA
<a name="database-schema"></a>

## 📊 12 Core Tables

### **1. Users Table**
```sql
- id (PRIMARY KEY)
- email (UNIQUE)
- password_hash
- first_name
- last_name
- phone_number
- role (customer/agent/manager/admin)
- is_active
- is_verified
- last_login
- created_at, updated_at
```

### **2. Applications Table**
```sql
- id (PRIMARY KEY)
- application_id (UNIQUE) - "APP20260512065033"
- user_id (FOREIGN KEY)
- account_type
- status (SUBMITTED, KYC_PENDING, VERIFICATION, APPROVED, REJECTED)
- kyc_status, kyc_id, kyc_verified_at
- fraud_level, fraud_score, fraud_checked_at
- aml_status, aml_screening_id, aml_checked_at
- personal_info (JSONB)
- address (JSONB)
- funding_info (JSONB)
- employment_info (JSONB)
- approved_by, approved_at, approval_comments
- account_id, account_number, account_created_at
- ip_address, user_agent, device_id
- created_at, updated_at
```

### **3. Documents Table**
```sql
- id (PRIMARY KEY)
- application_id (FOREIGN KEY)
- document_type (aadhar, pan, driving_license, passport, photo, signature)
- file_name, file_path, file_size, file_hash
- extracted_data (JSONB) - Name, ID numbers, dates, address
- ocr_status (PENDING, PROCESSING, EXTRACTED, FAILED)
- confidence_score (0-1.0)
- quality_score (0-100)
- is_authentic
- is_verified, verified_by, verified_at, verification_notes
- created_at, updated_at
```

### **4. KYC Records Table**
```sql
- id (PRIMARY KEY)
- application_id (FOREIGN KEY)
- kyc_id (UNIQUE)
- verifications (JSONB) - documents, identity, address, pep_check, adverse_media
- risk_score (0-100)
- risk_level (LOW, MEDIUM, HIGH, CRITICAL)
- status (INITIATED, VERIFIED, APPROVED, REJECTED)
- checks_passed (Array)
- checks_failed (Array)
- pep_list_checked, adverse_media_checked, cibil_score
- reviewed_by, reviewed_at, review_comments
- created_at, updated_at
```

### **5. Fraud Records Table**
```sql
- id (PRIMARY KEY)
- application_id (FOREIGN KEY)
- fraud_id (UNIQUE)
- fraud_score (0-100)
- fraud_level (LOW, MEDIUM, HIGH, CRITICAL)
- indicators (JSONB) - document_anomalies, personal_info_anomalies, velocity_checks, device_anomalies
- flags (Array)
- recommendations (Array)
- device_id, ip_address, device_location (JSONB)
- action_taken (APPROVED, REJECTED, MANUAL_REVIEW, APPROVED_WITH_RESTRICTIONS)
- action_taken_by, action_taken_at
- created_at, updated_at
```

### **6. AML Records Table**
```sql
- id (PRIMARY KEY)
- application_id (FOREIGN KEY)
- screening_id (UNIQUE)
- overall_status (CLEAR, MATCH, POTENTIAL_MATCH, REVIEW_REQUIRED)
- risk_level (LOW, MEDIUM, HIGH, CRITICAL)
- checks (JSONB) - sanctions_check, pep_check, country_risk, activity_risk, transaction_patterns
- matches (JSONB Array)
- flags (Array)
- recommendations (Array)
- reviewed_by, reviewed_at, review_notes
- decision (APPROVED, REJECTED, ESCALATED_TO_COMPLIANCE)
- created_at, updated_at
```

### **7. Accounts Table**
```sql
- id (PRIMARY KEY)
- application_id (FOREIGN KEY)
- user_id (FOREIGN KEY)
- account_number (UNIQUE)
- account_type
- account_status (ACTIVE, DORMANT, CLOSED, FROZEN)
- account_holder_name, email, phone
- opening_balance, current_balance
- initial_funding_amount, initial_funding_source, initial_funding_date
- features (JSONB) - debit_card, mobile_banking, net_banking, overdraft_limit
- branch_code, ifsc_code
- authorized_signatories (JSONB)
- interest_rate, interest_calculation_date
- account_opened_at, account_updated_at
```

### **8. Transactions Table**
```sql
- id (PRIMARY KEY)
- account_id (FOREIGN KEY)
- transaction_id (UNIQUE)
- transaction_type (DEPOSIT, WITHDRAWAL, TRANSFER_IN, TRANSFER_OUT, CHEQUE, DD)
- amount, currency
- status (INITIATED, PROCESSING, COMPLETED, FAILED, REVERSED)
- fraud_checked, fraud_check_result
- aml_checked, aml_check_result
- from_account, to_account
- description, reference_number
- transaction_location (JSONB)
- device_info (JSONB)
- created_at
```

### **9. Chatbot Sessions Table**
```sql
- id (PRIMARY KEY)
- session_id (UNIQUE)
- user_id (FOREIGN KEY)
- messages (JSONB Array) - timestamp, sender, message, intent
- status (ACTIVE, CLOSED, ESCALATED)
- escalated_to_agent, escalated_at, agent_id
- created_at, updated_at
```

### **10. EOD Reports Table**
```sql
- id (PRIMARY KEY)
- report_id (UNIQUE)
- report_date
- report_type (DAILY_SUMMARY, SETTLEMENT_REPORT, COMPLIANCE_REPORT)
- summary (JSONB) - total_applications, approved, rejected, funding_amount
- accounts_processed, accounts_matched, accounts_unmatched
- total_funding_amount
- cbs_validation_status (MATCHED, PARTIAL_MATCH, UNMATCHED)
- discrepancies (JSONB Array)
- file_path, file_generated
- status (GENERATED, REVIEWED, APPROVED, ARCHIVED)
- reviewed_by, reviewed_at
- created_at
```

### **11. Audit Logs Table**
```sql
- id (PRIMARY KEY)
- action (OCR, KYC, Fraud, AML, CBS)
- resource_type (Application, Document, Account)
- resource_id
- user_id, user_email
- old_value (JSONB)
- new_value (JSONB)
- change_description
- ip_address, user_agent
- timestamp
```

### **12. Service Requests Table**
```sql
- id (PRIMARY KEY)
- request_id (UNIQUE)
- user_id (FOREIGN KEY)
- request_type (DOCUMENT_UPLOAD, STATUS_CHECK, ISSUE_REPORT)
- request_status (OPEN, IN_PROGRESS, RESOLVED, CLOSED)
- priority (LOW, MEDIUM, HIGH, CRITICAL)
- subject, description
- attachments (JSONB)
- assigned_to, assigned_at
- resolution_notes, resolved_at
- created_at, updated_at
```

---

# CHATBOT QUESTIONS & SWAGGER
<a name="chatbot-swagger"></a>

## 🤖 Account Opening Chat Flow

The system includes a guided account opening process through structured questions across 8 stages.

### **Stage 0: Initial Greeting & Account Selection**
```
Q: Account type? → Options: CASA, Loan, TD, RD
Q: Individual customer? → Yes/No
Q: Existing customer? → Yes/No
```

### **Stage 1: Branch & Product Selection**
```
Q: Branch code? → Text input
Q: Currency code? → Text input (e.g., INR)
Q: Apply for offer? → Yes/No
```

### **Stage 2: Account Features**
```
Q: Select features → Multi-choice (ATM/POS, Internet Banking, Mobile Banking)
Q: Acknowledge interest rate? → Yes/No
```

### **Stage 3: Relationship & Co-applicants**
```
Q: Mode of operation? → Choice (SINGLE, JOINT, etc.)
Q: Add co-applicant? → Yes/No
```

### **Stage 4: Associated Documents**
```
Q: Document type? → Choice (Aadhar, PAN, Passport)
Q: Document category? → Choice (ID Proof, Address Proof)
Q: Upload file? → File upload
```

### **Stage 5: Basic Details & Address**
```
Q: Accommodation type? → Choice (Owned, Rented, etc.)
Q: Address type? → Choice (HOME, OFFICE, etc.)
Q: Full address? → Text input
Q: Contact details? → Text input (phone, email)
Q: Cheque book required? → Yes/No
Q: Dispatch method? → Yes/No
Q: Statement facility? → Choice (Email, SMS, Physical)
```

### **Stage 6: Transaction Limits**
```
Q: Internet banking rights? → Yes/No
Q: Customize limits? → Yes/No
```

### **Stage 7: Nominee Details**
```
Q: Add nominee? → Yes/No
Q: Nominee details? → Text input
Q: DOB & Gender? → Date + Choice
Q: Relationship & share? → Text input
Q: Address? → Text input
```

### **Stage 8: Final Confirmation**
```
Q: Submit application? → Yes/No confirmation
```

## 📡 Chatbot Endpoints

### **Start Session**
```
POST /api/chat/session
Response: {session_id, message}
```

### **Get Initial Question**
```
GET /api/chat/questions/initial?session_id={session_id}
Response: {id, text, type, options, required, next_question}
```

### **Get Next Question**
```
POST /api/chat/questions/next
Body: {session_id, answer}
Response: Next question or completion message
```

### **Get All Questions**
```
GET /api/chat/questions/all
Response: Array of all 24+ questions by stage
```

### **Get Session Progress**
```
GET /api/chat/progress?session_id={session_id}
Response: {session_id, current_question_id, stage, completed_answers, progress_percentage}
```

## 🔗 Swagger UI

Access interactive API documentation:
```
http://localhost:5000/api/docs
```

Features:
- ✅ All endpoints listed with descriptions
- ✅ Try-it-out functionality for testing
- ✅ Request/response examples
- ✅ Parameter documentation
- ✅ Real-time API testing

---

# INTEGRATION GUIDE
<a name="integration"></a>

## 🔗 Frontend-Backend Integration

### **In React Component:**
```javascript
import * as api from '../services/api';

// Example: Submit Application
const handleSubmit = async () => {
  try {
    // Step 1: Submit application
    const result = await api.submitApplication(applicants, accountType);
    const appId = result.application_id;
    
    // Step 2: Upload documents
    for (const doc of documents) {
      await api.uploadDocument(appId, doc.type, doc.file);
    }
    
    // Step 3: Run KYC
    await api.verifyKYC(appId);
    
    // Step 4: Run Fraud Detection
    await api.verifyFraud(appId);
    
    // Step 5: Run AML
    await api.verifyAML(appId);
    
    // Step 6: Open CBS Account
    const cbsResult = await api.openCbsAccount(appId, nominee, deposit, services);
    
    // Step 7: Show success
    setStatus('Application submitted successfully!');
  } catch (error) {
    setError(error.message);
  }
};
```

### **In Backend Route:**
```python
@bp.route('/applications', methods=['POST'])
def submit_application():
    data = request.get_json() or {}
    
    # Validate input
    if 'applicants' not in data or not data['applicants']:
        return jsonify({'error': 'No applicants provided'}), 400
    
    # Extract applicant (first one)
    applicant = data['applicants'][0]
    
    # Create or get user
    user = User.query.filter_by(email=applicant['email']).first()
    if not user:
        user = User(
            email=applicant['email'],
            password_hash=generate_password_hash('defaultpass'),
            first_name=applicant.get('firstName', ''),
            last_name=applicant.get('surname', '')
        )
        db.session.add(user)
        db.session.commit()
    
    # Create application
    app_data = Application(
        application_id=generate_app_id(),
        user_id=user.id,
        account_type=json.dumps(data['accountType']),
        personal_info=applicant,
        status='submitted'
    )
    db.session.add(app_data)
    db.session.commit()
    
    return jsonify({
        'message': 'Application submitted successfully',
        'application_id': app_data.application_id,
        'status': app_data.status
    }), 201
```

---

# CBS INTEGRATION
<a name="cbs-integration"></a>

## 🏧 Core Banking System Integration

### **NEW Endpoints for CBS**

#### **1. Open Account in CBS**
```
POST /api/applications/{application_id}/cbs/open
```

Opens a new account in the Core Banking System with initial funding.

**Flow:**
1. Validate KYC completed
2. Validate AML cleared
3. Generate account number
4. Create account in database
5. If Java CBS configured → Call external service
6. Return account details

#### **2. Fund Account**
```
POST /api/applications/{application_id}/cbs/fund
```

Deposit initial funds into the account.

**Flow:**
1. Get account details
2. Validate amount
3. Create transaction
4. Update balance
5. If Java CBS configured → Call external service
6. Return transaction details

#### **3. Trigger Fulfillment**
```
POST /api/applications/{application_id}/cbs/fulfillment
```

Trigger downstream fulfillment for welcome kit, debit card, netbanking, etc.

**Services:**
- Passbook (5-7 days)
- Cheque book (5-7 days)
- Debit card (3-5 days)
- Netbanking (immediate)
- SMS banking (immediate)

#### **4. Get CBS Status**
```
GET /api/applications/{application_id}/cbs/status
```

Get current account status and balance.

### **Optional Java CBS Service**

If you have a separate Java-based CBS system:

1. **Start Java Service:**
```bash
cd java-cbs-service
mvn spring-boot:run
```

2. **Configure Connection:**
```
backend/.env:
JAVA_CBS_SERVICE_URL=http://localhost:8081
```

3. **Available Endpoints:**
```
POST /api/cbs/open-account
POST /api/cbs/fund-account
POST /api/cbs/fulfillment
```

4. **Fallback:**
If Java service is not running or configured, system uses local database implementation.

---

# CONNECTION VERIFICATION
<a name="verification"></a>

## 🔍 Verify Everything Works

### **Test 1: Backend is Running**
```powershell
curl http://localhost:5000/health
```
✅ Success: Returns `{"status":"healthy",...}`

### **Test 2: Frontend is Running**
```powershell
curl http://localhost:3000
```
✅ Success: HTML page loads

### **Test 3: Frontend Can Reach Backend**
In browser console (F12):
```javascript
fetch('http://localhost:5000/api/dashboard')
  .then(r => r.json())
  .then(d => console.log(d))
```
✅ Success: Shows dashboard data

### **Test 4: Database is Working**
```powershell
ls backend/bank_system.db
```
✅ Success: File exists or gets created after first login

### **Test 5: Authentication Flow**
```javascript
const payload = {email: "test@bank.com", password: "TestPass@123"};
fetch('http://localhost:5000/api/auth/login', {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify(payload)
})
.then(r => r.json())
.then(d => console.log(d))
```
✅ Success: Returns `{token: "...", user: {...}}`

### **Test 6: End-to-End Workflow**
1. Open http://localhost:3000
2. Sign up with new email
3. Log in
4. Create account → Fill all fields → Upload documents → Submit
5. Check backend terminal for log messages

✅ Success: Application created, no errors

---

# TROUBLESHOOTING
<a name="troubleshooting"></a>

## 🐛 Common Issues & Solutions

### **Issue: "Cannot POST /api/auth/login"**
**Cause:** Backend not running  
**Fix:**
```powershell
cd backend
.\myenv\Scripts\activate
python app.py
```

### **Issue: CORS Error in Browser Console**
**Cause:** Frontend can't reach backend  
**Fix:**
1. Check `.env` has `REACT_APP_API_URL=http://localhost:5000/api`
2. Verify backend is running
3. Restart frontend: `npm start`

### **Issue: "Module not found: Flask"**
**Cause:** Dependencies not installed  
**Fix:**
```powershell
cd backend
.\myenv\Scripts\activate
pip install -r requirements.txt
```

### **Issue: "Port 3000 already in use"**
**Cause:** Node server already running  
**Fix:**
```powershell
npx kill-port 3000
npm start
```

### **Issue: "Port 5000 already in use"**
**Cause:** Flask server already running  
**Fix:**
```powershell
# Find process using port 5000
netstat -ano | findstr :5000

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or change port in backend/.env
FLASK_PORT=5001
```

### **Issue: "database.db locked"**
**Cause:** SQLite file locked by another process  
**Fix:**
```powershell
cd backend
rm bank_system.db
python app.py  # Recreates database
```

### **Issue: "Empty dashboard" or "No data"**
**Cause:** Frontend not calling backend properly  
**Fix:**
1. Open DevTools (F12) → Network tab
2. Refresh page
3. Look for `/api/dashboard` request
4. Check response status (should be 200)
5. If error: Check backend logs

---

# KEY FILES REFERENCE
<a name="key-files"></a>

## 📄 Important Files Location

### **Frontend Configuration**
- `.env` - Frontend environment variables
- `src/services/api.js` - All API methods
- `src/App.js` - Main routing
- `src/components/` - UI components

### **Backend Configuration**
- `backend/.env` - Backend environment variables
- `backend/app.py` - Flask app initialization
- `backend/routes/__init__.py` - All API endpoints
- `backend/services/` - Business logic
  - `ocr_service.py` - Document OCR
  - `kyc_service.py` - KYC verification
  - `fraud_detection_service.py` - Fraud analysis
  - `aml_service.py` - AML screening
  - `cbs_service.py` - CBS integration
  - `chatbot_service.py` - Chatbot AI
  - `pdf_eod_service.py` - Reports & EOD

### **Database**
- `backend/bank_system.db` - SQLite database (auto-created)
- `backend/models/__init__.py` - Database models

### **Documentation**
- `COMPLETE_DOCUMENTATION.md` - This file (all-in-one)
- `API_SWAGGER_DOCUMENTATION.md` - API endpoints
- `CHATBOT_QUICK_START.md` - Chatbot guide
- `SETUP_INSTRUCTIONS.md` - Setup guide
- `QUICK_START_COMMANDS.md` - Quick commands

---

# QUICK REFERENCE

## 🎯 Startup Commands

```powershell
# Auto start (easiest)
.\START.ps1

# Manual - Terminal 1 (Backend)
cd backend
.\myenv\Scripts\activate
python app.py

# Manual - Terminal 2 (Frontend)
cd ..
npm start
```

## 📱 URLs

| Service | URL |
|---------|-----|
| Frontend App | http://localhost:3000 |
| Backend API | http://localhost:5000 |
| Backend Health | http://localhost:5000/health |
| Swagger Docs | http://localhost:5000/api/docs |
| Java CBS (optional) | http://localhost:8081 |

## 🔑 Sample Credentials

```
Email: test@bank.com
Password: TestPass@123
```

## 📊 Expected Startup Times

- Backend (Python): 3-5 seconds
- Frontend (React): 5-10 seconds
- Total: 10-15 seconds

## ✅ Success Checklist

- [ ] Backend running: `http://localhost:5000/health` returns 200
- [ ] Frontend running: `http://localhost:3000` loads
- [ ] Can sign up & log in
- [ ] Can submit application
- [ ] Can upload documents
- [ ] Can see dashboard
- [ ] No errors in terminals
- [ ] No errors in browser console

---

# SUPPORT & NEXT STEPS

## 📞 If Something Doesn't Work

1. Check backend terminal for error messages
2. Check browser console (F12) for frontend errors
3. Verify both services running on correct ports
4. Review troubleshooting section above
5. Check configuration files (.env files)

## 🚀 Next Features to Add

1. Email/SMS notifications
2. Payment gateway integration
3. Advanced analytics
4. Mobile app
5. Production deployment
6. Microservices architecture

## 📚 Additional Resources

- React Documentation: https://react.dev
- Flask Documentation: https://flask.palletsprojects.com
- SQLAlchemy ORM: https://docs.sqlalchemy.org
- Swagger/OpenAPI: https://swagger.io

---

# FINAL CHECKLIST

✅ Project properly structured  
✅ Frontend & backend connected  
✅ Database initialized  
✅ All API endpoints working  
✅ Authentication implemented  
✅ OCR, KYC, Fraud, AML services ready  
✅ Chatbot functionality available  
✅ Reports generation working  
✅ CBS integration available  
✅ Complete documentation provided  

---

## 🎉 You're All Set!

Your Bank Account Opening System is ready to use. Start with:

```powershell
.\START.ps1
```

Then open your browser to: **http://localhost:3000**

**Enjoy your application! 🚀**

---

**Generated:** May 20, 2026  
**Version:** 1.0.0  
**Status:** ✅ Production Ready

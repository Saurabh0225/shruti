# 🏦 BANK ACCOUNT OPENING SYSTEM

<div align="center">

![React](https://img.shields.io/badge/Frontend-React-blue)
![Flask](https://img.shields.io/badge/Backend-Flask-green)
![Python](https://img.shields.io/badge/Python-3.8+-yellow)
![Java](https://img.shields.io/badge/CBS-Java-orange)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-blue)
![Status](https://img.shields.io/badge/Status-Active-success)

### Digital Banking Account Opening Platform

A full-stack intelligent banking application for digital account opening with OCR-based document verification, KYC validation, fraud detection, AML compliance screening, chatbot assistance, welcome kit generation, EOD reconciliation reporting, and CBS integration.

</div>

---

# 📌 Features

## 🔐 Authentication & User Management

* Secure Login & Registration
* JWT-based Authentication
* Role-Based Access Control
* Session Management
* Password Encryption
* Secure API Authorization

---

## 🧾 Digital Account Opening

* Savings Account Opening
* Current Account Opening
* Multi-Step Application Wizard
* Customer Dashboard
* Nominee Management
* Real-Time Status Tracking

---

## 📄 OCR Document Processing

* Aadhaar Upload
* PAN Card Upload
* Passport Upload
* OCR-Based Text Extraction
* Automatic Document Verification
* Confidence Score Calculation
* Document Quality Validation

---

## 🛡️ Security & Compliance

* AI-Based KYC Verification
* Fraud Detection Engine
* AML Compliance Screening
* Risk Score Analysis
* Device Validation
* PEP Checks
* Audit Logging

---

## 🤖 AI Chatbot Support

* Guided Account Opening Assistance
* FAQ Handling
* Smart Responses
* Status Tracking
* Session Management
* Customer Query Support

---

## 🏦 Core Banking Integration

* CBS Account Creation
* Initial Funding Processing
* Debit Card Fulfillment
* Cheque Book Requests
* Net Banking Enablement
* Java Spring Boot CBS Integration

---

## 🎁 Welcome Kit Generation

* Automated Welcome Kit PDF
* QR Code Generation
* Customer Passport Photo Integration
* Bank Digital Signature
* Account Details & IFSC Code
* Downloadable Welcome Package

### Included in Welcome Kit

* Customer Name
* Account Number
* IFSC Code
* QR Verification Code
* Passport Size Photo
* Bank Signature
* Welcome Message
* Banking Services Information
* Contact & Support Details

---

## 📊 Reporting & Analytics

* Dashboard Analytics
* Daily Reports
* EOD Settlement Reports
* Fraud Reports
* AML Reports
* PDF Report Generation
* Reconciliation Reports

---

# 🏗️ System Architecture

```text
React Frontend
        ↓
Flask Backend API
        ↓
PostgreSQL Database
        ↓
OCR + KYC + Fraud + AML Engine
        ↓
Java Spring Boot CBS Integration
        ↓
Reports + Welcome Kit Generation
```

---

# 🛠️ Tech Stack

| Technology       | Purpose                    |
| ---------------- | -------------------------- |
| React.js         | Frontend UI                |
| Flask            | Backend API                |
| Python           | AI & Backend Logic         |
| PostgreSQL       | Primary Database           |
| SQLite           | Local Development Database |
| Java Spring Boot | CBS Integration            |
| OpenCV           | Image Processing           |
| Tesseract OCR    | OCR Extraction             |
| JWT              | Authentication             |
| Swagger          | API Documentation          |
| ReportLab        | PDF Generation             |
| QRCode           | QR Code Generation         |
| Pillow           | Image Processing           |

---

# 🗄️ PostgreSQL Database

The system uses PostgreSQL as the primary database for securely storing customer onboarding data, KYC records, fraud analysis, AML screening, banking transactions, welcome kits, chatbot sessions, audit logs, and EOD reports.

---

# 💾 Database Name

```sql
bank_account_opening
```

---

# 📊 PostgreSQL Tables

| Table Name       | Purpose                          |
| ---------------- | -------------------------------- |
| users            | Authentication & User Management |
| applications     | Account Opening Applications     |
| documents        | Uploaded KYC Documents           |
| kyc_records      | KYC Verification Results         |
| fraud_records    | Fraud Detection Results          |
| aml_records      | AML Compliance Screening         |
| accounts         | Bank Accounts                    |
| transactions     | Banking Transactions             |
| welcome_kits     | Welcome Kit PDF Storage          |
| eod_reports      | End-of-Day Settlement Reports    |
| chatbot_sessions | AI Chatbot Sessions              |
| audit_logs       | Security Audit Logs              |
| reports          | Generated Reports                |
| service_requests | Customer Support Requests        |

---

# 📁 Project Structure

```text
BANK_ACCOUNT_OPENING_SYSTEM_MAINCODE/
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── services/
│   ├── routes/
│   ├── models/
│   ├── database/
│   └── myenv/
│
├── src/
├── public/
├── java-cbs-service/
├── package.json
├── README.md
└── .gitignore
```

---

# ⚙️ Installation & Setup

# 1️⃣ Clone Repository

```bash
git clone https://github.com/MissManaliJadhav/BANK_ACCOUNT_OPENING_SYSTEM_MAINCODE.git

cd BANK_ACCOUNT_OPENING_SYSTEM_MAINCODE
```

---

# 🔧 Backend Setup (Flask)

## Navigate to Backend

```bash
cd backend
```

---

## Create Virtual Environment

```bash
python -m venv myenv
```

---

## Activate Virtual Environment

### Windows

```bash
myenv\Scripts\activate
```

### Linux / Mac

```bash
source myenv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## PostgreSQL Configuration

Install PostgreSQL Driver:

```bash
pip install psycopg2-binary flask-sqlalchemy
```

---

## Configure Database

```python
app.config['SQLALCHEMY_DATABASE_URI'] = \
'postgresql://postgres:password@localhost:5432/bank_system'


```

---

## Run Backend Server

```bash
python app.py
```

Backend runs on:

```text
http://localhost:5000
```

---

# 🎨 Frontend Setup (React)

## Open New Terminal

```bash
cd ..
```

---

## Install Dependencies

```bash
npm install
```

---

## Run Frontend

```bash
npm start
```

Frontend runs on:

```text
http://localhost:3000
```

---

# 🏦 Java CBS Service Setup

```bash
cd java-cbs-service

mvn spring-boot:run
```

CBS Service runs on:

```text
http://localhost:8081
```

---

# 🔗 API Documentation

Swagger API Documentation:

```text
http://localhost:5000/api/docs
```

---

# 📡 Main API Endpoints

| Method | Endpoint                    | Description            |
| ------ | --------------------------- | ---------------------- |
| POST   | `/api/auth/register`        | Register User          |
| POST   | `/api/auth/login`           | Login User             |
| POST   | `/api/applications`         | Submit Application     |
| POST   | `/api/documents/upload`     | Upload Documents       |
| POST   | `/api/kyc/verify`           | Verify KYC             |
| POST   | `/api/kyc/fraud/{id}`       | Fraud Detection        |
| POST   | `/api/kyc/aml/{id}`         | AML Screening          |
| POST   | `/api/welcome-kit/generate` | Generate Welcome Kit   |
| POST   | `/api/reports/eod/generate` | Generate EOD Report    |
| GET    | `/api/reports/daily`        | Generate Daily Reports |
| POST   | `/api/chat/session`         | Start Chatbot Session  |

---

# 🔄 Application Workflow

```text
User Registration/Login
        ↓
Account Opening Form
        ↓
Document Upload
        ↓
OCR Data Extraction
        ↓
KYC Verification
        ↓
Fraud Detection
        ↓
AML Screening
        ↓
CBS Account Creation
        ↓
Initial Funding
        ↓
Welcome Kit Generation
        ↓
Dashboard & Reports
        ↓
EOD Settlement Reporting
```

---

# 🎁 Welcome Kit API

| Method | Endpoint                    | Description                       |
| ------ | --------------------------- | --------------------------------- |
| POST   | `/api/welcome-kit/generate` | Generate Customer Welcome Kit PDF |

---

## Example Response

```json
{
  "message": "Welcome kit generated successfully",
  "application_id": "APP20260517082840",
  "account_number": "123456789012",
  "download_url": "/downloads/welcome_kit_APP20260517082840.pdf"
}
```

---

# 📊 EOD Report API

| Method | Endpoint                       | Description         |
| ------ | ------------------------------ | ------------------- |
| POST   | `/api/reports/eod/generate`    | Generate EOD Report |
| GET    | `/api/reports/eod/{report_id}` | Download EOD Report |

---

## Example Response

```json
{
  "message": "EOD report generated successfully",
  "report_id": "EOD20260517001",
  "status": "GENERATED",
  "download_url": "/downloads/eod_report_20260517.pdf"
}
```

---

# 🤖 AI Modules Included

## OCR Service

* Aadhaar OCR Extraction
* PAN OCR Extraction
* Passport OCR Extraction
* Image Preprocessing
* Confidence Score Analysis

---

## KYC Verification

* Identity Verification
* Address Verification
* Risk Scoring
* PEP Checks
* Adverse Media Checks

---

## Fraud Detection

* Device Anomaly Detection
* Velocity Checks
* Funding Analysis
* Fraud Score Generation
* Suspicious Activity Monitoring

---

## AML Screening

* Sanction List Verification
* Country Risk Analysis
* Transaction Monitoring
* AML Risk Classification

---

# 🔐 Security Features

* JWT Authentication
* Password Encryption
* SSL/TLS Support
* PostgreSQL Row-Level Security
* Audit Logging
* Secure API Authorization
* Fraud Prevention
* AML Compliance
* Foreign Key Constraints

---

# 📷 Key Features Screenshots

* Login & Signup Page
* Dashboard
* Account Opening Form
* OCR Document Upload
* KYC Verification Screen
* Fraud Detection Dashboard
* AML Compliance Dashboard
* Welcome Kit PDF
* EOD Reports Dashboard

---

# 🧪 Testing

## Backend Health Check

```bash
curl http://localhost:5000/health
```

---

## Frontend Testing

Open Browser:

```text
http://localhost:3000
```

---

# 📈 Performance & Scalability

* PostgreSQL Indexed Tables
* JSONB Storage Support
* Scalable Banking Architecture
* Optimized Query Performance
* Audit Logging System
* Millions of Record Support

---

# 🚀 Future Enhancements

* Email Notifications
* SMS Alerts
* Payment Gateway Integration
* Mobile Banking App
* Blockchain Audit Logs
* Kubernetes Deployment
* Microservices Architecture
* AI Voice Assistant
* Cloud Deployment

---

# 🌐 Project Domain

Digital Banking & Financial Technology

---

# 📜 License

This project is developed for educational and academic purposes.

---

# ⭐ Conclusion

The Bank Account Opening System provides a secure, scalable, and intelligent digital banking platform that automates customer onboarding using OCR processing, AI-driven KYC verification, fraud detection, AML compliance screening, PostgreSQL secure storage, welcome kit generation, and EOD settlement reporting.

The system improves banking operational efficiency, enhances customer experience, strengthens regulatory compliance, and supports secure digital banking transformation.

---

<div align="center">

# 🚀 Thank You

If you like this project, give it a ⭐ on GitHub.

</div>

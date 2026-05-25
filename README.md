# 🏦 BANK ACCOUNT OPENING SYSTEM

<div align="center">

![React](https://img.shields.io/badge/Frontend-React-blue)
![Flask](https://img.shields.io/badge/Backend-Flask-green)
![Python](https://img.shields.io/badge/Python-3.8+-yellow)
![Java](https://img.shields.io/badge/CBS-Java-orange)
![Database](https://img.shields.io/badge/Database-SQLite%20%2F%20PostgreSQL-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-success)

### Digital Banking Account Opening Platform

A full-stack intelligent banking application for digital account opening with OCR-based document verification, KYC validation, fraud detection, AML compliance screening, chatbot assistance, and CBS integration.

</div>

---

# 📌 Features

## 🔐 Authentication & User Management

* Secure Login & Registration
* JWT-based Authentication
* Role-Based Access Control
* Session Management

## 🧾 Digital Account Opening

* Savings / Current Account Opening
* Multi-Step Account Opening Wizard
* Nominee Management
* Customer Dashboard

## 📄 Document Processing

* Aadhaar / PAN / Passport Upload
* OCR-Based Data Extraction
* Automatic Verification
* Document Validation

## 🛡️ Security & Compliance

* AI-Based KYC Verification
* Fraud Detection Engine
* AML Compliance Screening
* Risk Score Analysis

## 🤖 AI Chatbot Support

* Guided Account Opening Questions
* FAQ Assistance
* Status Tracking
* Smart Response System

## 🏦 Core Banking Integration

* CBS Account Creation
* Initial Funding
* Debit Card / Cheque Book Fulfillment
* Net Banking Enablement

## 📊 Reporting & Analytics

* Dashboard Analytics
* Daily Reports
* EOD Settlement Reports
* PDF Report Generation

## 🎁 Welcome Kit Generation

* Automated Welcome Kit PDF Generation
* Customer Photo Integration
* QR Code Generation for Verification
* Digital Bank Signature Support
* Account Details & IFSC Information
* Downloadable PDF Welcome Package

### Included in Welcome Kit PDF

- Customer Name & Account Details
- Account Number & IFSC Code
- QR Verification Code
- Customer Passport Size Photo
- Bank Authorized Signature
- Welcome Message
- Banking Services Information
- Contact & Support Details

* Welcome Kit PDF Generation
### Welcome Kit API Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/welcome-kit/generate` | Generate Customer Welcome Kit PDF |

### Example Response

```json
{
  "message": "Welcome kit generated successfully",
  "application_id": "APP20260517082840",
  "account_number": "123456789012",
  "download_url": "/downloads/welcome_kit_APP20260517082840.pdf"
}
```

### Technologies Used

- ReportLab (PDF Generation)
- QRCode Python Library
- Pillow (Image Processing)
- Flask API Integration
---

# 🏗️ System Architecture

```text
React Frontend  →  Flask Backend  →  Database
                         ↓
                OCR + KYC + Fraud + AML
                         ↓
                 Java CBS Integration
```

---

# 🛠️ Tech Stack

| Technology        | Purpose             |
| ----------------- | ------------------- |
| React.js          | Frontend UI         |
| Flask             | Backend API         |
| Python            | AI & Backend Logic  |
| SQLite/PostgreSQL | Database            |
| Java Spring Boot  | CBS Integration     |
| OpenCV & OCR      | Document Processing |
| JWT               | Authentication      |
| Swagger           | API Documentation   |

---

# 📁 Project Structure

```text
BANK_ACCOUNT_OPENING_SYSTEM_MAINCODE/
│
├── backend/                    # Flask Backend
│   ├── app.py
│   ├── requirements.txt
│   ├── services/
│   ├── routes/
│   ├── models/
│   └── myenv/
│
├── src/                        # React Frontend
├── public/
├── java-cbs-service/           # Java CBS Service
├── package.json
├── README.md
└── .gitignore
```

---

# ⚙️ Installation & Setup

## 1️⃣ Clone Repository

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

## Create Virtual Environment

```bash
python -m venv myenv
```

## Activate Virtual Environment

### Windows

```bash
myenv\Scripts\activate
```

### Linux / Mac

```bash
source myenv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Backend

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

## Install Dependencies

```bash
npm install
```

## Run Frontend

```bash
npm start
```

Frontend runs on:

```text
http://localhost:3000
```

---

# 🏦 Java CBS Service Setup (Optional)

```bash
cd java-cbs-service
mvn spring-boot:run
```

Runs on:

```text
http://localhost:8081
```

---

# 🔗 API Documentation

Swagger UI:

```text
http://localhost:5000/api/docs
```

---

# 📡 Main API Endpoints

| Method | Endpoint                | Description           |
| ------ | ----------------------- | --------------------- |
| POST   | `/api/auth/register`    | Register User         |
| POST   | `/api/auth/login`       | Login User            |
| POST   | `/api/applications`     | Submit Application    |
| POST   | `/api/documents/upload` | Upload Documents      |
| POST   | `/api/kyc/verify`       | Verify KYC            |
| POST   | `/api/kyc/fraud/{id}`   | Fraud Detection       |
| POST   | `/api/kyc/aml/{id}`     | AML Screening         |
| GET    | `/api/reports/daily`    | Generate Reports      |
| POST   | `/api/chat/session`     | Start Chatbot Session |

---

# 🔄 Application Workflow

```text
User Registration/Login
        ↓
Account Opening Form
        ↓
Document Upload
        ↓
OCR Extraction
        ↓
KYC Verification
        ↓
Fraud Detection
        ↓
AML Screening
        ↓
CBS Account Creation
        ↓
Funding & Fulfillment
        ↓
Dashboard & Reports
```

---

# 📊 Database Modules

The system contains:

* Users Table
* Applications Table
* Documents Table
* KYC Records
* Fraud Records
* AML Records
* Accounts Table
* Transactions Table
* Chatbot Sessions
* Audit Logs
* Reports Table

---

# 🤖 AI Modules Included

## OCR Service

* Extracts text from Aadhaar, PAN, Passport
* Performs image preprocessing
* Calculates confidence score

## KYC Verification

* Identity Verification
* Address Verification
* PEP Checks
* Risk Scoring

## Fraud Detection

* Device anomaly checks
* Velocity checks
* Funding analysis
* Fraud score generation

## AML Screening

* Sanction list checking
* Country risk analysis
* Transaction monitoring

---

# 📷 Key Features Screenshots

* Login & Signup Page
* Dashboard
* Account Opening Form
* Document Upload Page
* KYC Verification
* Fraud Detection Result
* AML Compliance Screen
* Reports Dashboard

---

# 🧪 Testing

## Backend Health Check

```bash
curl http://localhost:5000/health
```

## Frontend

Open browser:

```text
http://localhost:3000
```

---

# 🚀 Future Enhancements

* Email & SMS Notifications
* Payment Gateway Integration
* Mobile Banking App
* Blockchain Audit Logs
* Cloud Deployment
* Microservices Architecture
* AI Voice Assistant

---


### Project Domain

Bank Account Opening System

---

# 📜 License

This project is developed for educational and academic purposes.

---

# ⭐ Conclusion

The Bank Account Opening System provides a secure, scalable, and intelligent digital banking solution that automates customer onboarding using AI-driven verification, fraud detection, OCR processing, and compliance validation.

It improves operational efficiency, enhances customer experience, and supports secure digital banking transformation.

---

<div align="center">

## 🚀 Thank You

If you like this project, give it a ⭐ on GitHub.

</div>

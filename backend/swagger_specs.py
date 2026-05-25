"""
Swagger/Flasgger specifications for all API endpoints
Provides detailed API documentation for KYC, OCR, AML, Fraud Detection, and EOD services
"""

# ============================================================================
# KYC VERIFICATION ENDPOINTS
# ============================================================================

KYC_VERIFY_SPEC = {
    "tags": ["KYC"],
    "summary": "Trigger KYC verification",
    "description": """
    Performs comprehensive Know Your Customer (KYC) verification for a bank application.
    Validates identity documents, verifies personal information, checks PEP status (Politically Exposed Persons),
    and performs adverse media checks.
    """,
    "parameters": [
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "required": ["application_id"],
                "properties": {
                    "application_id": {
                        "type": "string",
                        "description": "Unique application identifier",
                        "example": "APP20260517082840"
                    }
                }
            }
        }
    ],
    "responses": {
        "200": {
            "description": "KYC verification completed successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "KYC verification completed"},
                    "application_id": {"type": "string"},
                    "kyc_status": {"type": "string", "enum": ["pending", "approved", "rejected", "review_required"]},
                    "result": {
                        "type": "object",
                        "properties": {
                            "kyc_id": {"type": "string", "description": "Unique KYC record ID"},
                            "status": {"type": "string", "enum": ["APPROVED", "REJECTED", "APPROVED_WITH_RESTRICTIONS", "REVIEW_REQUIRED"]},
                            "risk_score": {"type": "integer", "minimum": 0, "maximum": 100},
                            "risk_level": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
                            "verifications": {
                                "type": "object",
                                "properties": {
                                    "documents": {"type": "object"},
                                    "identity": {"type": "object"},
                                    "address": {"type": "object"},
                                    "pep_check": {"type": "object"},
                                    "adverse_media": {"type": "object"}
                                }
                            },
                            "checks_passed": {"type": "array", "items": {"type": "string"}},
                            "checks_failed": {"type": "array", "items": {"type": "string"}},
                            "timestamp": {"type": "string", "format": "date-time"}
                        }
                    }
                }
            }
        },
        "400": {
            "description": "Missing required parameter - application_id is required",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "404": {
            "description": "Application not found",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "500": {
            "description": "Internal server error during KYC verification",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        }
    }
}

KYC_STATUS_SPEC = {
    "tags": ["KYC"],
    "summary": "Get KYC verification status",
    "description": "Retrieve the current KYC verification status and detailed results for an application",
    "parameters": [
        {
            "name": "application_id",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Application ID to retrieve KYC status",
            "example": "APP20260517082840"
        }
    ],
    "responses": {
        "200": {
            "description": "KYC status retrieved successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "application_id": {"type": "string"},
                    "status": {"type": "string", "enum": ["pending", "approved", "rejected", "review_required"]},
                    "kyc_id": {"type": "string"},
                    "application_status": {"type": "string"},
                    "details": {"type": "object"}
                }
            }
        },
        "404": {
            "description": "Application not found",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "500": {
            "description": "Server error retrieving KYC status",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        }
    }
}

# ============================================================================
# OCR PROCESSING ENDPOINTS
# ============================================================================

DOCUMENT_UPLOAD_SPEC = {
    "tags": ["Documents"],
    "summary": "Upload and process document with OCR",
    "description": """
    Uploads a document (identity proof, address proof, etc.) and performs Optical Character Recognition (OCR)
    to extract text and relevant fields from the document. Supported document types include PAN, Aadhaar,
    Passport, Driving License, and other identity/address proof documents.
    """,
    "consumes": ["multipart/form-data"],
    "parameters": [
        {
            "name": "file",
            "in": "formData",
            "type": "file",
            "required": True,
            "description": "Document file to upload (PDF, JPG, PNG, BMP, TIFF)",
            "example": "identity_document.pdf"
        },
        {
            "name": "application_id",
            "in": "formData",
            "type": "string",
            "required": True,
            "description": "Application ID to associate with the document",
            "example": "APP20260517082840"
        },
        {
            "name": "document_type",
            "in": "formData",
            "type": "string",
            "required": True,
            "enum": ["pan", "aadhaar", "aadhar", "passport", "driving_license", "photo", "signature", "other"],
            "description": "Type of document being uploaded"
        }
    ],
    "responses": {
        "201": {
            "description": "Document uploaded and OCR processed successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "Document uploaded successfully"},
                    "document_id": {"type": "integer"},
                    "extracted_data": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Extracted name from document"},
                            "dob": {"type": "string", "format": "date", "description": "Date of birth if present"},
                            "document_number": {"type": "string"},
                            "expiry_date": {"type": "string", "format": "date"},
                            "father_name": {"type": "string"},
                            "address": {"type": "string"},
                            "text": {"type": "string", "description": "Raw extracted text"},
                            "confidence_score": {"type": "number", "minimum": 0, "maximum": 100}
                        }
                    }
                }
            }
        },
        "400": {
            "description": "Invalid request - missing file, application_id, or document_type",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "404": {
            "description": "Application not found",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "500": {
            "description": "OCR processing error",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        }
    }
}

# ============================================================================
# FRAUD DETECTION ENDPOINTS
# ============================================================================

FRAUD_VERIFY_SPEC = {
    "tags": ["Fraud Detection"],
    "summary": "Perform fraud detection analysis",
    "description": """
    Analyzes application data for potential fraud indicators using machine learning models
    and pattern recognition algorithms. Evaluates document authenticity, identity verification,
    and behavioral patterns to assign a fraud risk score and level.
    """,
    "parameters": [
        {
            "name": "application_id",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Application ID to perform fraud analysis",
            "example": "APP20260517082840"
        }
    ],
    "responses": {
        "200": {
            "description": "Fraud detection analysis completed successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "Fraud detection completed"},
                    "application_id": {"type": "string"},
                    "fraud_level": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
                    "result": {
                        "type": "object",
                        "properties": {
                            "fraud_risk_id": {"type": "string"},
                            "fraud_score": {"type": "integer", "minimum": 0, "maximum": 100, "description": "Fraud risk score (0-100)"},
                            "fraud_level": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
                            "indicators": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of detected fraud indicators"
                            },
                            "flags": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Warning flags for suspicious patterns"
                            },
                            "recommendations": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Recommended actions based on fraud analysis"
                            },
                            "timestamp": {"type": "string", "format": "date-time"}
                        }
                    }
                }
            }
        },
        "404": {
            "description": "Application not found",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "500": {
            "description": "Fraud detection error",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        }
    }
}

# ============================================================================
# AML SCREENING ENDPOINTS
# ============================================================================

AML_VERIFY_SPEC = {
    "tags": ["AML"],
    "summary": "Perform AML and sanctions screening",
    "description": """
    Executes comprehensive Anti-Money Laundering (AML) and sanctions screening on applicant data.
    Checks against international sanctions lists (OFAC, UN, EU), PEP databases, high-risk countries,
    and transaction patterns. Identifies compliance risks and recommends actions.
    """,
    "parameters": [
        {
            "name": "application_id",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Application ID to perform AML screening",
            "example": "APP20260517082840"
        }
    ],
    "responses": {
        "200": {
            "description": "AML screening completed successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "AML screening completed"},
                    "application_id": {"type": "string"},
                    "aml_status": {"type": "string", "enum": ["CLEAR", "MATCH", "POTENTIAL_MATCH", "REVIEW_REQUIRED"]},
                    "result": {
                        "type": "object",
                        "properties": {
                            "screening_id": {"type": "string"},
                            "overall_status": {"type": "string", "enum": ["CLEAR", "MATCH", "POTENTIAL_MATCH", "REVIEW_REQUIRED"]},
                            "risk_level": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
                            "checks": {
                                "type": "object",
                                "properties": {
                                    "sanctions_check": {
                                        "type": "object",
                                        "properties": {
                                            "status": {"type": "string"},
                                            "lists_checked": {"type": "array", "items": {"type": "string"}, "description": "OFAC, UN, EU, etc."},
                                            "matches": {"type": "array", "items": {"type": "object"}}
                                        }
                                    },
                                    "pep_check": {"type": "object"},
                                    "country_risk": {"type": "object"},
                                    "activity_risk": {"type": "object"},
                                    "transaction_patterns": {"type": "object"},
                                    "sector_risk": {"type": "object"}
                                }
                            },
                            "matches": {
                                "type": "array",
                                "items": {"type": "object"},
                                "description": "List of potential matches against watchlists"
                            },
                            "flags": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Compliance risk flags"
                            },
                            "recommendations": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Recommended actions for compliance"
                            },
                            "timestamp": {"type": "string", "format": "date-time"}
                        }
                    }
                }
            }
        },
        "404": {
            "description": "Application not found",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        },
        "500": {
            "description": "AML screening error",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        }
    }
}

# ============================================================================
# END-OF-DAY (EOD) REPORT ENDPOINTS
# ============================================================================

DAILY_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Generate daily end-of-day report",
    "description": """
    Generates comprehensive end-of-day (EOD) reports containing daily summaries, application processing
    statistics, transaction reports, settlements, compliance reports, and audit trails. Reports are
    generated in PDF format for archival and regulatory compliance.
    """,
    "parameters": [
        {
            "name": "date",
            "in": "query",
            "type": "string",
            "format": "date",
            "description": "Report date in YYYY-MM-DD format. Defaults to today if not specified",
            "example": "2026-05-17"
        }
    ],
    "responses": {
        "200": {
            "description": "Daily report generated successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "report_id": {"type": "string", "description": "Unique report identifier"},
                    "report_date": {"type": "string", "format": "date"},
                    "file_path": {"type": "string", "description": "Path to generated PDF report"},
                    "sections": {
                        "type": "object",
                        "properties": {
                            "summary": {
                                "type": "object",
                                "properties": {
                                    "total_applications": {"type": "integer"},
                                    "approved": {"type": "integer"},
                                    "rejected": {"type": "integer"},
                                    "pending": {"type": "integer"}
                                }
                            },
                            "applications": {
                                "type": "object",
                                "properties": {
                                    "submitted": {"type": "integer"},
                                    "completed": {"type": "integer"},
                                    "kyc_status_breakdown": {"type": "object"}
                                }
                            },
                            "transactions": {
                                "type": "object",
                                "properties": {
                                    "total_transactions": {"type": "integer"},
                                    "total_amount": {"type": "number"},
                                    "successful": {"type": "integer"},
                                    "failed": {"type": "integer"}
                                }
                            },
                            "settlements": {"type": "object"},
                            "compliance": {
                                "type": "object",
                                "properties": {
                                    "aml_checks": {"type": "integer"},
                                    "fraud_checks": {"type": "integer"},
                                    "kyc_completions": {"type": "integer"}
                                }
                            }
                        }
                    }
                }
            }
        },
        "500": {
            "description": "Error generating daily report",
            "schema": {"type": "object", "properties": {"error": {"type": "string"}}}
        }
    }
}

APPLICATION_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Generate application processing report",
    "description": """
    Generates detailed application processing reports for a specified date range,
    including statistics on applications submitted, approved, rejected, and pending,
    as well as breakdowns by account type and processing status.
    """,
    "parameters": [
        {
            "name": "date_from",
            "in": "query",
            "type": "string",
            "format": "date",
            "description": "Report start date (YYYY-MM-DD)"
        },
        {
            "name": "date_to",
            "in": "query",
            "type": "string",
            "format": "date",
            "description": "Report end date (YYYY-MM-DD)"
        }
    ],
    "responses": {
        "200": {
            "description": "Application report generated successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "report_id": {"type": "string"},
                    "report_type": {"type": "string", "example": "application_report"},
                    "period_from": {"type": "string", "format": "date"},
                    "period_to": {"type": "string", "format": "date"},
                    "generated_at": {"type": "string", "format": "date-time"},
                    "file_path": {"type": "string"}
                }
            }
        }
    }
}

TRANSACTION_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Generate transaction report",
    "description": "Generates transaction reports showing all transactions processed within a date range",
    "parameters": [
        {
            "name": "date_from",
            "in": "query",
            "type": "string",
            "format": "date"
        },
        {
            "name": "date_to",
            "in": "query",
            "type": "string",
            "format": "date"
        }
    ],
    "responses": {
        "200": {
            "description": "Transaction report generated successfully",
            "schema": {"type": "object"}
        }
    }
}

SETTLEMENT_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Generate settlement report",
    "description": "Generates settlement reports for end-of-day account settlements",
    "parameters": [
        {
            "name": "date",
            "in": "query",
            "type": "string",
            "format": "date"
        }
    ],
    "responses": {
        "200": {
            "description": "Settlement report generated successfully",
            "schema": {"type": "object"}
        }
    }
}

COMPLIANCE_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Generate compliance report",
    "description": """
    Generates compliance reports including KYC completions, AML screening results,
    fraud detection outcomes, and regulatory compliance metrics
    """,
    "parameters": [
        {
            "name": "date",
            "in": "query",
            "type": "string",
            "format": "date"
        }
    ],
    "responses": {
        "200": {
            "description": "Compliance report generated successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "report_id": {"type": "string"},
                    "kyc_completions": {"type": "integer"},
                    "aml_screenings": {"type": "integer"},
                    "fraud_detections": {"type": "integer"},
                    "compliance_status": {"type": "string"}
                }
            }
        }
    }
}

AUDIT_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Generate audit report",
    "description": "Generates audit reports with all system operations and user activities",
    "parameters": [
        {
            "name": "date_from",
            "in": "query",
            "type": "string",
            "format": "date"
        },
        {
            "name": "date_to",
            "in": "query",
            "type": "string",
            "format": "date"
        }
    ],
    "responses": {
        "200": {
            "description": "Audit report generated successfully",
            "schema": {"type": "object"}
        }
    }
}

DOWNLOAD_REPORT_SPEC = {
    "tags": ["Reports"],
    "summary": "Download report PDF",
    "description": "Download a generated report in PDF format",
    "parameters": [
        {
            "name": "report_id",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Report ID to download"
        }
    ],
    "produces": ["application/pdf"],
    "responses": {
        "200": {
            "description": "PDF report file",
            "schema": {
                "type": "file"
            }
        },
        "404": {
            "description": "Report not found"
        }
    }
}
# ============================================================================
# WELCOME KIT ENDPOINTS
# ============================================================================

WELCOME_KIT_SPEC = {
    "tags": ["Applications"],
    "summary": "Generate Nexus Bank Welcome Kit PDF",
    "description": """
    Generates a password-protected Welcome Kit PDF for customers
    after successful account opening.
    
    Includes:
    - Customer details
    - Account information
    - Debit card details
    - Internet banking details
    - Security advisory
    - MITC summary
    """,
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
                    "account_number",
                    "account_type",
                    "email",
                    "mobile"
                ],
                "properties": {
                    "application_id": {
                        "type": "string",
                        "example": "APP20260517082840"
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
                        "example": "Mumbai Main Branch"
                    },
                    "branch_ifsc": {
                        "type": "string",
                        "example": "NEXUS0001234"
                    },
                    "initial_balance": {
                        "type": "number",
                        "example": 10000
                    },
                    "debit_card_number": {
                        "type": "string",
                        "example": "4567123412341234"
                    },
                    "net_banking_user_id": {
                        "type": "string",
                        "example": "MANALI123"
                    }
                }
            }
        }
    ],
    "responses": {
        "200": {
            "description": "Welcome Kit generated successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "example": "Welcome Kit generated successfully"
                    },
                    "application_id": {
                        "type": "string"
                    },
                    "account_number": {
                        "type": "string"
                    },
                    "download_url": {
                        "type": "string"
                    },
                    "generated_at": {
                        "type": "string",
                        "format": "date-time"
                    }
                }
            }
        },
        "400": {
            "description": "Invalid request"
        },
        "500": {
            "description": "Welcome Kit generation failed"
        }
    }
}
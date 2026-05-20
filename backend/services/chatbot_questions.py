"""
Chatbot Questions Database for Bank Account Opening System
Structured questions for the account opening flow
"""

CHATBOT_QUESTIONS = {
    "greeting": {
        "stage": 0,
        "category": "Initial Greeting & Account Selection",
        "questions": [
            {
                "id": "greeting_welcome",
                "text": "Welcome to Nexus Global Bank - Where Your Financial Dreams Begin! What type of account would you like to open today? Please select from the following: CASA Account, Loan Account, TD Account, or RD Account.",
                "type": "choice",
                "options": ["CASA Account", "Loan Account", "TD Account", "RD Account"],
                "required": True,
                "next_question": "greeting_individual"
            },
            {
                "id": "greeting_individual",
                "text": "Are you applying as an Individual customer?",
                "type": "yes_no",
                "required": True,
                "next_question": "greeting_existing_customer"
            },
            {
                "id": "greeting_existing_customer",
                "text": "Are you an existing customer with Nexus Global Bank? If yes, please provide your Customer Id.",
                "type": "text",
                "required": False,
                "next_question": "branch_selection"
            }
        ]
    },
    
    "branch_product": {
        "stage": 1,
        "category": "Step 1: Branch & Product Selection",
        "questions": [
            {
                "id": "branch_code",
                "text": "Please provide the Branch Code or Branch Name where you would like this account to be hosted (e.g., UTIBO0134 or Rajaram Road).",
                "type": "text",
                "required": True,
                "validation": "branch_code",
                "next_question": "currency_code"
            },
            {
                "id": "currency_code",
                "text": "What is your preferred currency code for this account? (e.g., INR).",
                "type": "text",
                "required": True,
                "validation": "currency_code",
                "next_question": "offer_code"
            },
            {
                "id": "offer_code",
                "text": "We currently have a 'SAVINGS OFFER' available. Would you like to apply the Offer Code (OFFERSAVIUTA001) to your application?",
                "type": "yes_no",
                "required": False,
                "next_question": "account_features"
            }
        ]
    },
    
    "features": {
        "stage": 2,
        "category": "Step 2: Features & Account Configuration",
        "questions": [
            {
                "id": "account_features",
                "text": "Which additional features would you like to activate for this account? You can select multiple: ATM/POS, Internet Banking, Cheque Book, Passbook, Sweep In, Mobile Banking, Sweep Out, Phone Banking, or Reverse Sweep-In.",
                "type": "multi_choice",
                "options": ["ATM/POS", "Internet Banking", "Cheque Book", "Passbook", "Sweep In", "Mobile Banking", "Sweep Out", "Phone Banking", "Reverse Sweep-In"],
                "required": True,
                "next_question": "interest_rate_ack"
            },
            {
                "id": "interest_rate_ack",
                "text": "For the interest rate application, do you acknowledge that the base interest rate is fixed at 3.5% with a monthly rate refresh frequency?",
                "type": "yes_no",
                "required": True,
                "next_question": "mode_of_operation"
            }
        ]
    },
    
    "relationship": {
        "stage": 3,
        "category": "Step 3: Relationship & Joint Holders",
        "questions": [
            {
                "id": "mode_of_operation",
                "text": "What will be the Mode of Operation for this account? (Options: SINGLE, JOINT OR FIRST, or ANYONE_OR_SURVIVOR).",
                "type": "choice",
                "options": ["SINGLE", "JOINT OR FIRST", "ANYONE_OR_SURVIVOR"],
                "required": True,
                "next_question": "co_applicant"
            },
            {
                "id": "co_applicant",
                "text": "Would you like to add a Co-Applicant/Affiliate to this account?",
                "type": "yes_no",
                "required": False,
                "conditional_next": {
                    "yes": "co_applicant_existing",
                    "no": "documents_section"
                }
            },
            {
                "id": "co_applicant_existing",
                "text": "Is the joint applicant an existing customer with the bank? (YES/NO).",
                "type": "yes_no",
                "required": True,
                "conditional_next": {
                    "yes": "co_applicant_id",
                    "no": "documents_section"
                }
            },
            {
                "id": "co_applicant_id",
                "text": "Please provide their Customer Id and Customer Name.",
                "type": "text",
                "required": True,
                "next_question": "co_applicant_role"
            },
            {
                "id": "co_applicant_role",
                "text": "What will be their Customer Role? (Options include: JOF or JOO).",
                "type": "choice",
                "options": ["JOF", "JOO"],
                "required": True,
                "next_question": "documents_section"
            }
        ]
    },
    
    "documents": {
        "stage": 4,
        "category": "Step 4: Associated Documents",
        "questions": [
            {
                "id": "document_type",
                "text": "Please upload your supporting documents. What Document Type are you providing? (e.g., Aadhar).",
                "type": "choice",
                "options": ["Aadhaar", "PAN", "Passport", "Driving License", "Other"],
                "required": True,
                "next_question": "document_category"
            },
            {
                "id": "document_category",
                "text": "What is the Document Category? (e.g., Id Proof).",
                "type": "choice",
                "options": ["Id Proof", "Address Proof", "Income Proof", "Bank Statement", "Other"],
                "required": True,
                "next_question": "document_upload"
            },
            {
                "id": "document_upload",
                "text": "Please upload the file. Supported file types are .ppt, .pdf, .jpg, .xls, .xlsx, .docx, .doc, .jpeg, .png, and .tiff. The maximum file upload size is 5 MB.",
                "type": "file",
                "accepted_formats": [".ppt", ".pdf", ".jpg", ".xls", ".xlsx", ".docx", ".doc", ".jpeg", ".png", ".tiff"],
                "max_size": 5242880,
                "required": True,
                "next_question": "basic_details"
            }
        ]
    },
    
    "basic_details": {
        "stage": 5,
        "category": "Step 5: Basic Details, Statements & Cheque Book",
        "questions": [
            {
                "id": "accommodation_type",
                "text": "Please confirm your Residential Address. What is your Accommodation Type? (e.g., Owned).",
                "type": "choice",
                "options": ["Owned", "Rented", "Leased", "Other"],
                "required": True,
                "next_question": "address_type"
            },
            {
                "id": "address_type",
                "text": "What is the Address Type? (e.g., HOME).",
                "type": "choice",
                "options": ["HOME", "OFFICE", "OTHER"],
                "required": True,
                "next_question": "full_address"
            },
            {
                "id": "full_address",
                "text": "Please provide your full address, including city, state, country, and postal code (e.g., Mumbai, Maharashtra, India - 400600).",
                "type": "text",
                "required": True,
                "next_question": "contact_details"
            },
            {
                "id": "contact_details",
                "text": "What is your Preferred Contact Number and Preferred Email ID?",
                "type": "text",
                "required": True,
                "next_question": "cheque_book_query"
            },
            {
                "id": "cheque_book_query",
                "text": "You have selected a PERSONALISED Cheque Book in English (EN). Would you like a standard book of 10 cheque leaves?",
                "type": "yes_no",
                "required": False,
                "conditional_next": {
                    "yes": "cheque_dispatch",
                    "no": "statement_facility"
                }
            },
            {
                "id": "cheque_dispatch",
                "text": "The cheque type is LOCAL. Should we dispatch it via COURIER to your HOME address (CUSTOMERADDR)?",
                "type": "yes_no",
                "required": False,
                "next_question": "statement_facility"
            },
            {
                "id": "statement_facility",
                "text": "How would you like your Account Statement Facility configured? (Options: Delivery At Branch, Post to Registered Customer Address, or Email).",
                "type": "choice",
                "options": ["Delivery At Branch", "Post to Registered Customer Address", "Email"],
                "required": True,
                "next_question": "transaction_limits"
            }
        ]
    },
    
    "transaction": {
        "stage": 6,
        "category": "Step 6: Transaction Limits & Internet Banking",
        "questions": [
            {
                "id": "internet_banking_rights",
                "text": "For Internet Banking Access, do you want to enable 'View', 'Perform', and 'Approve' rights for the primary and joint applicants?",
                "type": "yes_no",
                "required": True,
                "next_question": "transaction_limits_customize"
            },
            {
                "id": "transaction_limits_customize",
                "text": "Would you like to review and customize your Transaction Limits? By default, we set daily limits across different channels (BRANCH vs. INTERNET BANKING) and payment modes (IFT, NEFT, RTGS).",
                "type": "yes_no",
                "required": False,
                "conditional_next": {
                    "yes": "customize_limits",
                    "no": "nominee_section"
                }
            },
            {
                "id": "customize_limits",
                "text": "Please specify your preferred transaction limits for BRANCH, INTERNET BANKING, and payment modes (IFT, NEFT, RTGS) in your local currency.",
                "type": "text",
                "required": False,
                "next_question": "nominee_section"
            }
        ]
    },
    
    "nominee": {
        "stage": 7,
        "category": "Step 7: Nominee Details",
        "questions": [
            {
                "id": "add_nominee",
                "text": "Would you like to add a Nominee to this account?",
                "type": "yes_no",
                "required": False,
                "conditional_next": {
                    "yes": "nominee_name",
                    "no": "final_confirmation"
                }
            },
            {
                "id": "nominee_name",
                "text": "Is the Nominee with the bank? Please provide their First Name, Middle Name, and Last Name.",
                "type": "text",
                "required": True,
                "next_question": "nominee_dob"
            },
            {
                "id": "nominee_dob",
                "text": "What is the nominee's Gender and Date Of Birth (DD-MMM-YYYY)?",
                "type": "text",
                "required": True,
                "next_question": "nominee_relationship"
            },
            {
                "id": "nominee_relationship",
                "text": "What is their Relationship With Account Holder, and what Share Holding Percentage would you like to assign?",
                "type": "text",
                "required": True,
                "next_question": "nominee_address"
            },
            {
                "id": "nominee_address",
                "text": "Please provide the Nominee Address Details (Address line 1, Address line 2, Country, and Postal Code).",
                "type": "text",
                "required": True,
                "next_question": "final_confirmation"
            }
        ]
    },
    
    "confirmation": {
        "stage": 8,
        "category": "Final Confirmation",
        "questions": [
            {
                "id": "final_confirmation",
                "text": "Do you want perform this transaction and submit your application to open the account?",
                "type": "yes_no",
                "required": True,
                "next_question": None
            }
        ]
    }
}

# Question flow path
QUESTION_FLOW = [
    "greeting_welcome",
    "greeting_individual",
    "greeting_existing_customer",
    "branch_code",
    "currency_code",
    "offer_code",
    "account_features",
    "interest_rate_ack",
    "mode_of_operation",
    "co_applicant",
    "document_type",
    "document_category",
    "document_upload",
    "accommodation_type",
    "address_type",
    "full_address",
    "contact_details",
    "cheque_book_query",
    "cheque_dispatch",
    "statement_facility",
    "internet_banking_rights",
    "transaction_limits_customize",
    "add_nominee",
    "final_confirmation"
]

# Helper functions
def get_question(question_id):
    """Get a specific question by ID"""
    for stage in CHATBOT_QUESTIONS.values():
        for question in stage.get('questions', []):
            if question['id'] == question_id:
                return question
    return None

def get_questions_by_stage(stage_number):
    """Get all questions for a specific stage"""
    for stage_key, stage_data in CHATBOT_QUESTIONS.items():
        if stage_data['stage'] == stage_number:
            return stage_data['questions']
    return []

def get_all_questions():
    """Get all questions"""
    all_questions = []
    for stage in sorted(CHATBOT_QUESTIONS.values(), key=lambda x: x['stage']):
        all_questions.extend(stage['questions'])
    return all_questions

def get_next_question(current_question_id, answer=None):
    """Get the next question based on current question and answer"""
    question = get_question(current_question_id)
    if not question:
        return None
    
    # Check for conditional next question
    if 'conditional_next' in question and answer:
        answer_key = 'yes' if answer.lower() in ['yes', 'true', '1'] else 'no'
        next_id = question['conditional_next'].get(answer_key)
        return get_question(next_id) if next_id else None
    
    # Return the next question in sequence
    next_id = question.get('next_question')
    return get_question(next_id) if next_id else None

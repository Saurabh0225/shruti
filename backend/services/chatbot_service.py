"""
Chatbot Service
AI-powered customer service chatbot using transformers and NLP
"""

import logging
from typing import Dict, List, Tuple
from datetime import datetime
import json
from enum import Enum
import os

# Import chatbot questions
from services.chatbot_questions import (
    CHATBOT_QUESTIONS, 
    get_question, 
    get_questions_by_stage,
    get_next_question,
    get_all_questions
)

# NLP and AI Libraries
try:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    from transformers import pipeline
except ImportError:
    logging.warning("Transformers not installed, some features will be limited")

logger = logging.getLogger(__name__)

class ChatbotIntentType(Enum):
    """Chatbot intent types"""
    GREET = "greet"
    ACCOUNT_OPENING = "account_opening"
    KYC = "kyc"
    DOCUMENT_UPLOAD = "document_upload"
    STATUS_CHECK = "status_check"
    TROUBLESHOOT = "troubleshoot"
    FEEDBACK = "feedback"
    HUMAN_SUPPORT = "human_support"
    GOODBYE = "goodbye"
    UNKNOWN = "unknown"

class ChatbotService:
    """Handles AI chatbot interactions for Nexus Bank"""
    
    def __init__(self):
        self.intent_classifier = None
        self.conversation_history = {}
        self.session_questions = {}  # Track questions for each session
        self.kb_articles = self._load_knowledge_base()
        self.faq_database = self._initialize_faq()
        self._initialize_models()
    
    def get_initial_question(self, session_id: str) -> Dict:
        """Get the initial question for account opening flow"""
        if session_id not in self.session_questions:
            self.session_questions[session_id] = {
                'current_question_id': 'greeting_welcome',
                'completed_answers': {},
                'stage': 0
            }
        
        question_id = self.session_questions[session_id]['current_question_id']
        question = get_question(question_id)
        return question
    
    def get_next_question_for_session(self, session_id: str, answer: str = None) -> Dict:
        """Get the next question based on current answer"""
        if session_id not in self.session_questions:
            return self.get_initial_question(session_id)
        
        current_state = self.session_questions[session_id]
        current_question_id = current_state['current_question_id']
        current_question = get_question(current_question_id)
        
        # Store the answer
        if answer:
            current_state['completed_answers'][current_question_id] = answer
        
        # Get next question
        next_question = get_next_question(current_question_id, answer)
        
        if next_question:
            current_state['current_question_id'] = next_question['id']
            current_state['stage'] = next_question.get('stage', current_state['stage'])
        
        return next_question
    
    def get_questions_for_stage(self, stage_number: int) -> List[Dict]:
        """Get all questions for a specific stage"""
        return get_questions_by_stage(stage_number)
    
    def get_all_questions_list(self) -> List[Dict]:
        """Get all questions in the flow"""
        return get_all_questions()
    
    def get_session_progress(self, session_id: str) -> Dict:
        """Get the current session progress"""
        if session_id not in self.session_questions:
            return {'status': 'not_started'}
        
        session_state = self.session_questions[session_id]
        current_question = get_question(session_state['current_question_id'])
        
        return {
            'session_id': session_id,
            'current_question_id': session_state['current_question_id'],
            'stage': session_state['stage'],
            'completed_answers': session_state['completed_answers'],
            'current_question': current_question,
            'progress_percentage': (len(session_state['completed_answers']) / len(get_all_questions())) * 100
        }
    
    def reset_session(self, session_id: str):
        """Reset session to start over"""
        if session_id in self.session_questions:
            del self.session_questions[session_id]
    
    
    def _initialize_models(self):
        """Initialize NLP models"""
        try:
            # Load a lightweight model for intent classification
            self.intent_classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli"
            )
            logger.info("NLP models initialized successfully")
        except Exception as e:
            logger.warning(f"Could not load NLP models: {str(e)}")
            self.intent_classifier = None
    
    def chat(self, user_message: str, session_id: str, context: Dict = None) -> Dict:
        """Process user message and generate response"""
        try:
            logger.info(f"Processing message for session: {session_id}")
            
            response = {
                'session_id': session_id,
                'user_message': user_message,
                'bot_response': '',
                'intent': ChatbotIntentType.UNKNOWN.value,
                'confidence': 0.0,
                'timestamp': datetime.utcnow().isoformat(),
                'suggested_actions': [],
                'need_human_handoff': False
            }
            
            # Detect intent
            intent, confidence = self._detect_intent(user_message)
            response['intent'] = intent
            response['confidence'] = confidence
            
            # Generate response based on intent
            response['bot_response'] = self._generate_response(
                intent, user_message, context or {}
            )
            
            # Get suggested actions
            response['suggested_actions'] = self._get_suggested_actions(intent)
            
            # Check if human handoff needed
            if confidence < 0.3 or intent == ChatbotIntentType.UNKNOWN.value:
                response['need_human_handoff'] = True
                response['suggested_actions'].append('Connect to support agent')
            
            # Store conversation
            self._store_conversation(session_id, user_message, response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return {
                'session_id': session_id,
                'bot_response': 'Sorry, I encountered an error. Please try again or contact support.',
                'need_human_handoff': True,
                'error': str(e)
            }
    
    def _detect_intent(self, message: str) -> Tuple[str, float]:
        """Detect user intent from message"""
        try:
            message_lower = message.lower()
            
            # Define intent patterns
            intent_patterns = {
                ChatbotIntentType.GREET: [
                    'hello', 'hi', 'hey', 'good morning', 'good afternoon',
                    'good evening', 'greetings', 'welcome'
                ],
                ChatbotIntentType.ACCOUNT_OPENING: [
                    'open account', 'create account', 'new account', 'how to open',
                    'account opening', 'register', 'signup'
                ],
                ChatbotIntentType.KYC: [
                    'kyc', 'know your customer', 'verification', 'identity',
                    'verify', 'verification process', 'kyc requirements'
                ],
                ChatbotIntentType.DOCUMENT_UPLOAD: [
                    'upload document', 'submit document', 'document', 'attach',
                    'upload file', 'attachment'
                ],
                ChatbotIntentType.STATUS_CHECK: [
                    'status', 'check status', 'application status', 'where is',
                    'progress', 'how long', 'when'
                ],
                ChatbotIntentType.TROUBLESHOOT: [
                    'problem', 'error', 'issue', 'not working', 'fix', 'help',
                    'troubleshoot', 'doesn\'t work'
                ],
                ChatbotIntentType.FEEDBACK: [
                    'feedback', 'suggestion', 'complaint', 'rate', 'review',
                    'comment', 'opinion'
                ],
                ChatbotIntentType.HUMAN_SUPPORT: [
                    'speak to human', 'talk to person', 'customer service', 'support',
                    'representative', 'executive', 'agent', 'manager', 'supervisor'
                ],
                ChatbotIntentType.GOODBYE: [
                    'goodbye', 'bye', 'exit', 'quit', 'see you', 'take care',
                    'thank you'
                ]
            }
            
            # Check patterns
            best_intent = ChatbotIntentType.UNKNOWN.value
            best_confidence = 0.0
            
            for intent, patterns in intent_patterns.items():
                matches = sum(1 for pattern in patterns if pattern in message_lower)
                confidence = matches / len(patterns) if patterns else 0
                
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_intent = intent.value
            
            # Use transformer model if available
            if self.intent_classifier and best_confidence < 0.3:
                try:
                    intent_candidates = [e.value for e in ChatbotIntentType]
                    result = self.intent_classifier(message, intent_candidates)
                    best_intent = result['labels'][0]
                    best_confidence = result['scores'][0]
                except Exception as e:
                    logger.warning(f"Error with transformer model: {str(e)}")
            
            return best_intent, min(best_confidence, 1.0)
            
        except Exception as e:
            logger.error(f"Error detecting intent: {str(e)}")
            return ChatbotIntentType.UNKNOWN.value, 0.0
    
    def _generate_response(self, intent: str, message: str, context: Dict) -> str:
        """Generate response based on intent following Nexus Bank guidelines"""
        
        # Check if query is banking-related
        banking_topics = [
            'account', 'opening', 'kyc', 'document', 'nominee', 'deposit', 'loan', 
            'eligibility', 'application', 'status', 'service', 'banking', 'aadhar',
            'pan', 'photo', 'address', 'proof', 'verification', 'fees', 'charges',
            'branch', 'customer care', 'support', 'statement', 'cheque', 'netbanking',
            'atm', 'balance', 'bank account', 'account type', 'documents'
        ]
        
        message_lower = message.lower()
        is_banking_related = any(topic in message_lower for topic in banking_topics)
        advanced_prompt = self._get_advanced_prompt(message)
        if advanced_prompt:
            return advanced_prompt
        
        if intent == ChatbotIntentType.UNKNOWN.value or (not is_banking_related and intent == ChatbotIntentType.UNKNOWN.value):
            faq_answer = self._get_faq_answer(message)
            if faq_answer:
                return faq_answer
            knowledge_answer = self._search_knowledge_base(message)
            if knowledge_answer:
                return knowledge_answer
            return self._handle_unknown(message)
        
        responses = {
            ChatbotIntentType.GREET.value: self._handle_greet(),
            ChatbotIntentType.ACCOUNT_OPENING.value: self._handle_account_opening(),
            ChatbotIntentType.KYC.value: self._handle_kyc_info(),
            ChatbotIntentType.DOCUMENT_UPLOAD.value: self._handle_document_upload(),
            ChatbotIntentType.STATUS_CHECK.value: self._handle_status_check(context),
            ChatbotIntentType.TROUBLESHOOT.value: self._handle_troubleshoot(message),
            ChatbotIntentType.FEEDBACK.value: self._handle_feedback(),
            ChatbotIntentType.HUMAN_SUPPORT.value: self._handle_human_support(),
            ChatbotIntentType.GOODBYE.value: self._handle_goodbye()
        }
        
        if intent == ChatbotIntentType.UNKNOWN.value:
            faq_answer = self._get_faq_answer(message)
            if faq_answer:
                return faq_answer
            knowledge_answer = self._search_knowledge_base(message)
            if knowledge_answer:
                return knowledge_answer
        
        return responses.get(intent, self._handle_unknown(message))
    
    def _handle_greet(self) -> str:
        """Handle greeting"""
        return "Welcome to Nexus Bank. I’m your AI Banking Assistant. I’ll help you open your bank account securely in just a few minutes. Shall we begin?"
    
    def _handle_account_opening(self) -> str:
        """Handle account opening inquiry"""
        return """To open your Nexus Bank account, we will collect a few easy details:

• Personal information: full name, date of birth, gender, marital status, citizenship type.
• Contact verification: mobile number linked to Aadhaar, email, and optional WhatsApp alerts.
• Address verification: current residential address, communication address, and Aadhaar-based address retrieval if you want.
• Identity documents: PAN card, Aadhaar card, and optional e-KYC via OTP.
• Account preferences: choose your account type, card options, internet banking, and transaction limits.
• Security setup: create internet banking password, set your ATM PIN, and choose security questions.

I can also guide you through nominee details, initial deposit options, fraud checks, and final OTP verification. What would you like to do first?"""
    
    def _handle_kyc_info(self) -> str:
        """Handle KYC information"""
        return """For KYC verification with Nexus Bank, you typically need:

• Aadhaar card or equivalent identity proof
• PAN card
• Passport-size photo
• Address proof such as Aadhaar, utility bill, or passport

Upload clear scans or photos of your documents. If you need to know whether your document is acceptable, just ask me with its name and I’ll tell you."""
    
    def _handle_document_upload(self) -> str:
        """Handle document upload guidance"""
        return """To upload documents successfully:

• Use clear, well-lit images or PDFs.
• Accepted formats: PDF, JPG, PNG, TIFF.
• Maximum file size is generally 5 MB per document.
• Label each document with the correct type (PAN, Aadhaar, photo, signature, address proof).

If upload fails, I can help you troubleshoot the error message or suggest alternate formats."""
    
    def _handle_status_check(self, context: Dict) -> str:
        """Handle status check"""
        application_id = context.get('application_id')
        
        if not application_id:
            return "To check your application status, please provide your application ID. You can find this in your confirmation email, SMS, or your account dashboard."
        
        return (
            f"For application ID {application_id}, your application status is updated in the dashboard. "
            "If you haven’t received updates, please check the application tracker in your account or let me know if you want guidance on where to find it."
        )
    
    def _handle_troubleshoot(self, message: str) -> str:
        """Handle troubleshooting"""
        return """I’m sorry you’re facing an issue. Please tell me the exact error message or describe what happens when you try to proceed. "
If it’s about uploading documents, I can explain accepted file types and sizes. If it’s about application status, I can help you find the tracker in the dashboard."""
    
    def _handle_feedback(self) -> str:
        """Handle feedback"""
        return "Thank you for your feedback about Nexus Bank's services. We appreciate your input to help us improve. For detailed feedback or suggestions, please contact branch support or customer care."
    
    def _handle_human_support(self) -> str:
        """Handle request for human support"""
        return "I can connect you with a bank executive. Please contact branch support or customer care for confirmation and immediate assistance."
    
    def _handle_goodbye(self) -> str:
        """Handle goodbye"""
        return "Thank you for using Nexus Bank's services. If you need further assistance with account opening or banking queries, feel free to reach out. Have a great day!"
    
    def _handle_unknown(self, message: str) -> str:
        """Handle unknown intent"""
        advanced_prompt = self._get_advanced_prompt(message)
        if advanced_prompt:
            return advanced_prompt

        fallback = self._get_faq_answer(message)
        if fallback:
            return fallback

        knowledge_answer = self._search_knowledge_base(message)
        if knowledge_answer:
            return knowledge_answer

        return (
            "I’m Nexus Bank’s AI Assistant. I can help with account opening, KYC, document upload, status checks, nominee setup, deposits, loans, and service requests. "
            "Please ask a specific question like 'How do I upload PAN documents?', 'What are the KYC requirements?', or 'How can I check my application status?'. "
            "If you want, I can also guide you through the account opening steps."
        )

    def _get_advanced_prompt(self, message: str) -> str:
        """Return an advanced Nexus Bank assistant prompt for specific banking workflow hints."""
        query = message.lower()
        prompt_map = [
            (['full name', 'name exactly', 'aadhaar or pan'], 'Please enter your full name exactly as it appears on your Aadhaar or PAN card.'),
            (['date of birth', 'dob'], 'What is your date of birth?'),
            (['gender'], 'Please select your gender.'),
            (['marital status'], 'What is your marital status?'),
            (['indian citizen', 'nri'], 'Are you an Indian citizen or NRI?'),
            (['mobile number', 'mobile no', 'phone number'], 'Enter your mobile number linked with Aadhaar.'),
            (['email address', 'email'], 'Please provide your active email address for banking alerts and statements.'),
            (['whatsapp banking', 'whatsapp notifications'], 'Would you like to enable WhatsApp banking notifications?'),
            (['residential address', 'current residential address'], 'Please enter your current residential address.'),
            (['communication address different', 'different from your permanent address'], 'Is your communication address different from your permanent address?'),
            (['auto-fetch your address', 'aadhaar verification', 'aadhaar based address'], 'Would you like to auto-fetch your address using Aadhaar verification?'),
            (['pan card image', 'upload pan'], 'Please upload your PAN card image.'),
            (['aadhar card', 'aadhaar card'], 'Now upload the front side of your Aadhaar card.'),
            (['e-kyc', 'otp verification', 'otp'], 'Would you like to complete e-KYC using OTP verification?'),
            (['blur in your document', 'blurry', 'blur'], 'I detected blur in your document image. Please upload a clearer image.'),
            (['name on your pan and aadhaar', 'name mismatch'], 'The name on your PAN and Aadhaar does not match exactly. Would you like to continue for manual verification?'),
            (['face verification', 'look directly into the camera'], 'Please look directly into the camera for face verification.'),
            (['blink', 'liveness'], 'Blink your eyes slowly for liveness detection.'),
            (['smile slightly', 'live presence'], 'Please smile slightly to confirm live presence.'),
            (['failed verification attempts', 'retry verification'], 'Multiple failed verification attempts detected. Would you like to retry?'),
            (['device has been used', 'multiple account registrations'], 'This device has been used for multiple account registrations recently. Please confirm your identity.'),
            (['occupation'], 'What is your occupation?'),
            (['annual income range', 'income range'], 'Select your annual income range.'),
            (['salaried', 'self-employed', 'student', 'retired'], 'Are you salaried, self-employed, student, or retired?'),
            (['other banks', 'hold accounts in other banks'], 'Do you currently hold accounts in other banks?'),
            (['account type would you like', 'which type of account', 'choose account type'], 'Which type of account would you like to open?'),
            (['savings account', 'current account', 'salary account', 'student account', 'senior citizen account'], 'Choose between Savings Account, Current Account, Salary Account, Student Account, or Senior Citizen Account.'),
            (['debit card', 'receive a debit card'], 'Would you like to receive a debit card?'),
            (['international transactions', 'international transaction'], 'Do you want international transactions enabled?'),
            (['internet banking', 'mobile banking'], 'Would you like to activate internet banking and mobile banking?'),
            (['transaction limits', 'set transaction limits'], 'Would you like to set transaction limits now?'),
            (['password', 'internet banking password'], 'Create a strong internet banking password.'),
            (['atm pin', 'atm pin'], 'Set your 4-digit ATM PIN.'),
            (['security questions'], 'Choose your security questions.'),
            (['never share your otp', 'never share your pin'], 'Never share your OTP or ATM PIN with anyone, including bank employees.'),
            (['nominee', 'add a nominee'], 'Would you like to add a nominee to your account?'),
            (['nominee full name', 'nominee name'], 'Enter nominee full name.'),
            (['nominee relationship', 'relationship with you'], 'What is the nominee’s relationship with you?'),
            (['initial deposit', 'make an initial deposit'], 'Would you like to make an initial deposit now?'),
            (['payment method', 'upi', 'debit card', 'net banking'], 'Choose your preferred payment method: UPI, Debit Card, or Net Banking.'),
            (['zero-balance student account', 'student account'], 'Based on your profile, you may be eligible for a zero-balance student account. Would you like to know more?'),
            (['pre-approved credit card', 'credit card offer'], 'You qualify for a pre-approved credit card offer. Would you like to view the benefits?'),
            (['best account type', 'choose the best account type'], 'Would you like assistance choosing the best account type for your needs?'),
            (['opening this account on behalf', 'another individual'], 'Are you opening this account on behalf of another individual?'),
            (['denied banking services', 'denied banking'], 'Have you ever been denied banking services before?'),
            (['confirm that all submitted information is accurate', 'submitted information is accurate'], 'Please confirm that all submitted information is accurate.'),
            (['otp has been sent', 'enter the 6-digit otp', '6-digit otp'], 'An OTP has been sent to your registered mobile number. Please enter the 6-digit OTP to continue.'),
            (['identity has been successfully verified', 'identity verified'], 'Your identity has been successfully verified.'),
            (['congratulations', 'account has been created', 'account created successfully'], 'Congratulations! Your Nexus Bank account has been created successfully. You can now access your Account Number, Customer ID, IFSC Code, Virtual Debit Card, and download your welcome kit.')
        ]

        for keywords, prompt in prompt_map:
            if any(keyword in query for keyword in keywords):
                return prompt
        return None

    def _get_faq_answer(self, query: str) -> str:
        """Search FAQ database and return the best matching answer."""
        query_lower = query.lower()
        best_match = None
        best_score = 0

        for faq in self.faq_database:
            question_text = faq.get('question', '').lower()
            answer_text = faq.get('answer', '')
            score = 0
            for keyword in question_text.split():
                if keyword and keyword in query_lower:
                    score += 1
            if score > best_score:
                best_score = score
                best_match = answer_text

        if best_score >= 2:
            return best_match
        return None

    def _search_knowledge_base(self, query: str) -> str:
        """Search the internal knowledge base for a relevant article."""
        query_lower = query.lower()
        best_article = None
        best_score = 0

        for article in self.kb_articles:
            title = article.get('title', '').lower()
            content = article.get('content', '').lower()
            score = 0
            for term in query_lower.split():
                if term in title or term in content:
                    score += 1
            if score > best_score:
                best_score = score
                best_article = article

        if best_article and best_score >= 2:
            return f"{best_article['title']}: {best_article['content']}"
        return None

    def _get_suggested_actions(self, intent: str) -> List[str]:
        """Get suggested follow-up actions"""
        suggestions = {
            ChatbotIntentType.GREET.value: [
                'Start account opening',
                'Check account status',
                'Upload documents',
                'What documents are required?'
            ],
            ChatbotIntentType.ACCOUNT_OPENING.value: [
                'Begin application',
                'Learn more about account types',
                'Provide personal details',
                'Choose account type'
            ],
            ChatbotIntentType.KYC.value: [
                'Start KYC verification',
                'Upload identity document',
                'Check KYC status',
                'What KYC documents are needed?'
            ],
            ChatbotIntentType.DOCUMENT_UPLOAD.value: [
                'Upload now',
                'View accepted formats',
                'Check document checklist',
                'Fix upload issues'
            ],
            ChatbotIntentType.STATUS_CHECK.value: [
                'View application details',
                'Track application',
                'Download status report',
                'Where is my application?'
            ],
            ChatbotIntentType.HUMAN_SUPPORT.value: [
                'Contact support',
                'Speak to executive',
                'Get personalized help'
            ]
        }
        
        default_suggestions = [
            'How do I open an account?',
            'What documents are required?',
            'Upload documents',
            'Check application status',
            'Would you like help with KYC?'
        ]

        return suggestions.get(intent, default_suggestions)
    
    def _store_conversation(self, session_id: str, user_message: str, response: Dict):
        """Store conversation for analytics"""
        try:
            if session_id not in self.conversation_history:
                self.conversation_history[session_id] = []
            
            self.conversation_history[session_id].append({
                'timestamp': datetime.utcnow().isoformat(),
                'user_message': user_message,
                'bot_response': response['bot_response'],
                'intent': response['intent']
            })
        except Exception as e:
            logger.warning(f"Error storing conversation: {str(e)}")
    
    def _load_knowledge_base(self) -> List[Dict]:
        """Load knowledge base articles"""
        return [
            {
                'id': 1,
                'title': 'Account Opening Guide',
                'content': 'Choose an account type, provide your personal details, upload valid KYC documents, add nominee details, and submit your application for review. The process usually takes 2-3 business days after approval.'
            },
            {
                'id': 2,
                'title': 'KYC Requirements',
                'content': 'KYC verification requires identity proof such as Aadhaar, PAN, or passport, a passport-size photograph, and address proof such as Aadhaar, utility bill, or passport. Ensure all documents are clear and valid.'
            },
            {
                'id': 3,
                'title': 'Document Upload Help',
                'content': 'Upload documents in PDF, JPG, PNG, or TIFF format. Keep file size under 5 MB, label each document type correctly, and ensure the scan is legible to avoid rejection.'
            },
            {
                'id': 4,
                'title': 'Application Status Tracking',
                'content': 'You can track your application status from the dashboard or confirmation email. Keep your application ID handy and check for updates on KYC, document verification, and account activation.'
            },
            {
                'id': 5,
                'title': 'Nominee and Deposit Instructions',
                'content': 'Add nominee details during application. For deposits, provide the amount and account details clearly. Follow the prompts in the application form for welcome services and initial funding.'
            },
            {
                'id': 6,
                'title': 'Personal Information Collection',
                'content': 'We collect your full name, date of birth, gender, marital status, citizenship type, mobile number, email, and address details to complete your account opening securely.'
            },
            {
                'id': 7,
                'title': 'AI Banking Verification Prompts',
                'content': 'The assistant guides you through document uploads, Aadhaar/PAN verification, e-KYC OTP, face verification, and fraud detection questions to ensure a smooth and secure onboarding experience.'
            },
            {
                'id': 8,
                'title': 'Account Preference Setup',
                'content': 'Choose between Savings, Current, Salary, Student, or Senior Citizen account types. You can also enable debit card, international transactions, internet banking, mobile banking, and transaction limits.'
            }
        ]
    
    def _initialize_faq(self) -> List[Dict]:
        """Initialize FAQ database"""
        return [
            {
                'question': 'How long does account opening take?',
                'answer': 'Account opening typically completes in 2-3 business days after the submitted documents and KYC are verified.'
            },
            {
                'question': 'What documents do I need?',
                'answer': 'You need identity proof (Aadhaar, PAN, or passport), address proof, a passport photo, and signature proof. Make sure each document is clear and valid.'
            },
            {
                'question': 'Can I open account online?',
                'answer': 'Yes, you can complete the account opening process online by filling out the form, uploading documents, and submitting the application through the portal.'
            },
            {
                'question': 'What are the accepted document formats?',
                'answer': 'Accepted document formats include PDF, JPG, PNG, and TIFF. Each file should be readable and below the maximum size limit.'
            },
            {
                'question': 'How do I check my application status?',
                'answer': 'You can check your application status in the dashboard using your application ID, or from the confirmation message you received after submission.'
            },
            {
                'question': 'What is required for PAN and Aadhaar upload?',
                'answer': 'Upload a clear PAN card image and the front side of your Aadhaar card. If you want, you can complete e-KYC with OTP verification for faster processing.'
            },
            {
                'question': 'What should I do if my document image is blurry?',
                'answer': 'If your document image is blurry, please upload a clearer image so the verification system can read it accurately.'
            },
            {
                'question': 'How do I complete face verification?',
                'answer': 'For face verification, look directly into the camera, blink slowly for liveness detection, and smile slightly to confirm your live presence.'
            },
            {
                'question': 'What should I do if I am asked to confirm my identity?',
                'answer': 'If a device or registration check asks for identity confirmation, provide accurate details and follow the verification prompts to complete your application securely.'
            },
            {
                'question': 'What account types are available?',
                'answer': 'You can choose Savings, Current, Salary, Student, or Senior Citizen accounts. I can also help you decide which account type best matches your needs.'
            }
        ]
    
    def search_faq(self, query: str) -> List[Dict]:
        """Search FAQ for relevant answers"""
        results = []
        query_lower = query.lower()
        
        for faq in self.faq_database:
            if query_lower in faq['question'].lower() or query_lower in faq['answer'].lower():
                results.append(faq)
        
        return results


# Singleton instance
chatbot_service = ChatbotService()

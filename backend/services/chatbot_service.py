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
            'pan', 'photo', 'address', 'proof', 'verification'
        ]
        
        message_lower = message.lower()
        is_banking_related = any(topic in message_lower for topic in banking_topics)
        
        if not is_banking_related and intent == ChatbotIntentType.UNKNOWN.value:
            return "I'm Nexus Bank's AI Assistant, here to help with banking-related queries about account opening, KYC, documents, and related services. For other topics, please contact our customer care."
        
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
        
        return responses.get(intent, self._handle_unknown(message))
    
    def _handle_greet(self) -> str:
        """Handle greeting"""
        return "Hello! I'm Nexus Bank's AI Assistant. I'm here to help you with bank account opening and onboarding. How can I assist you today?"
    
    def _handle_account_opening(self) -> str:
        """Handle account opening inquiry"""
        return """To open a new account with Nexus Bank, follow these steps:

1. Select account type
2. Fill personal details
3. Upload KYC documents
4. Add nominee
5. Review and submit

Would you like me to guide you through any of these steps?"""
    
    def _handle_kyc_info(self) -> str:
        """Handle KYC information"""
        return """For KYC verification, you'll need to provide:

• Aadhaar card
• PAN card
• Passport-size photo
• Address proof

Please ensure all documents are clear and valid. For any questions about eligibility or specific requirements, please contact branch support or customer care for confirmation."""
    
    def _handle_document_upload(self) -> str:
        """Handle document upload guidance"""
        return """For document upload, please prepare:

• Aadhaar card
• PAN card
• Passport-size photo
• Address proof

Ensure documents are clear, readable, and in acceptable formats. For any issues with uploads or document acceptance, please contact branch support or customer care for confirmation."""
    
    def _handle_status_check(self, context: Dict) -> str:
        """Handle status check"""
        application_id = context.get('application_id')
        
        if not application_id:
            return "To check your application status, please provide your application ID. You can find this in your confirmation email or account dashboard."
        
        # In a real implementation, this would query the database
        # For now, return a generic response
        return f"For application ID {application_id}, please check your account dashboard for the latest status. If you need immediate assistance, please contact branch support or customer care for confirmation."
    
    def _handle_troubleshoot(self, message: str) -> str:
        """Handle troubleshooting"""
        return "I'm sorry you're experiencing issues. For technical problems or specific error messages, please contact branch support or customer care for confirmation and assistance. They can provide personalized help with your situation."
    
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
        return """I'm Nexus Bank's AI Assistant, here to help with banking-related queries about account opening, KYC, documents, nominee, deposits, loans, eligibility, application status, and service requests.

For other topics or if you need human assistance, I can connect you with a bank executive. Please contact branch support or customer care for confirmation."""
    
    def _get_suggested_actions(self, intent: str) -> List[str]:
        """Get suggested follow-up actions"""
        suggestions = {
            ChatbotIntentType.GREET.value: [
                'Start account opening',
                'Check account status',
                'Upload documents'
            ],
            ChatbotIntentType.ACCOUNT_OPENING.value: [
                'Begin application',
                'Learn more about account types',
                'View eligibility criteria'
            ],
            ChatbotIntentType.KYC.value: [
                'Start KYC verification',
                'Upload identity document',
                'Check KYC status'
            ],
            ChatbotIntentType.DOCUMENT_UPLOAD.value: [
                'Upload now',
                'View accepted formats',
                'Check document checklist'
            ],
            ChatbotIntentType.STATUS_CHECK.value: [
                'View application details',
                'Track application',
                'Download status report'
            ],
            ChatbotIntentType.HUMAN_SUPPORT.value: [
                'Contact support',
                'Speak to executive',
                'Get personalized help'
            ]
        }
        
        return suggestions.get(intent, [])
    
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
            {'id': 1, 'title': 'Account Opening Guide', 'content': 'Steps to open an account...'},
            {'id': 2, 'title': 'KYC Requirements', 'content': 'What documents are needed...'},
            {'id': 3, 'title': 'Document Upload Help', 'content': 'How to upload documents...'}
        ]
    
    def _initialize_faq(self) -> List[Dict]:
        """Initialize FAQ database"""
        return [
            {
                'question': 'How long does account opening take?',
                'answer': 'Usually 2-3 business days after approval.'
            },
            {
                'question': 'What documents do I need?',
                'answer': 'Identity proof, address proof, and PAN card are essential.'
            },
            {
                'question': 'Can I open account online?',
                'answer': 'Yes, the entire process can be completed online.'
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

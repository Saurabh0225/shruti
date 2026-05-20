"""
Core Banking System integration service.
Handles account creation, initial funding, fulfillment orchestration, and optional Java CBS service calls.
"""

import os
import json
import logging
from datetime import datetime
from decimal import Decimal
import requests

from models import db, Account, Transaction

logger = logging.getLogger(__name__)

CBS_BASE_URL = os.getenv('JAVA_CBS_SERVICE_URL', '').rstrip('/')


def _call_java_cbs(endpoint: str, payload: dict):
    """Call the Java CBS service if configured."""
    if not CBS_BASE_URL:
        logger.warning('JAVA_CBS_SERVICE_URL is not configured; falling back to local CBS simulation')
        return None

    url = f"{CBS_BASE_URL}{endpoint}"
    try:
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        logger.error(f"CBS service request failed for {url}: {str(exc)}")
        raise


class CBSServices:

    def open_account(self, application, nominee: dict = None, initial_deposit: float = 0, welcome_services: dict = None):
        nominee = nominee or {}
        welcome_services = welcome_services or {}
        account_type = json.loads(application.account_type or '{}')
        account_number = f"ACC{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{application.id}"

        payload = {
            'application_id': application.application_id,
            'customer': {
                'user_id': application.user_id,
                'email': application.user.email if application.user else None,
                'personal_info': application.personal_info or {}
            },
            'account_type': account_type,
            'nominee': nominee,
            'initial_deposit': float(initial_deposit),
            'welcome_services': welcome_services
        }

        cbs_response = None
        if CBS_BASE_URL:
            cbs_response = _call_java_cbs('/api/cbs/open-account', payload)

        account = Account(
            account_number=account_number,
            user_id=application.user_id,
            application_id=application.id,
            account_type=account_type.get('type') if isinstance(account_type, dict) else account_type,
            status='active',
            balance=Decimal('0.00'),
            currency=account_type.get('currency', 'INR') if isinstance(account_type, dict) else 'INR'
        )

        db.session.add(account)

        if initial_deposit and initial_deposit > 0:
            transaction = Transaction(
                transaction_id=f"TXN{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{application.id}",
                account_id=None,
                transaction_type='credit',
                amount=Decimal(str(initial_deposit)),
                currency=account.currency,
                description='Initial funding for account opening',
                reference_number=account.account_number,
                status='completed',
                fraud_checked=True,
                aml_checked=True,
                timestamp=datetime.utcnow()
            )
            db.session.add(transaction)
            db.session.flush()  # assign ID if needed
            transaction.account_id = account.id
            account.balance += Decimal(str(initial_deposit))

        application.status = 'approved'
        db.session.commit()

        result = {
            'account_number': account.account_number,
            'account_type': account.account_type,
            'status': account.status,
            'balance': float(account.balance),
            'currency': account.currency,
            'nominee': nominee,
            'cbs_response': cbs_response
        }
        return result

    def fund_account(self, account_number: str, amount: float):
        if amount <= 0:
            raise ValueError('Funding amount must be greater than zero')

        account = Account.query.filter_by(account_number=account_number).first()
        if not account:
            raise ValueError('Account not found')

        payload = {
            'account_number': account_number,
            'amount': float(amount)
        }
        cbs_response = None
        if CBS_BASE_URL:
            cbs_response = _call_java_cbs('/api/cbs/fund-account', payload)

        transaction = Transaction(
            transaction_id=f"TXN{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{account.id}",
            account_id=account.id,
            transaction_type='credit',
            amount=Decimal(str(amount)),
            currency=account.currency,
            description='Initial account funding',
            reference_number=account.account_number,
            status='completed',
            fraud_checked=True,
            aml_checked=True,
            timestamp=datetime.utcnow()
        )

        db.session.add(transaction)
        account.balance += Decimal(str(amount))
        db.session.commit()

        return {
            'account_number': account.account_number,
            'amount': float(amount),
            'new_balance': float(account.balance),
            'transaction_id': transaction.transaction_id,
            'cbs_response': cbs_response
        }

    def trigger_fulfillment(self, account_number: str, services: dict):
        account = Account.query.filter_by(account_number=account_number).first()
        if not account:
            raise ValueError('Account not found')

        payload = {
            'account_number': account_number,
            'services': services,
            'timestamp': datetime.utcnow().isoformat()
        }

        cbs_response = None
        if CBS_BASE_URL:
            cbs_response = _call_java_cbs('/api/cbs/fulfillment', payload)

        # Update account status if fulfillment actions are triggered
        account.status = 'fulfillment_pending'
        db.session.commit()

        return {
            'account_number': account_number,
            'services': services,
            'status': account.status,
            'cbs_response': cbs_response
        }


cbs_service = CBSServices()

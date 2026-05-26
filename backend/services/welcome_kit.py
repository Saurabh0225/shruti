from __future__ import annotations
import logging
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from models import db, WelcomeKit
from flask import current_app

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.pdfencrypt import StandardEncryption
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm

from reportlab.platypus import (
    HRFlowable,
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from reportlab.graphics.shapes import Drawing
from reportlab.graphics.barcode import qr

logger = logging.getLogger(__name__)

BANK_BLUE = colors.HexColor("#002B5B")
BANK_GOLD = colors.HexColor("#D4AF37")
LIGHT_GREY = colors.HexColor("#F5F5F5")
MID_GREY = colors.HexColor("#CCCCCC")
WHITE = colors.white


def _mask_card(card_number: Optional[str]):

    if not card_number:
        return "XXXX XXXX XXXX XXXX"

    digits = card_number.replace(" ", "").replace("-", "")

    return f"XXXX XXXX XXXX {digits[-4:]}"


def _generate_signed_url(file_path: str):

    token = uuid.uuid4().hex

    filename = Path(file_path).name

    return f"https://downloads.nexusbank.com/{token}/{filename}"


def _table_style():

    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BANK_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, MID_GREY),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [LIGHT_GREY, WHITE]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ])


class WelcomeKitService:

    def __init__(self):

        try:

            folder = current_app.config.get(
                'WELCOME_KIT_FOLDER',
                'uploads/welcome_kits'
            )

        except Exception:

            folder = 'uploads/welcome_kits'

        os.makedirs(folder, exist_ok=True)

    def _build_pdf(self, req, output_path):

        password = req.get(
            'date_of_birth'
        ).strftime("%d%m%Y")

        encrypt = StandardEncryption(
            userPassword=password,
            ownerPassword="NEXUS_BANK_ADMIN",
            canPrint=1,
            canModify=0,
            canCopy=0,
            canAnnotate=0,
        )

        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
            encrypt=encrypt,
        )

        styles = getSampleStyleSheet()

        style_h1 = ParagraphStyle(
            "H1",
            parent=styles["Heading1"],
            textColor=BANK_BLUE,
            fontSize=22,
        )

        style_h2 = ParagraphStyle(
            "H2",
            parent=styles["Heading2"],
            textColor=BANK_BLUE,
            fontSize=13,
        )

        style_body = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=9,
            leading=14,
        )

        style_footer = ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=7,
            textColor=colors.grey,
            alignment=TA_CENTER,
        )

        story = []

        # LOGO

        logo_path = "assets/nexus_bank_logo.png"

        if os.path.exists(logo_path):

            story.append(
                Image(
                    logo_path,
                    width=42 * mm,
                    height=16 * mm,
                )
            )

        story.append(Spacer(1, 5 * mm))

        # TITLE

        story.append(
            Paragraph(
                "NEXUS BANK",
                style_h1,
            )
        )

        story.append(
            HRFlowable(
                width="100%",
                thickness=2,
                color=BANK_GOLD,
            )
        )

        story.append(Spacer(1, 4 * mm))

        story.append(
            Paragraph(
                "<b>WELCOME KIT — Confidential Banking Document</b>",
                style_body,
            )
        )

        story.append(
            Paragraph(
                f"<b>Customer Name:</b> {req.get('customer_name')}",
                style_body,
            )
        )

        story.append(
            Paragraph(
                f"<b>Date of Issue:</b> "
                f"{datetime.utcnow().strftime('%d %B %Y')}",
                style_body,
            )
        )

        story.append(Spacer(1, 6 * mm))

        # CUSTOMER PHOTO + QR SIDE BY SIDE

        customer_photo = req.get("customer_photo")

        photo = ""
        qr_drawing = ""

        if customer_photo and os.path.exists(customer_photo):

            photo = Image(
                customer_photo,
                width=35 * mm,
                height=40 * mm,
            )

        qr_data = (
            f"Application ID: {req.get('application_id')}\n"
            f"Customer: {req.get('customer_name')}\n"
            f"Account: {req.get('account_number')}"
        )

        qr_code = qr.QrCodeWidget(qr_data)

        bounds = qr_code.getBounds()

        width = bounds[2] - bounds[0]
        height = bounds[3] - bounds[1]

        qr_drawing = Drawing(35 * mm, 35 * mm)
        qr_drawing.add(qr_code)

        photo_qr_table = Table(
            [[photo, qr_drawing]],
            colWidths=[70 * mm, 70 * mm]
        )

        story.append(photo_qr_table)

        story.append(Spacer(1, 8 * mm))

        # CUSTOMER DETAILS

        story.append(
            Paragraph(
                "1. Customer Details",
                style_h2,
            )
        )

        customer_data = [
            ["Field", "Details"],
            ["Full Name", req.get("customer_name")],
            ["Email Address", req.get("email")],
            ["Mobile Number", req.get("mobile")],
            ["Relationship Manager",
             req.get("relationship_manager", "N/A")],
        ]

        story.append(
            Table(
                customer_data,
                colWidths=[70 * mm, 90 * mm],
                style=_table_style(),
            )
        )

        story.append(Spacer(1, 7 * mm))

        # ACCOUNT DETAILS

        story.append(
            Paragraph(
                "2. Account Details",
                style_h2,
            )
        )

        account_data = [
            ["Field", "Details"],
            ["Account Number", req.get("account_number")],
            ["Account Type", req.get("account_type")],
            ["Branch Name", req.get("branch_name")],
            ["IFSC Code", req.get("branch_ifsc")],
            ["Date of Opening",
             datetime.utcnow().strftime("%d/%m/%Y")],
            ["Initial Balance",
             f"₹ {req.get('initial_balance', 0):,.2f}"],
        ]

        story.append(
            Table(
                account_data,
                colWidths=[70 * mm, 90 * mm],
                style=_table_style(),
            )
        )

        story.append(Spacer(1, 7 * mm))

        # DEBIT CARD

        story.append(
            Paragraph(
                "3. Debit Card Information",
                style_h2,
            )
        )

        card_data = [
            ["Field", "Details"],
            ["Card Number",
             _mask_card(req.get("debit_card_number"))],
            ["Card Type", "Visa / RuPay Debit Card"],
            ["Daily ATM Limit", "₹ 40,000"],
            ["Daily POS Limit", "₹ 1,00,000"],
        ]

        story.append(
            Table(
                card_data,
                colWidths=[70 * mm, 90 * mm],
                style=_table_style(),
            )
        )

        story.append(Spacer(1, 7 * mm))

        # INTERNET BANKING

        story.append(
            Paragraph(
                "4. Internet Banking",
                style_h2,
            )
        )

        net_data = [
            ["Field", "Details"],
            ["User ID", req.get("net_banking_user_id")],
            ["Login URL",
             "https://netbanking.nexusbank.com"],
            ["First Login", "OTP verification required"],
        ]

        story.append(
            Table(
                net_data,
                colWidths=[70 * mm, 90 * mm],
                style=_table_style(),
            )
        )

        story.append(Spacer(1, 8 * mm))

        # TERMS

        story.append(
            Paragraph(
                "5. Key Terms & Conditions (MITC)",
                style_h2,
            )
        )

        terms = """
        • Minimum Average Balance (MAB): ₹ 10,000.<br/>
        • Non-maintenance charges may apply.<br/>
        • Free ATM withdrawals available as per account type.<br/>
        • Dormant account status after 24 months inactivity.<br/>
        • Nomination facility is highly recommended.<br/>
        • Contact customer support for grievances.
        """

        story.append(
            Paragraph(
                terms,
                style_body,
            )
        )

        story.append(Spacer(1, 7 * mm))

        # SECURITY

        story.append(
            Paragraph(
                "6. Security Advisory",
                style_h2,
            )
        )

        story.append(
            Paragraph(
                "Never share your OTP, PIN, CVV, "
                "or internet banking password with anyone "
                "— including bank employees. "
                "Nexus Bank will never request "
                "confidential credentials over calls or emails.",
                style_body,
            )
        )

        story.append(Spacer(1, 10 * mm))

        # SIGNATURE

        story.append(
            Paragraph(
                "Authorized Signature",
                style_h2,
            )
        )

        signature_path = "assets/bank_signature.png"

        if os.path.exists(signature_path):

            story.append(
                Image(
                    signature_path,
                    width=45 * mm,
                    height=18 * mm,
                )
            )

        story.append(
            Paragraph(
                "<b>Nexus Global Bank</b><br/>"
                "Digitally Signed Document",
                style_body,
            )
        )

        story.append(Spacer(1, 8 * mm))

        # FOOTER

        story.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=MID_GREY,
            )
        )

        story.append(Spacer(1, 3 * mm))

        story.append(
            Paragraph(
                (
                    "This document is system-generated "
                    "and does not require physical signature. "
                    f"Confidential banking document. "
                    f"Kit Reference: {req.get('application_id')}<br/>"
                    f"Generated: "
                    f"{datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
                ),
                style_footer,
            )
        )

        doc.build(story)

    def generate(self, req):

        kit_ref = str(uuid.uuid4())

        filename = (
            f"welcome_kit_"
            f"{req.get('account_number')}_"
            f"{kit_ref[:8]}.pdf"
        )

        output_folder = current_app.config.get(
            'WELCOME_KIT_FOLDER',
            'uploads/welcome_kits'
        )

        output_path = os.path.join(
            output_folder,
            filename,
        )

        self._build_pdf(
            req,
            output_path,
        )

        download_url = _generate_signed_url(
            output_path,
        )

        expires_at = (
            datetime.utcnow() +
            timedelta(hours=24)
        )
        # SAVE WELCOME KIT TO DATABASE

        welcome_kit_record = WelcomeKit(
            application_id=req.get("application_id"),
            account_number=req.get("account_number"),
            kit_reference_id=kit_ref,
            file_path=output_path,
            download_url=download_url,
            email_sent=False,
            expires_at=expires_at
        )

        db.session.add(welcome_kit_record)
        db.session.commit()

        return {
            "application_id": req.get("application_id"),
            "account_number": req.get("account_number"),
            "kit_reference_id": kit_ref,
            "pdf_download_url": download_url,
            "file_path": output_path,
            "email_sent": False,
            "generated_at": datetime.utcnow().isoformat(),
            "expires_at": expires_at.isoformat(),
        }
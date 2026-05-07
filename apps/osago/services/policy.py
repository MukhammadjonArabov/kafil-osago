import logging
import qrcode
from io import BytesIO
from decimal import Decimal
from datetime import datetime, timedelta
from django.conf import settings
from django.core.files.base import ContentFile
from weasyprint import HTML, CSS
import tempfile
import os

logger = logging.getLogger(__name__)


class PolicyService:
    """OSAGO Policy service"""
    
    @staticmethod
    def generate_qr_code(policy_number: str) -> bytes:
        """Generate QR code for policy"""
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(policy_number)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            img_bytes = BytesIO()
            img.save(img_bytes, format='PNG')
            return img_bytes.getvalue()
        except Exception as e:
            logger.error(f"Failed to generate QR code: {e}")
            raise
    
    @staticmethod
    def generate_pdf(policy_data: dict) -> bytes:
        """
        Generate policy PDF using WeasyPrint
        
        Args:
            policy_data: Dictionary with policy information
            
        Returns:
            PDF file bytes
        """
        try:
            # Generate QR code
            qr_bytes = PolicyService.generate_qr_code(policy_data['policy_number'])
            qr_base64 = __import__('base64').b64encode(qr_bytes).decode()
            
            # HTML template
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <style>
                    * {{ margin: 0; padding: 0; }}
                    body {{ font-family: Arial, sans-serif; }}
                    .container {{ padding: 40px; }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .header h1 {{ font-size: 24px; color: #333; }}
                    .policy-number {{ font-size: 18px; font-weight: bold; color: #0066cc; }}
                    .section {{ margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; }}
                    .section-title {{ font-weight: bold; font-size: 14px; margin-bottom: 10px; color: #333; }}
                    .field {{ display: flex; justify-content: space-between; margin-bottom: 8px; }}
                    .field-label {{ font-weight: bold; }}
                    .field-value {{ text-align: right; }}
                    .qr-code {{ text-align: center; margin: 20px 0; }}
                    .qr-code img {{ width: 200px; height: 200px; }}
                    .footer {{ text-align: center; margin-top: 30px; font-size: 12px; color: #666; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>KAFIL-SUG'URTA OSAGO</h1>
                        <div class="policy-number">Policy: {policy_data.get('policy_number', 'N/A')}</div>
                    </div>
                    
                    <div class="section">
                        <div class="section-title">Policy Information</div>
                        <div class="field">
                            <span class="field-label">Policy Number:</span>
                            <span class="field-value">{policy_data.get('policy_number', 'N/A')}</span>
                        </div>
                        <div class="field">
                            <span class="field-label">Start Date:</span>
                            <span class="field-value">{policy_data.get('start_date', 'N/A')}</span>
                        </div>
                        <div class="field">
                            <span class="field-label">End Date:</span>
                            <span class="field-value">{policy_data.get('end_date', 'N/A')}</span>
                        </div>
                    </div>
                    
                    <div class="section">
                        <div class="section-title">Owner Information</div>
                        <div class="field">
                            <span class="field-label">Full Name:</span>
                            <span class="field-value">{policy_data.get('owner_name', 'N/A')}</span>
                        </div>
                        <div class="field">
                            <span class="field-label">Phone:</span>
                            <span class="field-value">{policy_data.get('owner_phone', 'N/A')}</span>
                        </div>
                    </div>
                    
                    <div class="section">
                        <div class="section-title">Vehicle Information</div>
                        <div class="field">
                            <span class="field-label">Government Number:</span>
                            <span class="field-value">{policy_data.get('gov_number', 'N/A')}</span>
                        </div>
                        <div class="field">
                            <span class="field-label">Tech Passport:</span>
                            <span class="field-value">{policy_data.get('tech_passport', 'N/A')}</span>
                        </div>
                    </div>
                    
                    <div class="section">
                        <div class="field">
                            <span class="field-label">Premium:</span>
                            <span class="field-value">{policy_data.get('premium', 0)} UZS</span>
                        </div>
                    </div>
                    
                    <div class="qr-code">
                        <img src="data:image/png;base64,{qr_base64}" alt="QR Code">
                    </div>
                    
                    <div class="footer">
                        <p>KAFIL-SUG'URTA © 2024 | This policy is officially issued by KAFIL-SUG'URTA</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Generate PDF
            html = HTML(string=html_content)
            pdf_bytes = html.write_pdf()
            logger.info(f"PDF generated for policy: {policy_data.get('policy_number')}")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Failed to generate PDF: {e}")
            raise

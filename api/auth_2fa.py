"""
2FA/MFA support for authentication
Uses TOTP (Time-based One-Time Password) via pyotp
"""
import pyotp
import qrcode
import io
import base64
from datetime import datetime, timedelta

try:
    from auth import get_jwt_identity, create_token
except ImportError:
    # Fallback if auth module not available
    def get_jwt_identity():
        return None
    
    def create_token(identity):
        return None


class TwoFactorAuth:
    """2FA Manager using TOTP"""
    
    @staticmethod
    def generate_secret():
        """Generate a new TOTP secret"""
        return pyotp.random_base32()
    
    @staticmethod
    def generate_qr_code(secret, username, issuer="AI Content OS"):
        """Generate QR code for Google Authenticator"""
        totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=username,
            issuer_name=issuer
        )
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(totp_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # Return as base64 for embedding in HTML
        img_base64 = base64.b64encode(buffer.read()).decode()
        return f"data:image/png;base64,{img_base64}"
    
    @staticmethod
    def verify_totp(secret, token):
        """Verify TOTP token"""
        totp = pyotp.TOTP(secret)
        return totp.verify(token, valid_window=1)  # Allow 1 time step tolerance
    
    @staticmethod
    def get_current_totp(secret):
        """Get current TOTP code (for testing)"""
        totp = pyotp.TOTP(secret)
        return totp.now()


def require_2fa(f):
    """Decorator to require 2FA for an endpoint"""
    from functools import wraps
    from flask import request, jsonify
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check if 2FA is enabled for user
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({"error": "Authentication required"}), 401
        
        # Check if 2FA token is provided
        totp_token = request.json.get("totp_token") if request.is_json else None
        if not totp_token:
            return jsonify({"error": "2FA token required"}), 401
        
        # Verify 2FA token (implementation depends on how secrets are stored)
        # This is a placeholder - actual implementation should fetch secret from DB
        # if verify_2fa_token(user_id, totp_token):
        #     return f(*args, **kwargs)
        # else:
        #     return jsonify({"error": "Invalid 2FA token"}), 401
        
        # For now, just pass through (2FA not fully implemented)
        return f(*args, **kwargs)
    
    return decorated_function

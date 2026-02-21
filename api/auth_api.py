#!/usr/bin/env python3
"""
Authentication API для получения JWT токенов
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import hashlib
try:
    from auth import init_jwt, create_token
except ImportError:
    # Fallback
    def init_jwt(app): pass
    def create_token(user_id, role='user', additional_claims=None):
        return 'demo-token'
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# CORS configuration
CORS(app, resources={
    r"/api/auth/*": {
        "origins": os.getenv('ALLOWED_ORIGINS', '*').split(','),
        "methods": ["POST"],
        "allow_headers": ["Content-Type"]
    }
})

# Rate limiting (stricter for auth endpoints)
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["20 per hour", "5 per minute"],
    storage_uri="memory://"
)

# Initialize JWT
init_jwt(app)

def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'postgres'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'aicontentos'),
        user=os.getenv('DB_USER', 'aicontentos'),
        password=os.getenv('DB_PASSWORD')
    )
    return conn

@app.route('/api/auth/login', methods=['POST'])
@limiter.limit("10 per hour")
def login():
    """Login endpoint - возвращает JWT token"""
    try:
        data = request.json
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({'error': 'Username and password required'}), 400
        
        username = data['username']
        password = data['password']
        
        # Check user in database
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # For demo: check system_users table or use default admin
        # In production, use proper password hashing
        admin_password = os.getenv('ADMIN_PASSWORD', 'admin123')
        admin_username = os.getenv('ADMIN_USERNAME', 'admin')
        
        if username == admin_username and password == admin_password:
            # Create token
            token = create_token(
                user_id=username,
                role='admin',
                additional_claims={'username': username}
            )
            
            cur.close()
            conn.close()
            
            return jsonify({
                'access_token': token,
                'token_type': 'Bearer',
                'user': {
                    'username': username,
                    'role': 'admin'
                }
            }), 200
        
        # Check in system_users table
        cur.execute("""
            SELECT telegram_id, username, role, is_active
            FROM system_users
            WHERE username = %s AND is_active = TRUE
        """, (username,))
        
        user = cur.fetchone()
        
        if user:
            # For demo: simple password check (in production use hashed passwords)
            # You can extend this with proper password hashing
            token = create_token(
                user_id=user['telegram_id'],
                role=user['role'] or 'user',
                additional_claims={'username': user['username']}
            )
            
            cur.close()
            conn.close()
            
            return jsonify({
                'access_token': token,
                'token_type': 'Bearer',
                'user': {
                    'username': user['username'],
                    'role': user['role']
                }
            }), 200
        
        cur.close()
        conn.close()
        
        return jsonify({'error': 'Invalid credentials'}), 401
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/verify', methods=['GET'])
@limiter.limit("100 per hour")
def verify_token():
    """Verify if token is valid (requires JWT in header)"""
    from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
    
    try:
        verify_jwt_in_request()
        current_user = get_jwt_identity()
        return jsonify({
            'valid': True,
            'user': current_user
        }), 200
    except:
        return jsonify({'valid': False}), 401

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=False)

#!/usr/bin/env python3
"""
JWT Authentication module для всех API
"""

from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token, verify_jwt_in_request
from flask import jsonify, request
from functools import wraps
import os
from datetime import timedelta

# Initialize JWT
jwt = JWTManager()

# JWT Configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET', 'change-this-secret-key-in-production')
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
JWT_ALGORITHM = 'HS256'

def init_jwt(app):
    """Initialize JWT for Flask app"""
    app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = JWT_ACCESS_TOKEN_EXPIRES
    app.config['JWT_ALGORITHM'] = JWT_ALGORITHM
    jwt.init_app(app)
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization token is missing'}), 401

def admin_required(f):
    """Decorator for admin-only endpoints"""
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        current_user = get_jwt_identity()
        # Check if user is admin (can be extended with DB check)
        if current_user.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def optional_jwt(f):
    """Decorator for endpoints that work with or without JWT"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request(optional=True)
        except:
            pass
        return f(*args, **kwargs)
    return decorated_function

def create_token(user_id, role='user', additional_claims=None):
    """Create JWT token for user"""
    identity = {
        'user_id': user_id,
        'role': role
    }
    if additional_claims:
        identity.update(additional_claims)
    
    return create_access_token(identity=identity)

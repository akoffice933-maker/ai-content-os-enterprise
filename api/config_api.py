#!/usr/bin/env python3
"""
Configuration API для управления источниками новостей и поисковыми запросами
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_jwt_extended import jwt_required, get_jwt_identity
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime
try:
    from auth import init_jwt, admin_required
except ImportError:
    def init_jwt(app): pass
    def admin_required(f): return f

app = Flask(__name__)

# CORS configuration
CORS(app, resources={
    r"/api/config/*": {
        "origins": os.getenv('ALLOWED_ORIGINS', '*').split(','),
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour", "30 per minute"],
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

# ============================================
# News Sources Management
# ============================================

@app.route('/api/config/sources', methods=['GET'])
@limiter.limit("60 per minute")
@jwt_required()
def get_sources():
    """Получить список источников новостей"""
    try:
        active_only = request.args.get('active_only', 'false').lower() == 'true'
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        query = "SELECT * FROM news_sources"
        if active_only:
            query += " WHERE is_active = TRUE"
        query += " ORDER BY priority DESC, name ASC"
        
        cur.execute(query)
        sources = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify([dict(row) for row in sources]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/sources', methods=['POST'])
@limiter.limit("20 per hour")
@admin_required
def create_source():
    """Создать новый источник новостей"""
    try:
        data = request.json
        
        required_fields = ['name', 'source_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            INSERT INTO news_sources (name, source_type, source_url, api_key, 
                                    api_endpoint, is_active, priority, update_interval, config)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
            RETURNING *
        """, (
            data['name'],
            data['source_type'],
            data.get('source_url'),
            data.get('api_key'),
            data.get('api_endpoint'),
            data.get('is_active', True),
            data.get('priority', 0),
            data.get('update_interval', 3600),
            data.get('config', {})
        ))
        
        source = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify(dict(source)), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/sources/<int:source_id>', methods=['PUT'])
@limiter.limit("30 per hour")
@admin_required
def update_source(source_id):
    """Обновить источник новостей"""
    try:
        data = request.json
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Build update query dynamically
        updates = []
        values = []
        
        allowed_fields = ['name', 'source_url', 'api_key', 'api_endpoint', 
                        'is_active', 'priority', 'update_interval', 'config']
        for field in allowed_fields:
            if field in data:
                if field == 'config':
                    updates.append(f"{field} = %s::jsonb")
                else:
                    updates.append(f"{field} = %s")
                values.append(data[field])
        
        if not updates:
            return jsonify({'error': 'No fields to update'}), 400
        
        values.append(source_id)
        query = f"""
            UPDATE news_sources 
            SET {', '.join(updates)}
            WHERE id = %s
            RETURNING *
        """
        
        cur.execute(query, values)
        source = cur.fetchone()
        
        if not source:
            cur.close()
            conn.close()
            return jsonify({'error': 'Source not found'}), 404
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify(dict(source)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/sources/<int:source_id>', methods=['DELETE'])
@limiter.limit("20 per hour")
@admin_required
def delete_source(source_id):
    """Удалить источник новостей"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM news_sources WHERE id = %s RETURNING id", (source_id,))
        deleted = cur.fetchone()
        
        if not deleted:
            cur.close()
            conn.close()
            return jsonify({'error': 'Source not found'}), 404
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'message': 'Source deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# Search Keywords Management
# ============================================

@app.route('/api/config/keywords', methods=['GET'])
def get_keywords():
    """Получить список ключевых слов"""
    try:
        active_only = request.args.get('active_only', 'false').lower() == 'true'
        category = request.args.get('category', None)
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        query = "SELECT * FROM search_keywords WHERE 1=1"
        params = []
        
        if active_only:
            query += " AND is_active = TRUE"
        if category:
            query += " AND category = %s"
            params.append(category)
        
        query += " ORDER BY priority DESC, keyword ASC"
        
        cur.execute(query, params)
        keywords = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify([dict(row) for row in keywords]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/keywords', methods=['POST'])
@limiter.limit("30 per hour")
@jwt_required()
def create_keyword():
    """Добавить ключевое слово"""
    try:
        data = request.json
        
        if 'keyword' not in data:
            return jsonify({'error': 'Missing required field: keyword'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            INSERT INTO search_keywords (keyword, category, language, is_active, priority, match_type)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
        """, (
            data['keyword'],
            data.get('category'),
            data.get('language', 'ru'),
            data.get('is_active', True),
            data.get('priority', 0),
            data.get('match_type', 'contains')
        ))
        
        keyword = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify(dict(keyword)), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/keywords/<int:keyword_id>', methods=['DELETE'])
def delete_keyword(keyword_id):
    """Удалить ключевое слово"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM search_keywords WHERE id = %s RETURNING id", (keyword_id,))
        deleted = cur.fetchone()
        
        if not deleted:
            cur.close()
            conn.close()
            return jsonify({'error': 'Keyword not found'}), 404
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'message': 'Keyword deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# Search Queries Management
# ============================================

@app.route('/api/config/queries', methods=['GET'])
def get_queries():
    """Получить список поисковых запросов"""
    try:
        active_only = request.args.get('active_only', 'false').lower() == 'true'
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        query = "SELECT * FROM search_queries WHERE 1=1"
        if active_only:
            query += " AND is_active = TRUE"
        query += " ORDER BY created_at DESC"
        
        cur.execute(query)
        queries = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify([dict(row) for row in queries]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/queries', methods=['POST'])
def create_query():
    """Создать поисковый запрос"""
    try:
        data = request.json
        
        required_fields = ['name', 'query_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            INSERT INTO search_queries (name, description, query_type, keywords, categories, 
                                      sources, language, date_from, date_to, min_relevance, 
                                      is_active, schedule_cron, created_by)
            VALUES (%s, %s, %s, %s::jsonb, %s::jsonb, %s::jsonb, %s, %s, %s, %s, %s, %s, %s)
            RETURNING *
        """, (
            data['name'],
            data.get('description'),
            data['query_type'],
            data.get('keywords', []),
            data.get('categories', []),
            data.get('sources', []),
            data.get('language', 'ru'),
            data.get('date_from'),
            data.get('date_to'),
            data.get('min_relevance', 0),
            data.get('is_active', True),
            data.get('schedule_cron'),
            data.get('created_by')
        ))
        
        query = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify(dict(query)), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# User Preferences
# ============================================

@app.route('/api/config/users/<user_id>/preferences', methods=['GET'])
def get_user_preferences(user_id):
    """Получить настройки пользователя"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("SELECT * FROM user_news_preferences WHERE user_id = %s", (user_id,))
        prefs = cur.fetchone()
        
        cur.close()
        conn.close()
        
        if not prefs:
            return jsonify({'error': 'Preferences not found'}), 404
        
        return jsonify(dict(prefs)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config/users/<user_id>/preferences', methods=['PUT'])
def update_user_preferences(user_id):
    """Обновить настройки пользователя"""
    try:
        data = request.json
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Check if exists
        cur.execute("SELECT id FROM user_news_preferences WHERE user_id = %s", (user_id,))
        exists = cur.fetchone()
        
        if exists:
            # Update
            cur.execute("""
                UPDATE user_news_preferences
                SET preferred_categories = %s::jsonb,
                    preferred_keywords = %s::jsonb,
                    excluded_keywords = %s::jsonb,
                    preferred_sources = %s::jsonb,
                    min_relevance_score = %s,
                    notification_enabled = %s,
                    digest_frequency = %s
                WHERE user_id = %s
                RETURNING *
            """, (
                data.get('preferred_categories', []),
                data.get('preferred_keywords', []),
                data.get('excluded_keywords', []),
                data.get('preferred_sources', []),
                data.get('min_relevance_score', 0),
                data.get('notification_enabled', True),
                data.get('digest_frequency', 'daily'),
                user_id
            ))
        else:
            # Insert
            cur.execute("""
                INSERT INTO user_news_preferences 
                (user_id, preferred_categories, preferred_keywords, excluded_keywords,
                 preferred_sources, min_relevance_score, notification_enabled, digest_frequency)
                VALUES (%s, %s::jsonb, %s::jsonb, %s::jsonb, %s::jsonb, %s, %s, %s)
                RETURNING *
            """, (
                user_id,
                data.get('preferred_categories', []),
                data.get('preferred_keywords', []),
                data.get('excluded_keywords', []),
                data.get('preferred_sources', []),
                data.get('min_relevance_score', 0),
                data.get('notification_enabled', True),
                data.get('digest_frequency', 'daily')
            ))
        
        prefs = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify(dict(prefs)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=False)

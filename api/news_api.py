#!/usr/bin/env python3
"""
News API Server для публикации новостей на сайт
Простой REST API сервер на Flask/FastAPI для получения новостей
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.utils import secure_filename
from flask_jwt_extended import jwt_required, get_jwt_identity
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime
import xml.etree.ElementTree as ET
from PIL import Image
import uuid
try:
    from auth import init_jwt, optional_jwt, admin_required
except ImportError:
    # Fallback if auth module not available
    def init_jwt(app): pass
    def optional_jwt(f): return f
    def admin_required(f): return f

app = Flask(__name__)

# CORS configuration
CORS(app, resources={
    r"/api/*": {
        "origins": os.getenv('ALLOWED_ORIGINS', '*').split(','),
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per hour", "50 per minute"],
    storage_uri="memory://"
)

# Initialize JWT
init_jwt(app)

# Configuration
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', '/app/uploads/images')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
WEBHOOK_URL = os.getenv('WEBHOOK_URL', 'https://your-domain.com')

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database connection
def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'postgres'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'aicontentos'),
        user=os.getenv('DB_USER', 'aicontentos'),
        password=os.getenv('DB_PASSWORD')
    )
    return conn

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def optimize_image(image_path, max_width=1920, quality=85):
    """Optimize image: resize if needed and compress"""
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = rgb_img
            
            # Resize if too large
            if img.width > max_width:
                ratio = max_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            
            # Save optimized
            if image_path.lower().endswith('.png'):
                img.save(image_path, 'PNG', optimize=True)
            else:
                img.save(image_path, 'JPEG', quality=quality, optimize=True)
            
            return img.size
    except Exception as e:
        print(f"Error optimizing image: {e}")
        return None

@app.route('/api/news', methods=['GET'])
@limiter.limit("100 per minute")
@optional_jwt
def get_news():
    """Получить список опубликованных новостей"""
    try:
        limit = request.args.get('limit', 20, type=int)
        offset = request.args.get('offset', 0, type=int)
        category = request.args.get('category', None)
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        query = """
            SELECT id, title, source, url, summary, category, 
                   published_at, views, image_url, image_generated
            FROM pending_news
            WHERE published_at IS NOT NULL
        """
        params = []
        
        if category:
            query += " AND category = %s"
            params.append(category)
        
        query += " ORDER BY published_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        cur.execute(query, params)
        news = cur.fetchall()
        
        # Get total count
        count_query = "SELECT COUNT(*) FROM pending_news WHERE published_at IS NOT NULL"
        if category:
            count_query += " AND category = %s"
            cur.execute(count_query, [category])
        else:
            cur.execute(count_query)
        total = cur.fetchone()['count']
        
        cur.close()
        conn.close()
        
        return jsonify({
            'data': [dict(row) for row in news],
            'total': total,
            'limit': limit,
            'offset': offset
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/<int:news_id>', methods=['GET'])
def get_news_item(news_id):
    """Получить конкретную новость"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT n.id, n.title, n.source, n.url, n.summary, n.category,
                   n.published_at, n.views, n.found_at, n.image_url, n.image_generated,
                   json_agg(
                       json_build_object(
                           'id', ni.id,
                           'url', ni.image_url,
                           'alt_text', ni.alt_text,
                           'width', ni.width,
                           'height', ni.height
                       )
                   ) FILTER (WHERE ni.id IS NOT NULL) as images
            FROM pending_news n
            LEFT JOIN news_images ni ON n.id = ni.news_id
            WHERE n.id = %s AND n.published_at IS NOT NULL
            GROUP BY n.id
        """, (news_id,))
        
        news = cur.fetchone()
        
        if not news:
            return jsonify({'error': 'News not found'}), 404
        
        # Increment views
        cur.execute("""
            UPDATE pending_news 
            SET views = views + 1 
            WHERE id = %s
        """, (news_id,))
        conn.commit()
        
        cur.close()
        conn.close()
        
        return jsonify(dict(news)), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/rss', methods=['GET'])
def get_rss_feed():
    """Генерация RSS feed"""
    try:
        limit = request.args.get('limit', 50, type=int)
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT id, title, summary, url, source, published_at
            FROM pending_news
            WHERE published_at IS NOT NULL
            ORDER BY published_at DESC
            LIMIT %s
        """, (limit,))
        
        news = cur.fetchall()
        cur.close()
        conn.close()
        
        # Generate RSS XML
        site_url = os.getenv('WEBHOOK_URL', 'https://your-domain.com')
        rss = ET.Element('rss', version='2.0')
        channel = ET.SubElement(rss, 'channel')
        
        ET.SubElement(channel, 'title').text = 'AI Content OS News'
        ET.SubElement(channel, 'link').text = site_url
        ET.SubElement(channel, 'description').text = 'Latest news from AI Content OS'
        ET.SubElement(channel, 'language').text = 'ru'
        ET.SubElement(channel, 'lastBuildDate').text = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        for item in news:
            item_elem = ET.SubElement(channel, 'item')
            ET.SubElement(item_elem, 'title').text = item['title']
            ET.SubElement(item_elem, 'link').text = item['url']
            ET.SubElement(item_elem, 'description').text = item['summary'] or ''
            ET.SubElement(item_elem, 'pubDate').text = item['published_at'].strftime('%a, %d %b %Y %H:%M:%S GMT')
            ET.SubElement(item_elem, 'source').text = item['source'] or 'Unknown'
            ET.SubElement(item_elem, 'guid').text = f"{site_url}/news/{item['id']}"
            if item.get('image_url'):
                ET.SubElement(item_elem, 'enclosure', {
                    'url': item['image_url'],
                    'type': 'image/jpeg'
                })
        
        return ET.tostring(rss, encoding='unicode', xml_declaration=True), 200, {'Content-Type': 'application/xml'}
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/categories', methods=['GET'])
def get_categories():
    """Получить список категорий"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT DISTINCT category, COUNT(*) as count
            FROM pending_news
            WHERE published_at IS NOT NULL
            GROUP BY category
            ORDER BY count DESC
        """)
        
        categories = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify([dict(row) for row in categories]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/<int:news_id>/image', methods=['POST'])
@limiter.limit("20 per hour")
@jwt_required()
def upload_news_image(news_id):
    """Загрузить изображение для новости"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Check news exists
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT id FROM pending_news WHERE id = %s", (news_id,))
        if not cur.fetchone():
            cur.close()
            conn.close()
            return jsonify({'error': 'News not found'}), 404
        
        # Generate unique filename
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{news_id}_{uuid.uuid4().hex[:8]}.{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save file
        file.save(filepath)
        
        # Optimize image
        size = optimize_image(filepath)
        
        # Get image dimensions
        with Image.open(filepath) as img:
            width, height = img.size
            file_size = os.path.getsize(filepath)
        
        # Generate URL
        image_url = f"{WEBHOOK_URL}/api/images/{filename}"
        
        # Save to database
        cur.execute("""
            INSERT INTO news_images (news_id, image_url, image_path, image_type, 
                                   image_size, width, height, source)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'manual')
            RETURNING id
        """, (news_id, image_url, filepath, ext, file_size, width, height))
        
        image_id = cur.fetchone()['id']
        
        # Update news table
        cur.execute("""
            UPDATE pending_news 
            SET image_url = %s, image_path = %s, image_source = 'manual'
            WHERE id = %s
        """, (image_url, filepath, news_id))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'id': image_id,
            'url': image_url,
            'width': width,
            'height': height,
            'size': file_size
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/news/<int:news_id>/images', methods=['GET'])
def get_news_images(news_id):
    """Получить все изображения для новости"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT id, image_url, image_type, width, height, alt_text, 
                   source, generated_by, created_at
            FROM news_images
            WHERE news_id = %s
            ORDER BY created_at DESC
        """, (news_id,))
        
        images = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify([dict(row) for row in images]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/images/<filename>', methods=['GET'])
def serve_image(filename):
    """Отдать изображение"""
    try:
        return send_from_directory(UPLOAD_FOLDER, filename)
    except Exception as e:
        return jsonify({'error': 'Image not found'}), 404

@app.route('/api/news/<int:news_id>/generate-image', methods=['POST'])
@limiter.limit("10 per hour")
@jwt_required()
def generate_news_image(news_id):
    """Запрос на генерацию изображения через AI (workflow trigger)"""
    try:
        # This endpoint triggers n8n workflow for AI image generation
        # The actual generation happens in n8n workflow
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("SELECT id, title, summary FROM pending_news WHERE id = %s", (news_id,))
        news = cur.fetchone()
        
        if not news:
            cur.close()
            conn.close()
            return jsonify({'error': 'News not found'}), 404
        
        # Mark as requested (workflow will handle actual generation)
        cur.execute("""
            UPDATE pending_news 
            SET image_generated = TRUE, image_source = 'ai_generated'
            WHERE id = %s
        """, (news_id,))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'message': 'Image generation requested',
            'news_id': news_id,
            'prompt_suggestion': f"{news['title']}. {news['summary'] or ''}"
        }), 202
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)

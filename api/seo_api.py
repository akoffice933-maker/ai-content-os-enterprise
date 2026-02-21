#!/usr/bin/env python3
"""
SEO and Uniqueness API для проверки уникальности и SEO-анализа контента
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_jwt_extended import jwt_required
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import re
from collections import Counter
from datetime import datetime
import hashlib
try:
    from auth import init_jwt, optional_jwt
except ImportError:
    def init_jwt(app): pass
    def optional_jwt(f): return f

app = Flask(__name__)

# CORS configuration
CORS(app, resources={
    r"/api/seo/*": {
        "origins": os.getenv('ALLOWED_ORIGINS', '*').split(','),
        "methods": ["GET", "POST"],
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

def extract_words(text):
    """Извлечь слова из текста"""
    if not text:
        return []
    # Удаляем знаки препинания, оставляем только буквы и цифры
    text = re.sub(r'[^\w\s]', ' ', text.lower())
    words = text.split()
    # Убираем слова короче 3 символов (стоп-слова можно добавить отдельно)
    return [w for w in words if len(w) >= 3]

def calculate_uniqueness(text, other_texts):
    """Вычислить уникальность текста относительно других"""
    if not text or not other_texts:
        return 100.0
    
    text_words = set(extract_words(text))
    if not text_words:
        return 100.0
    
    max_similarity = 0.0
    
    for other_text in other_texts:
        if not other_text:
            continue
        other_words = set(extract_words(other_text))
        if not other_words:
            continue
        
        # Jaccard similarity
        intersection = len(text_words & other_words)
        union = len(text_words | other_words)
        similarity = intersection / union if union > 0 else 0
        max_similarity = max(max_similarity, similarity)
    
    uniqueness = (1 - max_similarity) * 100
    return round(uniqueness, 2)

def calculate_keyword_density(text, keywords=None):
    """Вычислить плотность ключевых слов"""
    if not text:
        return {}
    
    words = extract_words(text)
    total_words = len(words)
    
    if total_words == 0:
        return {}
    
    word_freq = Counter(words)
    density = {}
    
    if keywords:
        for keyword in keywords:
            keyword_lower = keyword.lower()
            keyword_words = extract_words(keyword)
            if len(keyword_words) == 1:
                # Single word keyword
                count = word_freq.get(keyword_lower, 0)
                density[keyword] = round((count / total_words) * 100, 2)
            else:
                # Phrase keyword
                phrase_count = text.lower().count(keyword_lower)
                density[keyword] = round((phrase_count / total_words) * 100, 2)
    else:
        # Top 10 most frequent words
        top_words = word_freq.most_common(10)
        for word, count in top_words:
            density[word] = round((count / total_words) * 100, 2)
    
    return density

def calculate_readability(text):
    """Простой расчет читаемости (Flesch Reading Ease упрощенный)"""
    if not text:
        return 0
    
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        return 0
    
    words = extract_words(text)
    total_words = len(words)
    total_sentences = len(sentences)
    
    if total_sentences == 0 or total_words == 0:
        return 0
    
    # Упрощенная формула читаемости
    avg_sentence_length = total_words / total_sentences
    avg_word_length = sum(len(w) for w in words) / total_words if words else 0
    
    # Чем короче предложения и слова, тем выше читаемость
    readability = 100 - (avg_sentence_length * 1.5) - (avg_word_length * 2)
    readability = max(0, min(100, readability))
    
    return round(readability, 2)

def calculate_seo_score(metrics):
    """Вычислить общий SEO score"""
    score = 0
    
    # Word count (optimal: 300-1000 words)
    word_count = metrics.get('word_count', 0)
    if 300 <= word_count <= 1000:
        score += 20
    elif 200 <= word_count < 300 or 1000 < word_count <= 1500:
        score += 15
    elif word_count > 0:
        score += 10
    
    # Title length (optimal: 50-60 chars)
    title_len = metrics.get('meta_title_length', 0)
    if 50 <= title_len <= 60:
        score += 15
    elif 40 <= title_len < 50 or 60 < title_len <= 70:
        score += 10
    elif title_len > 0:
        score += 5
    
    # Description length (optimal: 120-160 chars)
    desc_len = metrics.get('meta_description_length', 0)
    if 120 <= desc_len <= 160:
        score += 15
    elif 100 <= desc_len < 120 or 160 < desc_len <= 180:
        score += 10
    elif desc_len > 0:
        score += 5
    
    # H1 count (should be 1)
    h1_count = metrics.get('h1_count', 0)
    if h1_count == 1:
        score += 15
    elif h1_count > 1:
        score += 5
    
    # Images (should have at least 1)
    image_count = metrics.get('image_count', 0)
    if image_count >= 1:
        score += 10
    
    # Readability
    readability = metrics.get('readability_score', 0)
    if readability >= 60:
        score += 15
    elif readability >= 40:
        score += 10
    else:
        score += 5
    
    # Uniqueness (from separate check)
    uniqueness = metrics.get('uniqueness_score', 100)
    if uniqueness >= 90:
        score += 10
    elif uniqueness >= 70:
        score += 7
    else:
        score += 3
    
    return min(100, score)

@app.route('/api/seo/check/<int:news_id>', methods=['POST'])
@limiter.limit("50 per hour")
@jwt_required()
def check_seo_and_uniqueness(news_id):
    """Проверить SEO и уникальность статьи"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get news article
        cur.execute("""
            SELECT id, title, summary, url, category
            FROM pending_news
            WHERE id = %s
        """, (news_id,))
        
        news = cur.fetchone()
        if not news:
            cur.close()
            conn.close()
            return jsonify({'error': 'News not found'}), 404
        
        # Get other articles for uniqueness comparison
        cur.execute("""
            SELECT summary, title
            FROM pending_news
            WHERE id != %s AND summary IS NOT NULL
            ORDER BY found_at DESC
            LIMIT 100
        """, (news_id,))
        
        other_articles = cur.fetchall()
        other_texts = [a['summary'] or '' for a in other_articles]
        
        # Combine title and summary for uniqueness check
        full_text = f"{news['title']} {news['summary'] or ''}"
        
        # Calculate uniqueness
        uniqueness_score = calculate_uniqueness(full_text, other_texts)
        
        # Calculate SEO metrics
        summary = news['summary'] or ''
        title = news['title'] or ''
        
        word_count = len(extract_words(summary))
        char_count = len(summary)
        keyword_density = calculate_keyword_density(summary)
        readability = calculate_readability(summary)
        
        # Count headings (simplified - would need HTML parsing for real content)
        h1_count = title.count('\n') + 1  # Simplified
        h2_count = summary.count('\n')  # Simplified
        
        # Check for images (from news_images table)
        cur.execute("SELECT COUNT(*) as count FROM news_images WHERE news_id = %s", (news_id,))
        image_result = cur.fetchone()
        image_count = image_result['count'] if image_result else 0
        
        seo_metrics = {
            'word_count': word_count,
            'character_count': char_count,
            'keyword_density': keyword_density,
            'readability_score': readability,
            'meta_title_length': len(title),
            'meta_description_length': len(summary[:160]),  # First 160 chars
            'h1_count': h1_count,
            'h2_count': h2_count,
            'image_count': image_count,
            'uniqueness_score': uniqueness_score
        }
        
        seo_score = calculate_seo_score(seo_metrics)
        seo_metrics['seo_score'] = seo_score
        
        # Save uniqueness metrics
        cur.execute("""
            INSERT INTO content_uniqueness (news_id, uniqueness_score, checked_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (news_id) 
            DO UPDATE SET 
                uniqueness_score = EXCLUDED.uniqueness_score,
                checked_at = EXCLUDED.checked_at,
                updated_at = NOW()
        """, (news_id, uniqueness_score))
        
        # Save SEO metrics
        cur.execute("""
            INSERT INTO seo_metrics (
                news_id, word_count, character_count, keyword_density,
                readability_score, meta_title_length, meta_description_length,
                h1_count, h2_count, image_count, seo_score, checked_at
            )
            VALUES (%s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s, %s, %s, NOW())
            ON CONFLICT (news_id)
            DO UPDATE SET
                word_count = EXCLUDED.word_count,
                character_count = EXCLUDED.character_count,
                keyword_density = EXCLUDED.keyword_density,
                readability_score = EXCLUDED.readability_score,
                meta_title_length = EXCLUDED.meta_title_length,
                meta_description_length = EXCLUDED.meta_description_length,
                h1_count = EXCLUDED.h1_count,
                h2_count = EXCLUDED.h2_count,
                image_count = EXCLUDED.image_count,
                seo_score = EXCLUDED.seo_score,
                checked_at = EXCLUDED.checked_at,
                updated_at = NOW()
        """, (
            news_id, seo_metrics['word_count'], seo_metrics['character_count'],
            seo_metrics['keyword_density'], seo_metrics['readability_score'],
            seo_metrics['meta_title_length'], seo_metrics['meta_description_length'],
            seo_metrics['h1_count'], seo_metrics['h2_count'],
            seo_metrics['image_count'], seo_metrics['seo_score']
        ))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'news_id': news_id,
            'uniqueness_score': uniqueness_score,
            'seo_metrics': seo_metrics,
            'recommendations': generate_recommendations(seo_metrics, uniqueness_score)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/seo/news/<int:news_id>', methods=['GET'])
def get_seo_metrics(news_id):
    """Получить SEO метрики статьи"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get uniqueness
        cur.execute("SELECT * FROM content_uniqueness WHERE news_id = %s", (news_id,))
        uniqueness = cur.fetchone()
        
        # Get SEO metrics
        cur.execute("SELECT * FROM seo_metrics WHERE news_id = %s", (news_id,))
        seo = cur.fetchone()
        
        cur.close()
        conn.close()
        
        if not uniqueness and not seo:
            return jsonify({'error': 'Metrics not found'}), 404
        
        result = {}
        if uniqueness:
            result['uniqueness'] = dict(uniqueness)
        if seo:
            result['seo'] = dict(seo)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/seo/duplicates/<int:news_id>', methods=['GET'])
def check_duplicates(news_id):
    """Проверить дубликаты статьи"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get article
        cur.execute("SELECT title, summary FROM pending_news WHERE id = %s", (news_id,))
        article = cur.fetchone()
        
        if not article:
            cur.close()
            conn.close()
            return jsonify({'error': 'News not found'}), 404
        
        full_text = f"{article['title']} {article['summary'] or ''}"
        article_words = set(extract_words(full_text))
        
        # Find similar articles
        cur.execute("""
            SELECT id, title, summary, url
            FROM pending_news
            WHERE id != %s AND summary IS NOT NULL
        """, (news_id,))
        
        similar_articles = []
        for other in cur.fetchall():
            other_text = f"{other['title']} {other['summary'] or ''}"
            other_words = set(extract_words(other_text))
            
            if not article_words or not other_words:
                continue
            
            intersection = len(article_words & other_words)
            union = len(article_words | other_words)
            similarity = (intersection / union * 100) if union > 0 else 0
            
            if similarity > 30:  # Threshold for duplicates
                similar_articles.append({
                    'id': other['id'],
                    'title': other['title'],
                    'url': other['url'],
                    'similarity': round(similarity, 2)
                })
                
                # Save to duplicate_content table
                cur.execute("""
                    INSERT INTO duplicate_content (news_id, duplicate_of_id, similarity_percentage)
                    VALUES (%s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (news_id, other['id'], similarity))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'news_id': news_id,
            'duplicates': sorted(similar_articles, key=lambda x: x['similarity'], reverse=True)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_recommendations(metrics, uniqueness):
    """Генерировать рекомендации по улучшению SEO"""
    recommendations = []
    
    if uniqueness < 70:
        recommendations.append({
            'type': 'warning',
            'message': f'Низкая уникальность ({uniqueness}%). Рекомендуется переписать контент.'
        })
    
    word_count = metrics.get('word_count', 0)
    if word_count < 300:
        recommendations.append({
            'type': 'info',
            'message': f'Мало слов ({word_count}). Рекомендуется минимум 300 слов для SEO.'
        })
    elif word_count > 1500:
        recommendations.append({
            'type': 'info',
            'message': f'Много слов ({word_count}). Рассмотрите разбиение на несколько статей.'
        })
    
    title_len = metrics.get('meta_title_length', 0)
    if title_len < 50 or title_len > 60:
        recommendations.append({
            'type': 'warning',
            'message': f'Длина заголовка ({title_len} символов). Оптимально: 50-60 символов.'
        })
    
    readability = metrics.get('readability_score', 0)
    if readability < 50:
        recommendations.append({
            'type': 'warning',
            'message': f'Низкая читаемость ({readability}). Упростите текст.'
        })
    
    image_count = metrics.get('image_count', 0)
    if image_count == 0:
        recommendations.append({
            'type': 'info',
            'message': 'Добавьте изображения для улучшения SEO.'
        })
    
    return recommendations

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=False)

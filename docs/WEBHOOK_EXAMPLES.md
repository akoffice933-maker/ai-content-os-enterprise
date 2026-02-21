# 🔗 Примеры Webhook-интеграции

Реальные примеры интеграции для автоматической публикации новостей на ваш сайт.

## 📋 Содержание

1. [WordPress Webhook](#wordpress-webhook)
2. [React/Next.js Webhook](#reactnextjs-webhook)
3. [Generic Webhook Handler](#generic-webhook-handler)
4. [Тестирование Webhook](#тестирование-webhook)

---

## 🌐 WordPress Webhook

### Вариант 1: PHP Plugin

Создайте файл `wp-content/plugins/ai-content-os-webhook/webhook-handler.php`:

```php
<?php
/**
 * Plugin Name: AI Content OS Webhook Handler
 * Description: Автоматическая публикация новостей из AI Content OS
 * Version: 1.0.0
 */

// Security check
if (!defined('ABSPATH')) {
    exit;
}

// Register webhook endpoint
add_action('rest_api_init', function() {
    register_rest_route('ai-content-os/v1', '/webhook', [
        'methods' => 'POST',
        'callback' => 'aicontentos_handle_webhook',
        'permission_callback' => 'aicontentos_verify_webhook'
    ]);
});

function aicontentos_verify_webhook($request) {
    $api_key = $request->get_header('X-API-Key');
    $expected_key = get_option('aicontentos_api_key');
    
    if (!$expected_key) {
        return new WP_Error('no_key', 'API key not configured', ['status' => 500]);
    }
    
    return hash_equals($expected_key, $api_key);
}

function aicontentos_handle_webhook($request) {
    $data = $request->get_json_params();
    
    if (!$data || !isset($data['title'])) {
        return new WP_Error('invalid_data', 'Invalid request data', ['status' => 400]);
    }
    
    // Create WordPress post
    $post_data = [
        'post_title' => sanitize_text_field($data['title']),
        'post_content' => wp_kses_post($data['content'] ?? $data['summary'] ?? ''),
        'post_status' => 'publish',
        'post_type' => 'post',
        'post_author' => 1,
        'meta_input' => [
            'aicontentos_source' => sanitize_text_field($data['source'] ?? ''),
            'aicontentos_url' => esc_url_raw($data['source_url'] ?? ''),
            'aicontentos_news_id' => intval($data['news_id'] ?? 0)
        ]
    ];
    
    // Set category
    if (isset($data['category'])) {
        $category = get_category_by_slug(sanitize_title($data['category']));
        if ($category) {
            $post_data['post_category'] = [$category->term_id];
        }
    }
    
    $post_id = wp_insert_post($post_data);
    
    if (is_wp_error($post_id)) {
        return $post_id;
    }
    
    // Set featured image if provided
    if (isset($data['image_url'])) {
        aicontentos_set_featured_image($post_id, $data['image_url']);
    }
    
    return [
        'success' => true,
        'post_id' => $post_id,
        'url' => get_permalink($post_id)
    ];
}

function aicontentos_set_featured_image($post_id, $image_url) {
    require_once(ABSPATH . 'wp-admin/includes/media.php');
    require_once(ABSPATH . 'wp-admin/includes/file.php');
    require_once(ABSPATH . 'wp-admin/includes/image.php');
    
    $attachment_id = media_sideload_image($image_url, $post_id, null, 'id');
    
    if (!is_wp_error($attachment_id)) {
        set_post_thumbnail($post_id, $attachment_id);
    }
}

// Settings page
add_action('admin_menu', function() {
    add_options_page(
        'AI Content OS Settings',
        'AI Content OS',
        'manage_options',
        'aicontentos-settings',
        'aicontentos_settings_page'
    );
});

function aicontentos_settings_page() {
    if (isset($_POST['save_settings'])) {
        update_option('aicontentos_api_key', sanitize_text_field($_POST['api_key']));
        echo '<div class="notice notice-success"><p>Settings saved!</p></div>';
    }
    
    $api_key = get_option('aicontentos_api_key', '');
    $webhook_url = rest_url('ai-content-os/v1/webhook');
    
    ?>
    <div class="wrap">
        <h1>AI Content OS Settings</h1>
        <form method="post">
            <table class="form-table">
                <tr>
                    <th><label for="api_key">API Key</label></th>
                    <td>
                        <input type="text" id="api_key" name="api_key" value="<?php echo esc_attr($api_key); ?>" class="regular-text">
                        <p class="description">Секретный ключ для вебхука</p>
                    </td>
                </tr>
                <tr>
                    <th>Webhook URL</th>
                    <td>
                        <code><?php echo esc_html($webhook_url); ?></code>
                        <p class="description">Используйте этот URL в настройках AI Content OS</p>
                    </td>
                </tr>
            </table>
            <?php submit_button('Save Settings', 'primary', 'save_settings'); ?>
        </form>
    </div>
    <?php
}
```

### Настройка в n8n

В workflow `03_publish_to_website.json` укажите:

```json
{
  "url": "https://your-wordpress-site.com/wp-json/ai-content-os/v1/webhook",
  "headers": {
    "X-API-Key": "your-secret-api-key",
    "Content-Type": "application/json"
  },
  "body": {
    "title": "={{ $json.title }}",
    "content": "={{ $json.summary }}",
    "source": "={{ $json.source }}",
    "source_url": "={{ $json.url }}",
    "category": "={{ $json.category }}",
    "image_url": "={{ $json.image_url }}",
    "news_id": "={{ $json.id }}"
  }
}
```

---

## ⚛️ React/Next.js Webhook

### API Route (`pages/api/webhook/ai-content-os.js` или `app/api/webhook/ai-content-os/route.js`)

**Next.js Pages Router:**

```javascript
// pages/api/webhook/ai-content-os.js
export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  // Verify API key
  const apiKey = req.headers['x-api-key'];
  const expectedKey = process.env.AICONTENTOS_API_KEY;

  if (!apiKey || apiKey !== expectedKey) {
    return res.status(401).json({ error: 'Unauthorized' });
  }

  const { title, content, source, source_url, category, image_url, news_id } = req.body;

  if (!title) {
    return res.status(400).json({ error: 'Title is required' });
  }

  try {
    // Save to database (example with Prisma)
    const post = await prisma.post.create({
      data: {
        title,
        content: content || '',
        source,
        sourceUrl: source_url,
        category,
        imageUrl: image_url,
        externalId: news_id?.toString(),
        published: true,
        publishedAt: new Date()
      }
    });

    // Or use your CMS API
    // const response = await fetch('https://your-cms.com/api/posts', {
    //   method: 'POST',
    //   headers: { 'Authorization': `Bearer ${CMS_TOKEN}` },
    //   body: JSON.stringify({ title, content, ... })
    // });

    return res.status(200).json({
      success: true,
      post_id: post.id,
      url: `/news/${post.id}`
    });
  } catch (error) {
    console.error('Webhook error:', error);
    return res.status(500).json({ error: 'Internal server error' });
  }
}
```

**Next.js App Router:**

```javascript
// app/api/webhook/ai-content-os/route.js
import { NextResponse } from 'next/server';

export async function POST(request) {
  const apiKey = request.headers.get('x-api-key');
  const expectedKey = process.env.AICONTENTOS_API_KEY;

  if (!apiKey || apiKey !== expectedKey) {
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
  }

  const data = await request.json();
  const { title, content, source, source_url, category, image_url, news_id } = data;

  if (!title) {
    return NextResponse.json({ error: 'Title required' }, { status: 400 });
  }

  try {
    // Save to your database or CMS
    const post = await savePost({
      title,
      content: content || '',
      source,
      sourceUrl: source_url,
      category,
      imageUrl: image_url,
      externalId: news_id
    });

    return NextResponse.json({
      success: true,
      post_id: post.id,
      url: `/news/${post.id}`
    });
  } catch (error) {
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}
```

---

## 🔧 Generic Webhook Handler

### Python (Flask)

```python
from flask import Flask, request, jsonify
import hashlib
import hmac

app = Flask(__name__)
API_KEY = 'your-secret-api-key'

@app.route('/webhook/ai-content-os', methods=['POST'])
def handle_webhook():
    # Verify API key
    api_key = request.headers.get('X-API-Key')
    if not hmac.compare_digest(api_key, API_KEY):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    
    # Validate data
    if not data or 'title' not in data:
        return jsonify({'error': 'Invalid data'}), 400
    
    # Save to your database
    # Example with SQLAlchemy:
    # post = Post(
    #     title=data['title'],
    #     content=data.get('content', ''),
    #     source=data.get('source', ''),
    #     category=data.get('category', 'news')
    # )
    # db.session.add(post)
    # db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Post created'
    }), 200

if __name__ == '__main__':
    app.run(port=5000)
```

### Node.js (Express)

```javascript
const express = require('express');
const app = express();
app.use(express.json());

const API_KEY = process.env.AICONTENTOS_API_KEY || 'your-secret-api-key';

app.post('/webhook/ai-content-os', (req, res) => {
  // Verify API key
  const apiKey = req.headers['x-api-key'];
  if (apiKey !== API_KEY) {
    return res.status(401).json({ error: 'Unauthorized' });
  }

  const { title, content, source, source_url, category, image_url, news_id } = req.body;

  if (!title) {
    return res.status(400).json({ error: 'Title required' });
  }

  // Save to your database
  // Example with MongoDB:
  // const Post = require('./models/Post');
  // const post = new Post({
  //   title,
  //   content: content || '',
  //   source,
  //   sourceUrl: source_url,
  //   category,
  //   imageUrl: image_url,
  //   externalId: news_id
  // });
  // await post.save();

  res.json({
    success: true,
    message: 'Post created'
  });
});

app.listen(3000, () => {
  console.log('Webhook server running on port 3000');
});
```

---

## 🧪 Тестирование Webhook

### cURL тест

```bash
curl -X POST https://your-site.com/webhook/ai-content-os \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-api-key" \
  -d '{
    "title": "Test News Article",
    "content": "This is a test article from AI Content OS",
    "source": "AI Content OS",
    "source_url": "https://example.com/news/1",
    "category": "technology",
    "image_url": "https://example.com/image.jpg",
    "news_id": 123
  }'
```

### JavaScript тест

```javascript
async function testWebhook() {
  const response = await fetch('https://your-site.com/webhook/ai-content-os', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-API-Key': 'your-secret-api-key'
    },
    body: JSON.stringify({
      title: 'Test Article',
      content: 'Test content',
      source: 'AI Content OS',
      category: 'technology'
    })
  });
  
  const result = await response.json();
  console.log(result);
}
```

---

## 🔐 Безопасность

### Рекомендации:

1. **Используйте HTTPS** - обязательно для production
2. **API Key** - храните в переменных окружения
3. **Rate Limiting** - ограничьте количество запросов
4. **Валидация данных** - проверяйте все входящие данные
5. **Логирование** - логируйте все webhook запросы

### Пример с rate limiting (Express):

```javascript
const rateLimit = require('express-rate-limit');

const webhookLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100 // limit each IP to 100 requests per windowMs
});

app.post('/webhook/ai-content-os', webhookLimiter, (req, res) => {
  // ... handler code
});
```

---

## 📝 Настройка в n8n

### Workflow настройка:

1. Откройте workflow `03_publish_to_website.json` в n8n
2. Настройте HTTP Request node:
   - **URL**: `https://your-site.com/webhook/ai-content-os`
   - **Method**: POST
   - **Headers**:
     - `Content-Type`: `application/json`
     - `X-API-Key`: `{{ $env.WEBSITE_API_KEY }}`
   - **Body**:
     ```json
     {
       "title": "={{ $json.title }}",
       "content": "={{ $json.summary }}",
       "source": "={{ $json.source }}",
       "source_url": "={{ $json.url }}",
       "category": "={{ $json.category }}",
       "image_url": "={{ $json.image_url }}",
       "news_id": "={{ $json.id }}"
     }
     ```

3. Добавьте обработку ошибок:
   - Если статус != 200, логируйте ошибку
   - Отправляйте уведомление в Telegram

---

## 🚀 Production Deployment

### Environment Variables:

```bash
# WordPress
AICONTENTOS_API_KEY=your-secret-key-here

# Next.js/React
AICONTENTOS_API_KEY=your-secret-key-here
NEXT_PUBLIC_WEBHOOK_URL=https://your-site.com/api/webhook/ai-content-os

# Generic
AICONTENTOS_API_KEY=your-secret-key-here
```

### Nginx конфигурация (опционально):

```nginx
location /webhook/ai-content-os {
    limit_req zone=webhook_limit burst=10 nodelay;
    proxy_pass http://your-backend:3000/webhook/ai-content-os;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}
```

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX

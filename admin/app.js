// API Base URL
const API_BASE = window.location.origin;
const CONFIG_API = `${API_BASE}/api/config`;
const NEWS_API = `${API_BASE}/api/news`;
const AUTH_API = `${API_BASE}/api/auth`;

// Get auth token
function getAuthToken() {
    return localStorage.getItem('auth_token');
}

// Get auth headers
function getAuthHeaders() {
    const token = getAuthToken();
    return {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
    };
}

// Check authentication
function checkAuth() {
    const token = getAuthToken();
    if (!token) {
        window.location.href = '/admin/login.html';
        return false;
    }
    return true;
}

// Verify token
async function verifyToken() {
    const token = getAuthToken();
    if (!token) return false;
    
    try {
        const response = await fetch(`${AUTH_API}/verify`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        return response.ok;
    } catch {
        return false;
    }
}

// Logout
function logout() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
    window.location.href = '/admin/login.html';
}

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    if (!checkAuth()) return;
    
    // Verify token
    const isValid = await verifyToken();
    if (!isValid) {
        logout();
        return;
    }
    
    // Add logout button
    addLogoutButton();
    
    checkAPIStatus();
    setupTabs();
    loadAllData();
    
    // Auto-refresh every 30 seconds
    setInterval(loadAllData, 30000);
});

function addLogoutButton() {
    const header = document.querySelector('header');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    
    const userInfo = document.createElement('div');
    userInfo.style.cssText = 'display: flex; align-items: center; gap: 16px;';
    userInfo.innerHTML = `
        <span style="color: rgba(255,255,255,0.9);">${user.username || 'Admin'}</span>
        <button onclick="logout()" class="btn" style="background: rgba(255,255,255,0.2); color: white; border: 1px solid rgba(255,255,255,0.3);">Выйти</button>
    `;
    header.appendChild(userInfo);
}

// Check API Status
async function checkAPIStatus() {
    try {
        const response = await fetch(`${CONFIG_API}/sources?active_only=true`);
        const statusBadge = document.getElementById('apiStatus');
        if (response.ok) {
            statusBadge.textContent = 'Онлайн';
            statusBadge.className = 'status-badge online';
        } else {
            throw new Error('API недоступен');
        }
    } catch (error) {
        const statusBadge = document.getElementById('apiStatus');
        statusBadge.textContent = 'Офлайн';
        statusBadge.className = 'status-badge offline';
    }
}

// Tab Management
function setupTabs() {
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;
            
            // Remove active class from all
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked
            button.classList.add('active');
            document.getElementById(`${tabName}-tab`).classList.add('active');
            
            // Load data for active tab
            if (tabName === 'sources') loadSources();
            else if (tabName === 'keywords') loadKeywords();
            else if (tabName === 'queries') loadQueries();
            else if (tabName === 'news') loadNews();
            else if (tabName === 'stats') loadStats();
        });
    });
}

// Load All Data
function loadAllData() {
    loadSources();
    loadKeywords();
    loadQueries();
    loadStats();
}

// Sources Management
async function loadSources() {
    try {
        const response = await fetch(`${CONFIG_API}/sources`, {
            headers: getAuthHeaders()
        });
        
        if (response.status === 401) {
            logout();
            return;
        }
        
        const sources = await response.json();
        
        const container = document.getElementById('sourcesList');
        if (sources.length === 0) {
            container.innerHTML = '<div class="loading">Нет источников. Добавьте первый источник.</div>';
            return;
        }
        
        container.innerHTML = sources.map(source => `
            <div class="card">
                <div class="card-header">
                    <div>
                        <div class="card-title">${escapeHtml(source.name)}</div>
                        <span class="card-badge badge-${source.source_type}">${source.source_type.toUpperCase()}</span>
                        <span class="card-badge ${source.is_active ? 'badge-active' : 'badge-inactive'}">
                            ${source.is_active ? 'Активен' : 'Неактивен'}
                        </span>
                    </div>
                </div>
                <div class="card-info">URL: ${escapeHtml(source.source_url || 'N/A')}</div>
                <div class="card-info">Приоритет: ${source.priority}</div>
                <div class="card-info">Обновление: каждые ${source.update_interval}s</div>
                <div class="card-info">Запросов: ${source.fetch_count || 0}</div>
                <div class="card-actions">
                    <button class="btn ${source.is_active ? 'btn-secondary' : 'btn-success'}" 
                            onclick="toggleSource(${source.id}, ${!source.is_active})">
                        ${source.is_active ? 'Деактивировать' : 'Активировать'}
                    </button>
                    <button class="btn btn-danger" onclick="deleteSource(${source.id})">Удалить</button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        showError('Ошибка загрузки источников: ' + error.message);
    }
}

async function addSource(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    
    try {
        const response = await fetch(`${CONFIG_API}/sources`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({
                name: data.name,
                source_type: data.source_type,
                source_url: data.source_url,
                api_key: data.api_key || null,
                is_active: true,
                priority: parseInt(data.priority),
                update_interval: parseInt(data.update_interval)
            })
        });
        
        if (response.ok) {
            showSuccess('Источник добавлен!');
            closeModal('addSourceModal');
            event.target.reset();
            loadSources();
        } else {
            const error = await response.json();
            showError('Ошибка: ' + (error.error || 'Неизвестная ошибка'));
        }
    } catch (error) {
        showError('Ошибка: ' + error.message);
    }
}

async function toggleSource(id, isActive) {
    try {
        const response = await fetch(`${CONFIG_API}/sources/${id}`, {
            method: 'PUT',
            headers: getAuthHeaders(),
            body: JSON.stringify({ is_active: isActive })
        });
        
        if (response.ok) {
            showSuccess(`Источник ${isActive ? 'активирован' : 'деактивирован'}`);
            loadSources();
        }
    } catch (error) {
        showError('Ошибка: ' + error.message);
    }
}

async function deleteSource(id) {
    if (!confirm('Удалить источник?')) return;
    
    try {
        const response = await fetch(`${CONFIG_API}/sources/${id}`, {
            method: 'DELETE',
            headers: getAuthHeaders()
        });
        
        if (response.ok) {
            showSuccess('Источник удален');
            loadSources();
        }
    } catch (error) {
        showError('Ошибка: ' + error.message);
    }
}

// Keywords Management
async function loadKeywords() {
    try {
        const response = await fetch(`${CONFIG_API}/keywords`, {
            headers: getAuthHeaders()
        });
        
        if (response.status === 401) {
            logout();
            return;
        }
        
        const keywords = await response.json();
        
        const container = document.getElementById('keywordsList');
        if (keywords.length === 0) {
            container.innerHTML = '<div class="loading">Нет ключевых слов. Добавьте первое.</div>';
            return;
        }
        
        container.innerHTML = keywords.map(keyword => `
            <div class="card">
                <div class="card-header">
                    <div>
                        <div class="card-title">${escapeHtml(keyword.keyword)}</div>
                        <span class="card-badge ${keyword.is_active ? 'badge-active' : 'badge-inactive'}">
                            ${keyword.is_active ? 'Активно' : 'Неактивно'}
                        </span>
                    </div>
                </div>
                <div class="card-info">Категория: ${keyword.category || 'N/A'}</div>
                <div class="card-info">Язык: ${keyword.language || 'ru'}</div>
                <div class="card-info">Тип: ${keyword.match_type || 'contains'}</div>
                <div class="card-info">Приоритет: ${keyword.priority}</div>
                <div class="card-actions">
                    <button class="btn btn-danger" onclick="deleteKeyword(${keyword.id})">Удалить</button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        showError('Ошибка загрузки ключевых слов: ' + error.message);
    }
}

async function addKeyword(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    
    try {
        const response = await fetch(`${CONFIG_API}/keywords`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({
                keyword: data.keyword,
                category: data.category || null,
                language: data.language,
                match_type: data.match_type,
                priority: parseInt(data.priority)
            })
        });
        
        if (response.ok) {
            showSuccess('Ключевое слово добавлено!');
            closeModal('addKeywordModal');
            event.target.reset();
            loadKeywords();
        } else {
            const error = await response.json();
            showError('Ошибка: ' + (error.error || 'Неизвестная ошибка'));
        }
    } catch (error) {
        showError('Ошибка: ' + error.message);
    }
}

async function deleteKeyword(id) {
    if (!confirm('Удалить ключевое слово?')) return;
    
    try {
        const response = await fetch(`${CONFIG_API}/keywords/${id}`, {
            method: 'DELETE',
            headers: getAuthHeaders()
        });
        
        if (response.ok) {
            showSuccess('Ключевое слово удалено');
            loadKeywords();
        }
    } catch (error) {
        showError('Ошибка: ' + error.message);
    }
}

// Queries Management
async function loadQueries() {
    try {
        const response = await fetch(`${CONFIG_API}/queries`);
        const queries = await response.json();
        
        const container = document.getElementById('queriesList');
        if (queries.length === 0) {
            container.innerHTML = '<div class="loading">Нет поисковых запросов.</div>';
            return;
        }
        
        container.innerHTML = queries.map(query => `
            <div class="card">
                <div class="card-title">${escapeHtml(query.name)}</div>
                <div class="card-info">Тип: ${query.query_type}</div>
                <div class="card-info">Выполнений: ${query.execution_count || 0}</div>
                <div class="card-info">Расписание: ${query.schedule_cron || 'Нет'}</div>
            </div>
        `).join('');
    } catch (error) {
        showError('Ошибка загрузки запросов: ' + error.message);
    }
}

// News Management
async function loadNews() {
    const filter = document.getElementById('newsFilter')?.value || 'all';
    
    try {
        const response = await fetch(`${NEWS_API}?limit=50`);
        const result = await response.json();
        const news = result.data || [];
        
        const container = document.getElementById('newsList');
        if (news.length === 0) {
            container.innerHTML = '<div class="loading">Нет новостей.</div>';
            return;
        }
        
        container.innerHTML = news.map(item => `
            <div class="news-item">
                ${item.image_url ? `<img src="${item.image_url}" alt="" class="news-item-image">` : ''}
                <div class="news-item-content">
                    <div class="news-item-title">${escapeHtml(item.title)}</div>
                    <div class="news-item-summary">${escapeHtml(item.summary || '')}</div>
                    <div class="news-item-meta">
                        <span>Источник: ${escapeHtml(item.source || 'N/A')}</span>
                        <span>Категория: ${escapeHtml(item.category || 'N/A')}</span>
                        <span>Просмотров: ${item.views || 0}</span>
                    </div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        showError('Ошибка загрузки новостей: ' + error.message);
    }
}

// Stats
async function loadStats() {
    try {
        const [sourcesRes, keywordsRes, newsRes] = await Promise.all([
            fetch(`${CONFIG_API}/sources`),
            fetch(`${CONFIG_API}/keywords`),
            fetch(`${NEWS_API}?limit=1`)
        ]);
        
        const sources = await sourcesRes.json();
        const keywords = await keywordsRes.json();
        const newsResult = await newsRes.json();
        
        document.getElementById('statsSources').textContent = sources.length;
        document.getElementById('statsKeywords').textContent = keywords.length;
        document.getElementById('statsNews').textContent = newsResult.total || 0;
        document.getElementById('statsPublished').textContent = 
            newsResult.data?.filter(n => n.published_at).length || 0;
    } catch (error) {
        console.error('Stats error:', error);
    }
}

// Modal Management
function showAddSourceModal() {
    document.getElementById('addSourceModal').style.display = 'block';
}

function showAddKeywordModal() {
    document.getElementById('addKeywordModal').style.display = 'block';
}

function showAddQueryModal() {
    alert('Функция в разработке');
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

function toggleSourceFields() {
    const sourceType = document.querySelector('[name="source_type"]').value;
    const apiKeyField = document.getElementById('apiKeyField');
    apiKeyField.style.display = sourceType === 'api' ? 'block' : 'none';
}

// Utility Functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.textContent = message;
    document.querySelector('.container').insertBefore(errorDiv, document.querySelector('.tabs'));
    setTimeout(() => errorDiv.remove(), 5000);
}

function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.className = 'success';
    successDiv.textContent = message;
    document.querySelector('.container').insertBefore(successDiv, document.querySelector('.tabs'));
    setTimeout(() => successDiv.remove(), 3000);
}

// Close modal on outside click
window.onclick = function(event) {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
}

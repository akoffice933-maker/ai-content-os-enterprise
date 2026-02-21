#!/bin/bash
# Автоматическая инициализация SSL сертификатов при первом запуске

set -euo pipefail

source "$(dirname "$0")/lib/error_handler.sh" 2>/dev/null || true

DOMAIN="${DOMAIN:-}"
LETSENCRYPT_EMAIL="${LETSENCRYPT_EMAIL:-admin@${DOMAIN}}"

if [ -z "$DOMAIN" ] || [ "$DOMAIN" = "localhost" ]; then
    log "INFO" "SSL initialization skipped: DOMAIN not set or is localhost"
    exit 0
fi

log "INFO" "Initializing SSL certificates for domain: $DOMAIN"

# Проверяем, есть ли уже сертификат
if [ -f "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" ]; then
    log "INFO" "SSL certificate already exists for $DOMAIN"
    exit 0
fi

# Ждем запуска nginx
log "INFO" "Waiting for nginx to be ready..."
for i in {1..30}; do
    if docker compose ps nginx | grep -q "Up"; then
        break
    fi
    sleep 2
done

# Получаем сертификат
log "INFO" "Requesting SSL certificate from Let's Encrypt..."

docker compose run --rm certbot certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email "$LETSENCRYPT_EMAIL" \
    --agree-tos \
    --no-eff-email \
    --non-interactive \
    -d "$DOMAIN" || {
    log "WARN" "Failed to obtain SSL certificate. Continuing without SSL..."
    exit 0
}

log "INFO" "✅ SSL certificate obtained successfully"

# Перезапускаем nginx для применения SSL
log "INFO" "Restarting nginx to apply SSL configuration..."
docker compose restart nginx

log "INFO" "✅ SSL initialization complete"

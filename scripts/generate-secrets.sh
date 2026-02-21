#!/bin/bash
# Генерация безопасных секретов для .env файла
# ВСЕГДА перезаписывает секреты при запуске (критично для безопасности)

set -euo pipefail

ENV_FILE="${1:-.env}"

echo "=========================================="
echo "🔐 Генерация безопасных секретов"
echo "=========================================="
echo "⚠️  ВНИМАНИЕ: Все секреты будут перезаписаны!"
echo ""

# Generate JWT Secret (32+ characters)
JWT_SECRET=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))" 2>/dev/null || head -c 32 /dev/urandom | base64 | tr -d '\n')

# Generate Encryption Key (32 characters)
ENCRYPTION_KEY=$(openssl rand -hex 16 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(16))" 2>/dev/null || head -c 16 /dev/urandom | base64 | tr -d '\n')

# Generate DB Password (24 characters)
DB_PASSWORD=$(openssl rand -base64 24 | tr -d "=+/" | cut -c1-24)

# Generate Admin Password (16 characters)
ADMIN_PASSWORD=$(openssl rand -base64 16 | tr -d "=+/" | cut -c1-16)

# Backup existing .env if it exists
if [ -f "$ENV_FILE" ]; then
    BACKUP_FILE="${ENV_FILE}.backup.$(date +%Y%m%d_%H%M%S)"
    cp "$ENV_FILE" "$BACKUP_FILE"
    echo "✅ Создан backup: $BACKUP_FILE"
fi

# Update or add secrets in .env file
if [ -f "$ENV_FILE" ]; then
    # Remove old secret lines
    sed -i.bak '/^JWT_SECRET=/d' "$ENV_FILE" 2>/dev/null || true
    sed -i.bak '/^ENCRYPTION_KEY=/d' "$ENV_FILE" 2>/dev/null || true
    sed -i.bak '/^DB_PASSWORD=/d' "$ENV_FILE" 2>/dev/null || true
    sed -i.bak '/^ADMIN_PASSWORD=/d' "$ENV_FILE" 2>/dev/null || true
    rm -f "${ENV_FILE}.bak" 2>/dev/null || true
fi

# Append new secrets
{
    echo ""
    echo "# ==========================================="
    echo "# SECRETS - Автоматически сгенерировано $(date)"
    echo "# ==========================================="
    echo "# ⚠️  КРИТИЧЕСКИ ВАЖНО: НЕ коммитьте этот файл в Git!"
    echo "# ==========================================="
    echo ""
    echo "JWT_SECRET=${JWT_SECRET}"
    echo "ENCRYPTION_KEY=${ENCRYPTION_KEY}"
    echo "DB_PASSWORD=${DB_PASSWORD}"
    echo "ADMIN_PASSWORD=${ADMIN_PASSWORD}"
    echo ""
} >> "$ENV_FILE"

echo "✅ Секреты обновлены в $ENV_FILE"
echo ""
echo "📋 Сгенерированные секреты:"
echo "   JWT_SECRET: ${JWT_SECRET:0:20}... (32+ символов)"
echo "   ENCRYPTION_KEY: ${ENCRYPTION_KEY:0:20}... (32 символа)"
echo "   DB_PASSWORD: ${DB_PASSWORD:0:10}... (24 символа)"
echo "   ADMIN_PASSWORD: ${ADMIN_PASSWORD:0:10}... (16 символов)"
echo ""
echo "⚠️  Сохраните эти значения в безопасном месте!"

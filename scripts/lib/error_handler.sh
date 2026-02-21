#!/bin/bash
# Error Handler Library
# Provides error handling, retries, and alerting functionality

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Error handler function
error_handler() {
    local exit_code=$?
    local line_number=$1
    local command=$2
    
    echo -e "${RED}❌ Error occurred at line $line_number: $command${NC}" >&2
    echo "Exit code: $exit_code" >&2
    
    # Send alert if configured
    if [ -n "${ALERT_WEBHOOK_URL:-}" ]; then
        send_webhook_alert "Error in AI Content OS" "Error at line $line_number: $command (Exit: $exit_code)"
    fi
    
    if [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [ -n "${TELEGRAM_CHAT_ID:-}" ]; then
        send_telegram_alert "❌ Error in AI Content OS\nLine: $line_number\nCommand: $command\nExit: $exit_code"
    fi
    
    exit $exit_code
}

# Set error trap
trap 'error_handler ${LINENO} "$BASH_COMMAND"' ERR

# Retry function with exponential backoff
retry() {
    local max_attempts=$1
    shift
    local delay=$1
    shift
    local command="$@"
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        echo -e "${YELLOW}Attempt $attempt/$max_attempts: $command${NC}"
        
        if eval "$command"; then
            echo -e "${GREEN}✅ Success on attempt $attempt${NC}"
            return 0
        fi
        
        if [ $attempt -lt $max_attempts ]; then
            echo -e "${YELLOW}⏳ Waiting ${delay}s before retry...${NC}"
            sleep $delay
            delay=$((delay * 2))  # Exponential backoff
        fi
        
        attempt=$((attempt + 1))
    done
    
    echo -e "${RED}❌ Failed after $max_attempts attempts${NC}"
    return 1
}

# Send webhook alert
send_webhook_alert() {
    local title=$1
    local message=$2
    
    if [ -z "${ALERT_WEBHOOK_URL:-}" ]; then
        return 0
    fi
    
    curl -X POST "$ALERT_WEBHOOK_URL" \
        -H "Content-Type: application/json" \
        -d "{\"title\": \"$title\", \"message\": \"$message\", \"timestamp\": \"$(date -Iseconds)\"}" \
        --silent --show-error || true
}

# Send Telegram alert
send_telegram_alert() {
    local message=$1
    
    if [ -z "${TELEGRAM_BOT_TOKEN:-}" ] || [ -z "${TELEGRAM_CHAT_ID:-}" ]; then
        return 0
    fi
    
    local url="https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage"
    local encoded_message=$(echo "$message" | sed 's/"/\\"/g')
    
    curl -X POST "$url" \
        -d "chat_id=${TELEGRAM_CHAT_ID}" \
        -d "text=${encoded_message}" \
        -d "parse_mode=HTML" \
        --silent --show-error || true
}

# Health check function
health_check() {
    local service=$1
    local url=$2
    local max_attempts=${3:-10}
    local delay=${4:-5}
    
    echo -e "${YELLOW}Checking health of $service...${NC}"
    
    retry $max_attempts $delay "curl -f -s $url > /dev/null"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ $service is healthy${NC}"
        return 0
    else
        echo -e "${RED}❌ $service health check failed${NC}"
        return 1
    fi
}

# Wait for service
wait_for_service() {
    local service=$1
    local host=$2
    local port=$3
    local max_attempts=${4:-30}
    local delay=${5:-2}
    
    echo -e "${YELLOW}Waiting for $service at $host:$port...${NC}"
    
    local attempt=1
    while [ $attempt -le $max_attempts ]; do
        if nc -z "$host" "$port" 2>/dev/null; then
            echo -e "${GREEN}✅ $service is ready${NC}"
            return 0
        fi
        
        echo -e "${YELLOW}⏳ Waiting for $service... ($attempt/$max_attempts)${NC}"
        sleep $delay
        attempt=$((attempt + 1))
    done
    
    echo -e "${RED}❌ $service did not become ready${NC}"
    return 1
}

# Log function with timestamp
log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    echo "[$timestamp] [$level] $message" | tee -a "${LOG_FILE:-/var/log/aicontentos.log}"
}

# Export functions
export -f error_handler retry send_webhook_alert send_telegram_alert health_check wait_for_service log

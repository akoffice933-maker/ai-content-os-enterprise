#!/bin/bash
# Server setup script for AI Content OS Enterprise
# Automates initial server configuration

set -euo pipefail

source "$(dirname "$0")/lib/error_handler.sh"

log "INFO" "Starting server setup for AI Content OS Enterprise..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    log "ERROR" "Please run as root (use sudo)"
    exit 1
fi

# Update system
log "INFO" "Updating system packages..."
apt update && apt upgrade -y

# Install required packages
log "INFO" "Installing required packages..."
apt install -y \
    curl \
    wget \
    git \
    nano \
    htop \
    ufw \
    net-tools \
    apt-transport-https \
    ca-certificates \
    gnupg \
    lsb-release

# Install Docker
if ! command -v docker &> /dev/null; then
    log "INFO" "Installing Docker..."
    
    # Remove old versions
    apt remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true
    
    # Install Docker
    curl -fsSL https://get.docker.com -o /tmp/get-docker.sh
    sh /tmp/get-docker.sh
    rm /tmp/get-docker.sh
    
    # Add current user to docker group
    usermod -aG docker "$SUDO_USER"
    
    log "INFO" "✅ Docker installed"
else
    log "INFO" "Docker already installed"
fi

# Install Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    log "INFO" "Installing Docker Compose..."
    
    DOCKER_COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep tag_name | cut -d '"' -f 4)
    curl -L "https://github.com/docker/compose/releases/download/${DOCKER_COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" \
        -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    
    log "INFO" "✅ Docker Compose installed"
else
    log "INFO" "Docker Compose already installed"
fi

# Configure firewall
log "INFO" "Configuring firewall..."
ufw --force enable
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw allow 5678/tcp  # n8n (if direct access needed)
ufw status

# Create application directory
APP_DIR="/opt/aicontentos"
if [ ! -d "$APP_DIR" ]; then
    log "INFO" "Creating application directory: $APP_DIR"
    mkdir -p "$APP_DIR"
fi

# Set permissions
if [ -d "$APP_DIR" ]; then
    chown -R "$SUDO_USER:$SUDO_USER" "$APP_DIR"
fi

log "INFO" "✅ Server setup completed!"
log "INFO" ""
log "INFO" "Next steps:"
log "INFO" "1. Clone repository to $APP_DIR"
log "INFO" "2. Copy .env.example to .env and configure"
log "INFO" "3. Run: cd $APP_DIR && ./scripts/entrypoint.sh start"
log "INFO" ""
log "INFO" "Note: You may need to log out and back in for docker group to take effect"

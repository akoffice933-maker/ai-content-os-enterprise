# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2024-01-XX

### Added
- JWT authentication for all API endpoints
- Auth API service (`/api/auth/login`, `/api/auth/verify`)
- Admin Panel login page with JWT support
- Rate limiting for all API endpoints (Flask-Limiter)
- CORS configuration with origin restrictions
- Webhook integration examples (WordPress, React, Next.js)
- End-to-end test script (`scripts/e2e-test.sh`)
- Security documentation (`docs/SECURITY_IMPROVEMENTS.md`)
- Webhook examples documentation (`docs/WEBHOOK_EXAMPLES.md`)

### Security
- JWT tokens for API authentication
- Admin Panel authentication
- Rate limiting per endpoint
- CORS origin restrictions
- Bearer token authentication

### Changed
- All API endpoints now require JWT (except public read endpoints)
- Admin Panel requires login
- API requests include Authorization headers

## [1.0.0] - 2024-01-XX

### Added
- Initial enterprise release
- Full Docker Compose stack (PostgreSQL, Redis, n8n, Nginx)
- Monitoring stack (Grafana, Prometheus, Node Exporter)
- Logging stack (Loki, Promtail)
- Database migrations with AI cost tracking
- n8n workflows for news collection and processing
- OpenAPI documentation
- CI/CD pipelines (GitHub Actions)
- Error handling and alerting system
- Automated backup scripts
- Health checks and monitoring
- RBAC support
- Ethical content checks
- Business metrics tracking
- AI integration with cost tracking
- News API for website integration
- Config API for source management
- SEO API for uniqueness checking
- Admin Panel web interface
- Image management (upload, AI generation)
- RSS feed generation

### Security
- SSL/TLS support via Let's Encrypt
- Encryption keys for sensitive data
- Firewall configuration
- Secure environment variable management

### Infrastructure
- Multi-stage Docker builds
- Health checks for all services
- Automated backups
- Rolling updates support
- Zero-downtime deployment

# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability, please **do not** open a public issue.

Instead, please email security@aicontentos.com with:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## Security Best Practices

### 1. Environment Variables
- Never commit `.env` files
- Use strong, unique passwords
- Rotate secrets regularly

### 2. Docker
- Keep images updated
- Use official images from trusted sources
- Scan images for vulnerabilities

### 3. Network
- Use HTTPS in production
- Configure firewall rules
- Limit exposed ports

### 4. Database
- Use strong passwords
- Enable SSL connections
- Regular backups

### 5. Monitoring
- Monitor for suspicious activity
- Set up alerts for anomalies
- Review logs regularly

## Security Updates

Security updates are released as patches. Always update to the latest version.

## Disclosure Policy

- Vulnerabilities are disclosed after a fix is available
- Credit is given to reporters (if desired)
- We aim to fix critical issues within 7 days

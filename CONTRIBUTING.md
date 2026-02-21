# Contributing to AI Content OS Enterprise

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/ai-content-os-enterprise.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Commit: `git commit -m "Add feature: description"`
7. Push: `git push origin feature/your-feature-name`
8. Open a Pull Request

## Development Setup

```bash
# Clone repository
git clone <repository-url>
cd ai-content-os-enterprise

# Copy environment file
cp .env.example .env
# Edit .env with your settings

# Start services
make up

# Run tests
make test
```

## Coding Standards

- **Shell scripts**: Follow [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html)
- **SQL**: Use PostgreSQL conventions, include comments
- **YAML**: Use 2 spaces for indentation
- **JSON**: Validate all JSON files before committing

## Testing

Before submitting a PR:

```bash
# Run all tests
make test

# Test specific component
./scripts/test-full-system.sh

# Validate configurations
docker compose config
```

## Commit Messages

Use clear, descriptive commit messages:

```
feat: Add cost tracking dashboard
fix: Resolve PostgreSQL connection timeout
docs: Update deployment guide
refactor: Simplify error handling
```

## Pull Request Process

1. Update CHANGELOG.md with your changes
2. Ensure all tests pass
3. Update documentation if needed
4. Request review from maintainers

## Questions?

Open an issue or contact the maintainers.

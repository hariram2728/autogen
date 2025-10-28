# 🚀 AutoGen Enterprise Builder - Installation Guide

## Quick Installation

### Prerequisites
- Python 3.10 or higher
- pip or uv package manager
- Git (optional)

### Install from Source

```bash
# Navigate to the package
cd /vercel/sandbox/python/packages/autogen-enterprise-builder

# Option 1: Using pip
pip install -e .

# Option 2: Using uv (faster)
uv pip install -e .

# Verify installation
autogen-enterprise version
```

## First Project

```bash
# Create a REST API project
autogen-enterprise create my-first-api --template rest-api

# Navigate to project
cd my-first-api

# Set up environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run locally
python -m uvicorn src.main:app --reload
```

## Access Your Application

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Next Steps

1. Read GETTING_STARTED.md for detailed guide
2. Check EXAMPLES.md for usage examples
3. Review ARCHITECTURE.md for system design
4. See PROJECT_COMPLETE.md for full overview

## Support

- Documentation: /vercel/sandbox/python/packages/autogen-enterprise-builder/README.md
- Examples: /vercel/sandbox/python/packages/autogen-enterprise-builder/EXAMPLES.md
- AutoGen Docs: https://microsoft.github.io/autogen

🎉 Happy Building!

"""Docker configuration generator."""

from pathlib import Path
from autogen_enterprise.core.project import Project


class DockerGenerator:
    """Generates Docker configuration files."""
    
    def generate(self, project: Project) -> None:
        """Generate Docker configuration.
        
        Args:
            project: Project instance
        """
        docker_dir = project.deployment_dir / "docker"
        docker_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate Dockerfile
        dockerfile_content = f"""# Multi-stage build for production
FROM python:{project.config.python_version}-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \\
    build-essential \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Copy dependency files
COPY pyproject.toml ./
COPY README.md ./

# Install dependencies
RUN uv pip install --system --no-cache-dir -e .

# Production stage
FROM python:{project.config.python_version}-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \\
    ca-certificates \\
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python{project.config.python_version}/site-packages /usr/local/lib/python{project.config.python_version}/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY src/ ./src/

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \\
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health')" || exit 1

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
        (docker_dir / "Dockerfile").write_text(dockerfile_content)
        
        # Generate .dockerignore
        dockerignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# Virtual environments
.venv/
venv/
ENV/

# Testing
.pytest_cache/
.coverage
htmlcov/

# IDEs
.vscode/
.idea/
*.swp

# Git
.git/
.gitignore

# Documentation
docs/
*.md

# CI/CD
.github/
.gitlab-ci.yml

# Environment
.env
.env.local
*.log

# Deployment
deployment/
kubernetes/
terraform/
"""
        (project.path / ".dockerignore").write_text(dockerignore_content)
        
        # Generate docker-compose.yml
        compose_content = f"""version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: deployment/docker/Dockerfile
    container_name: {project.config.name}
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=development
      - LOG_LEVEL=info
    volumes:
      - ./src:/app/src
    depends_on:
      - postgres
      - redis
    networks:
      - app-network
    restart: unless-stopped

  postgres:
    image: postgres:16-alpine
    container_name: {project.config.name}-postgres
    environment:
      - POSTGRES_DB={project.config.name.replace('-', '_')}
      - POSTGRES_USER=appuser
      - POSTGRES_PASSWORD=changeme
    volumes:
      - postgres-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - app-network
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    container_name: {project.config.name}-redis
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    networks:
      - app-network
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:latest
    container_name: {project.config.name}-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    networks:
      - app-network
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    container_name: {project.config.name}-grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana-data:/var/lib/grafana
    networks:
      - app-network
    restart: unless-stopped

volumes:
  postgres-data:
  redis-data:
  prometheus-data:
  grafana-data:

networks:
  app-network:
    driver: bridge
"""
        (project.path / "docker-compose.yml").write_text(compose_content)

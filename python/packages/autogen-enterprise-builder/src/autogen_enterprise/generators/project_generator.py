"""Project generator for creating enterprise projects from templates."""

from pathlib import Path
from typing import Optional
import shutil

from autogen_enterprise.core.project import Project
from autogen_enterprise.core.config import ProjectConfig, AgentConfig, ArchitectureConfig
from autogen_enterprise.templates.template_manager import TemplateManager


class ProjectGenerator:
    """Generates enterprise projects from templates."""
    
    def __init__(self) -> None:
        """Initialize project generator."""
        self.template_manager = TemplateManager()
    
    def generate(
        self,
        name: str,
        template: str,
        output_dir: Path,
        python_version: str = "3.11",
        with_docker: bool = True,
        with_k8s: bool = True,
        with_ci: bool = True,
        with_monitoring: bool = True,
    ) -> Path:
        """Generate a new project from template.
        
        Args:
            name: Project name
            template: Template name
            output_dir: Output directory
            python_version: Python version
            with_docker: Include Docker configuration
            with_k8s: Include Kubernetes configuration
            with_ci: Include CI/CD pipelines
            with_monitoring: Include monitoring stack
            
        Returns:
            Path to generated project
        """
        project_path = output_dir / name
        
        if project_path.exists():
            raise ValueError(f"Project directory already exists: {project_path}")
        
        # Create project structure
        project = Project(project_path)
        project.create_structure()
        
        # Configure project based on template
        config = self._create_config(name, template, python_version)
        project.config = config
        project.save_config()
        
        # Generate template files
        self.template_manager.render_template(
            template=template,
            output_dir=project_path,
            context={
                "project_name": name,
                "python_version": python_version,
                "config": config.to_dict(),
            },
        )
        
        # Generate optional components
        if with_docker:
            self._generate_docker(project)
        
        if with_k8s:
            self._generate_kubernetes(project)
        
        if with_ci:
            self._generate_ci_cd(project)
        
        if with_monitoring:
            self._generate_monitoring(project)
        
        # Generate base files
        self._generate_base_files(project)
        
        return project_path
    
    def _create_config(self, name: str, template: str, python_version: str) -> ProjectConfig:
        """Create project configuration based on template."""
        config = ProjectConfig(
            name=name,
            python_version=python_version,
            description=f"Enterprise {template} project",
        )
        
        # Configure based on template type
        if template == "rest-api":
            config.architecture = ArchitectureConfig(
                pattern="api",
                agents=[
                    AgentConfig(
                        name="api_handler",
                        type="service",
                        description="Handles API requests",
                    ),
                ],
            )
        elif template == "microservices":
            config.architecture = ArchitectureConfig(
                pattern="microservices",
                agents=[
                    AgentConfig(name="orchestrator", type="coordinator"),
                    AgentConfig(name="service_a", type="worker"),
                    AgentConfig(name="service_b", type="worker"),
                ],
                event_bus="kafka",
            )
        elif template == "ml-pipeline":
            config.architecture = ArchitectureConfig(
                pattern="pipeline",
                agents=[
                    AgentConfig(name="data_ingestion", type="worker"),
                    AgentConfig(name="feature_engineering", type="worker"),
                    AgentConfig(name="model_training", type="worker"),
                    AgentConfig(name="model_serving", type="service"),
                ],
            )
        
        return config
    
    def _generate_docker(self, project: Project) -> None:
        """Generate Docker configuration."""
        from autogen_enterprise.generators.docker_generator import DockerGenerator
        
        generator = DockerGenerator()
        generator.generate(project)
    
    def _generate_kubernetes(self, project: Project) -> None:
        """Generate Kubernetes configuration."""
        from autogen_enterprise.generators.k8s_generator import KubernetesGenerator
        
        generator = KubernetesGenerator()
        generator.generate(project)
    
    def _generate_ci_cd(self, project: Project) -> None:
        """Generate CI/CD pipelines."""
        from autogen_enterprise.generators.cicd_generator import CICDGenerator
        
        generator = CICDGenerator()
        generator.generate(project)
    
    def _generate_monitoring(self, project: Project) -> None:
        """Generate monitoring configuration."""
        from autogen_enterprise.generators.monitoring_generator import MonitoringGenerator
        
        generator = MonitoringGenerator()
        generator.generate(project)
    
    def _generate_base_files(self, project: Project) -> None:
        """Generate base project files."""
        # pyproject.toml
        pyproject_content = f"""[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "{project.config.name}"
version = "{project.config.version}"
description = "{project.config.description}"
requires-python = ">={project.config.python_version}"
dependencies = [
    "autogen-core>=0.4.0",
    "autogen-agentchat>=0.4.0",
    "autogen-ext>=0.4.0",
    "fastapi>=0.109.0",
    "uvicorn[standard]>=0.27.0",
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
    "httpx>=0.27.0",
    "aiofiles>=24.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "pytest-cov>=4.1.0",
    "mypy>=1.8.0",
    "ruff>=0.4.0",
]

[tool.ruff]
line-length = 120
target-version = "py{project.config.python_version.replace('.', '')}"

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
"""
        (project.path / "pyproject.toml").write_text(pyproject_content)
        
        # README.md
        readme_content = f"""# {project.config.name}

{project.config.description}

## Setup

```bash
# Create virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate

# Install dependencies
uv pip install -e ".[dev]"
```

## Development

```bash
# Run tests
pytest

# Run linting
ruff check .

# Run type checking
mypy src/

# Run application
python -m {project.config.name.replace('-', '_')}
```

## Deployment

```bash
# Build Docker image
docker build -t {project.config.name}:latest .

# Deploy to Kubernetes
kubectl apply -f deployment/kubernetes/
```

## Documentation

See [docs/](./docs/) for detailed documentation.
"""
        (project.path / "README.md").write_text(readme_content)
        
        # .gitignore
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
.venv/
venv/
ENV/
env/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# Environment
.env
.env.local
*.log

# Secrets
secrets/
*.key
*.pem
"""
        (project.path / ".gitignore").write_text(gitignore_content)

"""Project management and operations."""

from pathlib import Path
from typing import Optional
from autogen_enterprise.core.config import ProjectConfig


class Project:
    """Represents an enterprise project."""
    
    def __init__(self, path: Path, config: Optional[ProjectConfig] = None):
        """Initialize project.
        
        Args:
            path: Project root directory
            config: Project configuration
        """
        self.path = path
        self.config = config or self._load_config()
    
    def _load_config(self) -> ProjectConfig:
        """Load project configuration."""
        config_path = self.path / "autogen-enterprise.yaml"
        
        if config_path.exists():
            return ProjectConfig.from_file(config_path)
        
        return ProjectConfig.create_default(self.path)
    
    def save_config(self) -> None:
        """Save project configuration."""
        config_path = self.path / "autogen-enterprise.yaml"
        self.config.save(config_path)
    
    @property
    def src_dir(self) -> Path:
        """Get source directory."""
        return self.path / "src"
    
    @property
    def tests_dir(self) -> Path:
        """Get tests directory."""
        return self.path / "tests"
    
    @property
    def deployment_dir(self) -> Path:
        """Get deployment directory."""
        return self.path / "deployment"
    
    @property
    def docs_dir(self) -> Path:
        """Get documentation directory."""
        return self.path / "docs"
    
    def create_structure(self) -> None:
        """Create project directory structure."""
        directories = [
            self.src_dir,
            self.src_dir / "agents",
            self.src_dir / "api",
            self.src_dir / "models",
            self.src_dir / "services",
            self.src_dir / "utils",
            self.tests_dir,
            self.tests_dir / "unit",
            self.tests_dir / "integration",
            self.tests_dir / "e2e",
            self.deployment_dir,
            self.deployment_dir / "docker",
            self.deployment_dir / "kubernetes",
            self.deployment_dir / "terraform",
            self.docs_dir,
            self.path / "monitoring",
            self.path / ".github" / "workflows",
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            
            # Create __init__.py for Python packages
            if directory.parent == self.src_dir or directory.parent == self.tests_dir:
                (directory / "__init__.py").touch()

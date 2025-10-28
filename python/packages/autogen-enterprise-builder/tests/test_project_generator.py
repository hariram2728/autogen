"""Tests for project generator."""

import pytest
from pathlib import Path
from autogen_enterprise.generators.project_generator import ProjectGenerator
from autogen_enterprise.core.config import ProjectConfig


def test_project_generator_initialization():
    """Test project generator initialization."""
    generator = ProjectGenerator()
    assert generator is not None
    assert generator.template_manager is not None


def test_create_config():
    """Test configuration creation."""
    generator = ProjectGenerator()
    config = generator._create_config("test-project", "rest-api", "3.11")
    
    assert config.name == "test-project"
    assert config.python_version == "3.11"
    assert config.architecture.pattern == "api"


def test_project_config_serialization():
    """Test project configuration serialization."""
    config = ProjectConfig(
        name="test-project",
        version="1.0.0",
        description="Test project",
    )
    
    config_dict = config.to_dict()
    assert config_dict["name"] == "test-project"
    assert config_dict["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_project_structure():
    """Test project structure creation."""
    from autogen_enterprise.core.project import Project
    import tempfile
    
    with tempfile.TemporaryDirectory() as tmpdir:
        project_path = Path(tmpdir) / "test-project"
        project = Project(project_path)
        project.create_structure()
        
        assert project.src_dir.exists()
        assert project.tests_dir.exists()
        assert project.deployment_dir.exists()
        assert (project.src_dir / "agents").exists()
        assert (project.src_dir / "api").exists()

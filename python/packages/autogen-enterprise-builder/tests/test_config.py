"""Tests for configuration management."""

import pytest
from pathlib import Path
import tempfile
from autogen_enterprise.core.config import (
    ProjectConfig,
    AgentConfig,
    ArchitectureConfig,
    DeploymentConfig,
)


def test_agent_config():
    """Test agent configuration."""
    agent = AgentConfig(
        name="test-agent",
        type="worker",
        description="Test agent",
    )
    
    assert agent.name == "test-agent"
    assert agent.type == "worker"
    assert agent.model == "gpt-4"


def test_architecture_config():
    """Test architecture configuration."""
    arch = ArchitectureConfig(
        pattern="microservices",
        agents=[
            AgentConfig(name="agent1", type="worker"),
            AgentConfig(name="agent2", type="service"),
        ],
    )
    
    assert arch.pattern == "microservices"
    assert len(arch.agents) == 2


def test_deployment_config():
    """Test deployment configuration."""
    deploy = DeploymentConfig(
        target="kubernetes",
        replicas=5,
    )
    
    assert deploy.target == "kubernetes"
    assert deploy.replicas == 5
    assert deploy.auto_scaling is True


def test_project_config_save_load():
    """Test project configuration save and load."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        
        # Create and save config
        config = ProjectConfig(
            name="test-project",
            version="1.0.0",
            description="Test project",
        )
        config.save(config_path)
        
        # Load config
        loaded_config = ProjectConfig.from_file(config_path)
        
        assert loaded_config.name == config.name
        assert loaded_config.version == config.version
        assert loaded_config.description == config.description

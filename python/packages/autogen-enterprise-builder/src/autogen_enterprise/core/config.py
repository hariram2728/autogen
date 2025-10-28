"""Project configuration management."""

from typing import Any, Dict, List, Optional
from pathlib import Path
from pydantic import BaseModel, Field
import yaml


class AgentConfig(BaseModel):
    """Configuration for an AutoGen agent."""
    
    name: str
    type: str
    description: Optional[str] = None
    model: str = "gpt-4"
    system_message: Optional[str] = None
    tools: List[str] = Field(default_factory=list)
    max_iterations: int = 10


class ArchitectureConfig(BaseModel):
    """Architecture configuration."""
    
    pattern: str = "microservices"
    agents: List[AgentConfig] = Field(default_factory=list)
    communication: str = "grpc"
    event_bus: Optional[str] = None


class ResourceConfig(BaseModel):
    """Resource configuration for deployment."""
    
    cpu: str = "1000m"
    memory: str = "2Gi"
    storage: Optional[str] = None


class DeploymentConfig(BaseModel):
    """Deployment configuration."""
    
    target: str = "kubernetes"
    replicas: int = 3
    resources: ResourceConfig = Field(default_factory=ResourceConfig)
    auto_scaling: bool = True
    min_replicas: int = 2
    max_replicas: int = 10


class SecurityConfig(BaseModel):
    """Security configuration."""
    
    authentication: str = "oauth2"
    authorization: str = "rbac"
    secrets: str = "vault"
    tls: bool = True
    cors_origins: List[str] = Field(default_factory=lambda: ["*"])


class MonitoringConfig(BaseModel):
    """Monitoring and observability configuration."""
    
    logging: str = "elk"
    metrics: str = "prometheus"
    tracing: str = "opentelemetry"
    alerting: bool = True
    health_checks: bool = True


class DatabaseConfig(BaseModel):
    """Database configuration."""
    
    type: str = "postgresql"
    host: str = "localhost"
    port: int = 5432
    name: str = "app_db"
    pool_size: int = 20
    ssl: bool = True


class CacheConfig(BaseModel):
    """Cache configuration."""
    
    backend: str = "redis"
    host: str = "localhost"
    port: int = 6379
    ttl: int = 3600
    max_connections: int = 50


class ProjectConfig(BaseModel):
    """Main project configuration."""
    
    name: str
    version: str = "1.0.0"
    description: str = ""
    python_version: str = "3.11"
    
    architecture: ArchitectureConfig = Field(default_factory=ArchitectureConfig)
    deployment: DeploymentConfig = Field(default_factory=DeploymentConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    database: Optional[DatabaseConfig] = None
    cache: Optional[CacheConfig] = None
    
    features: Dict[str, bool] = Field(default_factory=lambda: {
        "multi_tenancy": False,
        "rate_limiting": True,
        "feature_flags": True,
        "audit_logging": True,
        "api_versioning": True,
    })
    
    @classmethod
    def create_default(cls, path: Path) -> "ProjectConfig":
        """Create default configuration."""
        return cls(
            name=path.name,
            description=f"Enterprise application: {path.name}",
        )
    
    @classmethod
    def from_file(cls, path: Path) -> "ProjectConfig":
        """Load configuration from YAML file."""
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)
    
    def save(self, path: Path) -> None:
        """Save configuration to YAML file."""
        with open(path, "w") as f:
            yaml.dump(
                self.model_dump(exclude_none=True),
                f,
                default_flow_style=False,
                sort_keys=False,
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return self.model_dump(exclude_none=True)

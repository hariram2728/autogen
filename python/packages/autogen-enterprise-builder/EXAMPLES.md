# AutoGen Enterprise Builder - Examples

This document provides comprehensive examples of using AutoGen Enterprise Builder to create production-ready applications.

## Table of Contents

1. [Quick Start](#quick-start)
2. [REST API Example](#rest-api-example)
3. [Microservices Example](#microservices-example)
4. [ML Pipeline Example](#ml-pipeline-example)
5. [Event-Driven System](#event-driven-system)
6. [Custom Configuration](#custom-configuration)

## Quick Start

### Create Your First Project

```bash
# Install AutoGen Enterprise Builder
pip install autogen-enterprise-builder

# Create a REST API project
autogen-enterprise create my-api --template rest-api

# Navigate to project
cd my-api

# Set up environment
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"

# Run tests
pytest

# Build Docker image
autogen-enterprise build

# Deploy to Kubernetes
autogen-enterprise deploy --target kubernetes --env production
```

## REST API Example

### Create REST API Project

```bash
autogen-enterprise create customer-api \
  --template rest-api \
  --python 3.11 \
  --docker \
  --k8s \
  --ci \
  --monitoring
```

### Project Structure

```
customer-api/
├── src/
│   ├── agents/          # AutoGen agents
│   ├── api/             # API endpoints
│   │   ├── v1/
│   │   │   ├── customers.py
│   │   │   └── orders.py
│   │   └── middleware.py
│   ├── models/          # Data models
│   │   ├── customer.py
│   │   └── order.py
│   ├── services/        # Business logic
│   │   └── customer_service.py
│   └── main.py          # Application entry
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── deployment/
│   ├── docker/
│   │   └── Dockerfile
│   └── kubernetes/
│       ├── deployment.yaml
│       ├── service.yaml
│       └── ingress.yaml
├── monitoring/
│   ├── prometheus.yml
│   ├── grafana/
│   └── logging.yaml
└── pyproject.toml
```

### Custom API Endpoint

```python
# src/api/v1/customers.py
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

router = APIRouter(prefix="/api/v1/customers", tags=["customers"])

@router.post("/analyze")
async def analyze_customer(customer_id: str):
    """Analyze customer using AutoGen agent."""
    model_client = OpenAIChatCompletionClient(model="gpt-4")
    agent = AssistantAgent("customer_analyzer", model_client=model_client)
    
    result = await agent.run(
        task=f"Analyze customer {customer_id} and provide insights"
    )
    
    return {"customer_id": customer_id, "analysis": str(result)}
```

### Run and Test

```bash
# Run locally
python -m uvicorn src.main:app --reload

# Run tests
pytest tests/ -v --cov=src

# Build and run with Docker
docker build -t customer-api:latest -f deployment/docker/Dockerfile .
docker run -p 8000:8000 customer-api:latest

# Deploy to Kubernetes
kubectl apply -f deployment/kubernetes/
```

## Microservices Example

### Create Microservices Architecture

```bash
autogen-enterprise create order-system \
  --template microservices \
  --python 3.11
```

### Architecture

```
order-system/
├── services/
│   ├── api-gateway/      # API Gateway service
│   ├── order-service/    # Order management
│   ├── payment-service/  # Payment processing
│   ├── inventory-service/# Inventory management
│   └── notification-service/ # Notifications
├── shared/
│   ├── models/           # Shared data models
│   ├── events/           # Event definitions
│   └── utils/            # Shared utilities
└── deployment/
    ├── docker-compose.yml
    └── kubernetes/
        ├── namespace.yaml
        ├── api-gateway/
        ├── order-service/
        └── ...
```

### Service Communication

```python
# services/order-service/src/main.py
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.tools import AgentTool

# Create specialized agents
payment_agent = AssistantAgent(
    "payment_processor",
    model_client=model_client,
    system_message="You handle payment processing.",
)

inventory_agent = AssistantAgent(
    "inventory_manager",
    model_client=model_client,
    system_message="You manage inventory.",
)

# Create orchestrator
orchestrator = AssistantAgent(
    "order_orchestrator",
    model_client=model_client,
    tools=[
        AgentTool(payment_agent),
        AgentTool(inventory_agent),
    ],
)

# Process order
result = await orchestrator.run(
    task="Process order #12345: verify inventory and process payment"
)
```

### Deploy Microservices

```bash
# Deploy all services
autogen-enterprise deploy --target kubernetes --env production

# Scale specific service
kubectl scale deployment order-service --replicas=5

# View service mesh
kubectl get services -n order-system
```

## ML Pipeline Example

### Create ML Pipeline

```bash
autogen-enterprise create ml-pipeline \
  --template ml-pipeline \
  --python 3.11
```

### Pipeline Structure

```
ml-pipeline/
├── src/
│   ├── agents/
│   │   ├── data_ingestion_agent.py
│   │   ├── feature_engineering_agent.py
│   │   ├── training_agent.py
│   │   └── serving_agent.py
│   ├── pipelines/
│   │   ├── training_pipeline.py
│   │   └── inference_pipeline.py
│   └── models/
│       └── model_registry.py
└── deployment/
    ├── kubernetes/
    │   ├── training-job.yaml
    │   └── serving-deployment.yaml
    └── airflow/
        └── dags/
```

### Training Pipeline

```python
# src/pipelines/training_pipeline.py
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat

async def run_training_pipeline():
    """Run ML training pipeline with AutoGen agents."""
    
    # Create specialized agents
    data_agent = AssistantAgent(
        "data_engineer",
        model_client=model_client,
        system_message="You handle data ingestion and preprocessing.",
    )
    
    feature_agent = AssistantAgent(
        "feature_engineer",
        model_client=model_client,
        system_message="You create and select features.",
    )
    
    training_agent = AssistantAgent(
        "ml_trainer",
        model_client=model_client,
        system_message="You train and evaluate models.",
    )
    
    # Create team
    team = RoundRobinGroupChat([data_agent, feature_agent, training_agent])
    
    # Run pipeline
    result = await team.run(
        task="Train a model to predict customer churn"
    )
    
    return result
```

## Event-Driven System

### Create Event-Driven Architecture

```bash
autogen-enterprise create event-system \
  --template event-driven \
  --python 3.11
```

### Event Processing

```python
# src/agents/event_processor.py
from autogen_agentchat.agents import AssistantAgent
from autogen_core import MessageContext

class EventProcessorAgent(AssistantAgent):
    """Agent that processes events."""
    
    async def on_event(self, event: dict, ctx: MessageContext):
        """Process incoming event."""
        event_type = event.get("type")
        
        if event_type == "order.created":
            await self.handle_order_created(event)
        elif event_type == "payment.completed":
            await self.handle_payment_completed(event)
    
    async def handle_order_created(self, event: dict):
        """Handle order created event."""
        result = await self.run(
            task=f"Process new order: {event['order_id']}"
        )
        # Publish result event
        await self.publish_event({
            "type": "order.processed",
            "order_id": event["order_id"],
            "result": str(result),
        })
```

## Custom Configuration

### Create Custom Configuration

```yaml
# autogen-enterprise.yaml
project:
  name: my-custom-app
  version: 2.0.0
  description: Custom enterprise application

architecture:
  pattern: microservices
  agents:
    - name: orchestrator
      type: coordinator
      model: gpt-4
      system_message: "You coordinate all services"
    
    - name: data_processor
      type: worker
      model: gpt-4
      tools: ["database", "cache"]
    
    - name: api_handler
      type: service
      model: gpt-4
      max_iterations: 5

deployment:
  target: kubernetes
  replicas: 5
  resources:
    cpu: 2000m
    memory: 4Gi
  auto_scaling: true
  min_replicas: 3
  max_replicas: 20

security:
  authentication: oauth2
  authorization: rbac
  secrets: vault
  tls: true
  cors_origins:
    - https://app.example.com
    - https://admin.example.com

monitoring:
  logging: elk
  metrics: prometheus
  tracing: opentelemetry
  alerting: true

database:
  type: postgresql
  host: postgres.example.com
  port: 5432
  name: myapp_db
  pool_size: 50
  ssl: true

cache:
  backend: redis
  host: redis.example.com
  port: 6379
  ttl: 7200

features:
  multi_tenancy: true
  rate_limiting: true
  feature_flags: true
  audit_logging: true
  api_versioning: true
```

### Use Custom Configuration

```bash
# Initialize with custom config
autogen-enterprise init

# Edit autogen-enterprise.yaml
vim autogen-enterprise.yaml

# Generate project with custom config
autogen-enterprise create my-app --config autogen-enterprise.yaml
```

## Advanced Features

### Multi-Tenancy

```python
from autogen_enterprise.features import MultiTenantManager

tenant_manager = MultiTenantManager(
    isolation="database",  # or "schema", "row"
    resolver="subdomain",  # or "header", "path"
)

@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    tenant = tenant_manager.resolve_tenant(request)
    request.state.tenant = tenant
    response = await call_next(request)
    return response
```

### Feature Flags

```python
from autogen_enterprise.features import FeatureFlags

flags = FeatureFlags()

if flags.is_enabled("new_ml_model", user_id=user.id):
    # Use new model
    model = "gpt-4-turbo"
else:
    # Use stable model
    model = "gpt-4"
```

### Rate Limiting

```python
from autogen_enterprise.middleware import RateLimiter

limiter = RateLimiter(
    rate="100/minute",
    strategy="sliding_window",
    key_func=lambda request: request.client.host,
)

@app.get("/api/data")
@limiter.limit("10/minute")
async def get_data():
    return {"data": "..."}
```

## Monitoring and Observability

### View Logs

```bash
# View all logs
autogen-enterprise logs --follow

# View specific service logs
autogen-enterprise logs --service order-service --tail 100
```

### View Metrics

```bash
# View metrics
autogen-enterprise metrics

# Open Grafana dashboard
autogen-enterprise metrics --dashboard
```

### View Traces

```bash
# View traces
autogen-enterprise traces --service api-gateway --limit 50

# View specific trace
autogen-enterprise traces --trace-id abc123
```

## Best Practices

1. **Use Environment Variables**: Never hardcode secrets
2. **Implement Health Checks**: Always include /health and /ready endpoints
3. **Add Comprehensive Logging**: Use structured logging
4. **Monitor Everything**: Set up metrics, logs, and traces
5. **Test Thoroughly**: Unit, integration, and E2E tests
6. **Document APIs**: Use OpenAPI/Swagger
7. **Version APIs**: Use /api/v1, /api/v2 prefixes
8. **Implement Circuit Breakers**: Handle failures gracefully
9. **Use Caching**: Reduce database load
10. **Scale Horizontally**: Design for multiple replicas

## Support

- Documentation: https://microsoft.github.io/autogen
- GitHub: https://github.com/microsoft/autogen
- Discord: https://aka.ms/autogen-discord

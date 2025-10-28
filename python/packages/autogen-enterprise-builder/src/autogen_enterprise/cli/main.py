"""Main CLI application for AutoGen Enterprise Builder."""

import typer
from rich.console import Console
from rich.table import Table
from pathlib import Path
from typing import Optional
import sys

from autogen_enterprise.generators.project_generator import ProjectGenerator
from autogen_enterprise.deployers.deployment_manager import DeploymentManager
from autogen_enterprise.core.config import ProjectConfig

app = typer.Typer(
    name="autogen-enterprise",
    help="Enterprise-grade platform for building production-ready projects with AutoGen",
    add_completion=False,
)
console = Console()


@app.command()
def create(
    name: str = typer.Argument(..., help="Project name"),
    template: str = typer.Option(
        "rest-api",
        "--template",
        "-t",
        help="Project template (rest-api, microservices, ml-pipeline, web-app, event-driven)",
    ),
    output_dir: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Output directory (defaults to current directory)",
    ),
    python_version: str = typer.Option("3.11", "--python", help="Python version"),
    with_docker: bool = typer.Option(True, "--docker/--no-docker", help="Include Docker configuration"),
    with_k8s: bool = typer.Option(True, "--k8s/--no-k8s", help="Include Kubernetes configuration"),
    with_ci: bool = typer.Option(True, "--ci/--no-ci", help="Include CI/CD pipelines"),
    with_monitoring: bool = typer.Option(True, "--monitoring/--no-monitoring", help="Include monitoring stack"),
) -> None:
    """Create a new enterprise project from template."""
    console.print(f"[bold green]Creating project:[/bold green] {name}")
    console.print(f"[bold blue]Template:[/bold blue] {template}")
    
    try:
        generator = ProjectGenerator()
        project_path = generator.generate(
            name=name,
            template=template,
            output_dir=output_dir or Path.cwd(),
            python_version=python_version,
            with_docker=with_docker,
            with_k8s=with_k8s,
            with_ci=with_ci,
            with_monitoring=with_monitoring,
        )
        
        console.print(f"\n[bold green]✓[/bold green] Project created successfully at: {project_path}")
        console.print("\n[bold]Next steps:[/bold]")
        console.print(f"  1. cd {project_path}")
        console.print("  2. uv venv && source .venv/bin/activate")
        console.print("  3. uv pip install -e .")
        console.print("  4. autogen-enterprise build")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def list_templates() -> None:
    """List available project templates."""
    table = Table(title="Available Templates")
    table.add_column("Template", style="cyan", no_wrap=True)
    table.add_column("Description", style="white")
    table.add_column("Features", style="green")
    
    templates = [
        ("rest-api", "REST API with FastAPI", "Auth, Rate Limiting, OpenAPI"),
        ("microservices", "Microservices Architecture", "Service Mesh, API Gateway, Event Bus"),
        ("ml-pipeline", "ML Pipeline", "Training, Serving, Monitoring"),
        ("web-app", "Full-Stack Web App", "React, FastAPI, PostgreSQL"),
        ("event-driven", "Event-Driven System", "Kafka, Event Sourcing, CQRS"),
        ("data-pipeline", "Data Processing Pipeline", "ETL, Streaming, Batch Processing"),
        ("graphql-api", "GraphQL API", "GraphQL, Subscriptions, DataLoader"),
    ]
    
    for template, desc, features in templates:
        table.add_row(template, desc, features)
    
    console.print(table)


@app.command()
def build(
    dockerfile: Optional[Path] = typer.Option(None, "--dockerfile", "-f", help="Path to Dockerfile"),
    tag: Optional[str] = typer.Option(None, "--tag", "-t", help="Docker image tag"),
    push: bool = typer.Option(False, "--push", help="Push image to registry"),
) -> None:
    """Build Docker image for the project."""
    console.print("[bold blue]Building Docker image...[/bold blue]")
    
    try:
        from autogen_enterprise.deployers.docker_builder import DockerBuilder
        
        builder = DockerBuilder()
        image_tag = builder.build(dockerfile=dockerfile, tag=tag)
        
        console.print(f"[bold green]✓[/bold green] Image built: {image_tag}")
        
        if push:
            console.print("[bold blue]Pushing image to registry...[/bold blue]")
            builder.push(image_tag)
            console.print(f"[bold green]✓[/bold green] Image pushed: {image_tag}")
            
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def deploy(
    target: str = typer.Option(
        "kubernetes",
        "--target",
        "-t",
        help="Deployment target (kubernetes, aws, azure, gcp, docker-compose)",
    ),
    env: str = typer.Option("development", "--env", "-e", help="Environment (development, staging, production)"),
    config: Optional[Path] = typer.Option(None, "--config", "-c", help="Deployment configuration file"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be deployed without deploying"),
) -> None:
    """Deploy the project to target environment."""
    console.print(f"[bold blue]Deploying to {target} ({env})...[/bold blue]")
    
    try:
        manager = DeploymentManager()
        result = manager.deploy(
            target=target,
            environment=env,
            config_path=config,
            dry_run=dry_run,
        )
        
        if dry_run:
            console.print("[bold yellow]Dry run - no changes made[/bold yellow]")
        else:
            console.print(f"[bold green]✓[/bold green] Deployment successful")
            
        console.print(f"\n[bold]Deployment details:[/bold]")
        for key, value in result.items():
            console.print(f"  {key}: {value}")
            
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def logs(
    service: Optional[str] = typer.Option(None, "--service", "-s", help="Service name"),
    follow: bool = typer.Option(False, "--follow", "-f", help="Follow log output"),
    tail: int = typer.Option(100, "--tail", "-n", help="Number of lines to show"),
) -> None:
    """View application logs."""
    console.print("[bold blue]Fetching logs...[/bold blue]")
    
    try:
        from autogen_enterprise.monitoring.log_viewer import LogViewer
        
        viewer = LogViewer()
        viewer.view(service=service, follow=follow, tail=tail)
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def metrics(
    dashboard: bool = typer.Option(False, "--dashboard", "-d", help="Open metrics dashboard"),
    service: Optional[str] = typer.Option(None, "--service", "-s", help="Service name"),
) -> None:
    """View application metrics."""
    console.print("[bold blue]Fetching metrics...[/bold blue]")
    
    try:
        from autogen_enterprise.monitoring.metrics_viewer import MetricsViewer
        
        viewer = MetricsViewer()
        
        if dashboard:
            url = viewer.open_dashboard()
            console.print(f"[bold green]Dashboard:[/bold green] {url}")
        else:
            metrics = viewer.get_metrics(service=service)
            
            table = Table(title="Application Metrics")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", style="white")
            
            for metric, value in metrics.items():
                table.add_row(metric, str(value))
            
            console.print(table)
            
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def traces(
    service: Optional[str] = typer.Option(None, "--service", "-s", help="Service name"),
    trace_id: Optional[str] = typer.Option(None, "--trace-id", help="Specific trace ID"),
    limit: int = typer.Option(20, "--limit", "-l", help="Number of traces to show"),
) -> None:
    """View distributed traces."""
    console.print("[bold blue]Fetching traces...[/bold blue]")
    
    try:
        from autogen_enterprise.monitoring.trace_viewer import TraceViewer
        
        viewer = TraceViewer()
        traces = viewer.get_traces(service=service, trace_id=trace_id, limit=limit)
        
        for trace in traces:
            console.print(f"\n[bold]Trace ID:[/bold] {trace['id']}")
            console.print(f"[bold]Duration:[/bold] {trace['duration']}ms")
            console.print(f"[bold]Spans:[/bold] {trace['span_count']}")
            
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def test(
    type: str = typer.Option("all", "--type", "-t", help="Test type (unit, integration, e2e, all)"),
    coverage: bool = typer.Option(True, "--coverage/--no-coverage", help="Generate coverage report"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output"),
) -> None:
    """Run tests for the project."""
    console.print(f"[bold blue]Running {type} tests...[/bold blue]")
    
    try:
        from autogen_enterprise.testing.test_runner import TestRunner
        
        runner = TestRunner()
        result = runner.run(test_type=type, coverage=coverage, verbose=verbose)
        
        console.print(f"\n[bold green]✓[/bold green] Tests passed: {result['passed']}")
        console.print(f"[bold red]✗[/bold red] Tests failed: {result['failed']}")
        
        if coverage:
            console.print(f"[bold]Coverage:[/bold] {result['coverage']}%")
            
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def init(
    path: Path = typer.Argument(Path.cwd(), help="Project directory"),
) -> None:
    """Initialize AutoGen Enterprise configuration in existing project."""
    console.print("[bold blue]Initializing AutoGen Enterprise configuration...[/bold blue]")
    
    try:
        config = ProjectConfig.create_default(path)
        config.save(path / "autogen-enterprise.yaml")
        
        console.print(f"[bold green]✓[/bold green] Configuration created: autogen-enterprise.yaml")
        console.print("\n[bold]Edit the configuration file to customize your project.[/bold]")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@app.command()
def version() -> None:
    """Show version information."""
    from autogen_enterprise import __version__
    
    console.print(f"[bold]AutoGen Enterprise Builder[/bold] version {__version__}")


if __name__ == "__main__":
    app()

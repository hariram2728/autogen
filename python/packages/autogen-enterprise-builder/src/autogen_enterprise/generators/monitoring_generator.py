"""Monitoring and observability configuration generator."""

from pathlib import Path
from autogen_enterprise.core.project import Project


class MonitoringGenerator:
    """Generates monitoring and observability configurations."""
    
    def generate(self, project: Project) -> None:
        """Generate monitoring configuration.
        
        Args:
            project: Project instance
        """
        monitoring_dir = project.path / "monitoring"
        monitoring_dir.mkdir(parents=True, exist_ok=True)
        
        self._generate_prometheus(monitoring_dir, project)
        self._generate_grafana(monitoring_dir, project)
        self._generate_logging(monitoring_dir, project)
        self._generate_tracing(monitoring_dir, project)
    
    def _generate_prometheus(self, monitoring_dir: Path, project: Project) -> None:
        """Generate Prometheus configuration."""
        prometheus_content = f"""global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    cluster: 'production'
    project: '{project.config.name}'

alerting:
  alertmanagers:
    - static_configs:
        - targets:
            - alertmanager:9093

rule_files:
  - 'alerts.yml'

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: '{project.config.name}'
    kubernetes_sd_configs:
      - role: pod
        namespaces:
          names:
            - {project.config.name}
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: true
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
        action: replace
        target_label: __metrics_path__
        regex: (.+)
      - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
        action: replace
        regex: ([^:]+)(?::\\d+)?;(\\d+)
        replacement: $1:$2
        target_label: __address__
"""
        (monitoring_dir / "prometheus.yml").write_text(prometheus_content)
        
        # Alerts configuration
        alerts_content = f"""groups:
  - name: {project.config.name}_alerts
    interval: 30s
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{{status=~"5.."}}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{{{ $value }}}} for {{{{ $labels.instance }}}}"

      - alert: HighLatency
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High latency detected"
          description: "95th percentile latency is {{{{ $value }}}}s"

      - alert: PodDown
        expr: up{{job="{project.config.name}"}} == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Pod is down"
          description: "{{{{ $labels.instance }}}} has been down for more than 2 minutes"

      - alert: HighMemoryUsage
        expr: container_memory_usage_bytes / container_spec_memory_limit_bytes > 0.9
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage"
          description: "Memory usage is {{{{ $value | humanizePercentage }}}} for {{{{ $labels.pod }}}}"

      - alert: HighCPUUsage
        expr: rate(container_cpu_usage_seconds_total[5m]) > 0.8
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High CPU usage"
          description: "CPU usage is {{{{ $value | humanizePercentage }}}} for {{{{ $labels.pod }}}}"
"""
        (monitoring_dir / "alerts.yml").write_text(alerts_content)
    
    def _generate_grafana(self, monitoring_dir: Path, project: Project) -> None:
        """Generate Grafana dashboards."""
        grafana_dir = monitoring_dir / "grafana"
        grafana_dir.mkdir(exist_ok=True)
        
        dashboard_content = f"""{{
  "dashboard": {{
    "title": "{project.config.name} - Overview",
    "tags": ["autogen", "enterprise"],
    "timezone": "browser",
    "panels": [
      {{
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {{
            "expr": "rate(http_requests_total{{job=\\"{project.config.name}\\"}}[5m])",
            "legendFormat": "{{{{method}}}} {{{{path}}}}"
          }}
        ]
      }},
      {{
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {{
            "expr": "rate(http_requests_total{{job=\\"{project.config.name}\\",status=~\\"5..\\"}}[5m])",
            "legendFormat": "{{{{status}}}}"
          }}
        ]
      }},
      {{
        "title": "Response Time (p95)",
        "type": "graph",
        "targets": [
          {{
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{{job=\\"{project.config.name}\\"}}[5m]))",
            "legendFormat": "p95"
          }}
        ]
      }},
      {{
        "title": "CPU Usage",
        "type": "graph",
        "targets": [
          {{
            "expr": "rate(container_cpu_usage_seconds_total{{pod=~\\"{project.config.name}.*\\"}}[5m])",
            "legendFormat": "{{{{pod}}}}"
          }}
        ]
      }},
      {{
        "title": "Memory Usage",
        "type": "graph",
        "targets": [
          {{
            "expr": "container_memory_usage_bytes{{pod=~\\"{project.config.name}.*\\"}}",
            "legendFormat": "{{{{pod}}}}"
          }}
        ]
      }}
    ]
  }}
}}
"""
        (grafana_dir / "dashboard.json").write_text(dashboard_content)
    
    def _generate_logging(self, monitoring_dir: Path, project: Project) -> None:
        """Generate logging configuration."""
        logging_content = f"""version: 1
disable_existing_loggers: false

formatters:
  json:
    class: pythonjsonlogger.jsonlogger.JsonFormatter
    format: '%(asctime)s %(name)s %(levelname)s %(message)s'
  
  standard:
    format: '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: json
    stream: ext://sys.stdout
  
  file:
    class: logging.handlers.RotatingFileHandler
    level: INFO
    formatter: json
    filename: /var/log/{project.config.name}/app.log
    maxBytes: 10485760  # 10MB
    backupCount: 10
  
  error_file:
    class: logging.handlers.RotatingFileHandler
    level: ERROR
    formatter: json
    filename: /var/log/{project.config.name}/error.log
    maxBytes: 10485760
    backupCount: 10

loggers:
  {project.config.name.replace('-', '_')}:
    level: INFO
    handlers: [console, file, error_file]
    propagate: false
  
  uvicorn:
    level: INFO
    handlers: [console]
    propagate: false

root:
  level: INFO
  handlers: [console, file]
"""
        (monitoring_dir / "logging.yaml").write_text(logging_content)
    
    def _generate_tracing(self, monitoring_dir: Path, project: Project) -> None:
        """Generate tracing configuration."""
        tracing_content = f"""# OpenTelemetry Configuration
service:
  name: {project.config.name}
  version: {project.config.version}

exporters:
  otlp:
    endpoint: "http://jaeger:4317"
    insecure: true
  
  prometheus:
    endpoint: "0.0.0.0:8889"

receivers:
  otlp:
    protocols:
      grpc:
        endpoint: "0.0.0.0:4317"
      http:
        endpoint: "0.0.0.0:4318"

processors:
  batch:
    timeout: 10s
    send_batch_size: 1024
  
  resource:
    attributes:
      - key: service.name
        value: {project.config.name}
        action: upsert
      - key: deployment.environment
        value: production
        action: upsert

extensions:
  health_check:
    endpoint: "0.0.0.0:13133"
  
  pprof:
    endpoint: "0.0.0.0:1777"

service:
  extensions: [health_check, pprof]
  pipelines:
    traces:
      receivers: [otlp]
      processors: [batch, resource]
      exporters: [otlp]
    
    metrics:
      receivers: [otlp]
      processors: [batch, resource]
      exporters: [prometheus]
"""
        (monitoring_dir / "otel-config.yaml").write_text(tracing_content)

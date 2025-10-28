"""Kubernetes configuration generator."""

from pathlib import Path
from autogen_enterprise.core.project import Project


class KubernetesGenerator:
    """Generates Kubernetes manifests."""
    
    def generate(self, project: Project) -> None:
        """Generate Kubernetes configuration.
        
        Args:
            project: Project instance
        """
        k8s_dir = project.deployment_dir / "kubernetes"
        k8s_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate namespace
        namespace_content = f"""apiVersion: v1
kind: Namespace
metadata:
  name: {project.config.name}
  labels:
    name: {project.config.name}
    environment: production
"""
        (k8s_dir / "namespace.yaml").write_text(namespace_content)
        
        # Generate deployment
        deployment_content = f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {project.config.name}
  namespace: {project.config.name}
  labels:
    app: {project.config.name}
spec:
  replicas: {project.config.deployment.replicas}
  selector:
    matchLabels:
      app: {project.config.name}
  template:
    metadata:
      labels:
        app: {project.config.name}
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8000"
        prometheus.io/path: "/metrics"
    spec:
      containers:
      - name: app
        image: {project.config.name}:latest
        imagePullPolicy: Always
        ports:
        - containerPort: 8000
          name: http
          protocol: TCP
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: LOG_LEVEL
          value: "info"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: {project.config.name}-secrets
              key: database-url
        resources:
          requests:
            cpu: {project.config.deployment.resources.cpu}
            memory: {project.config.deployment.resources.memory}
          limits:
            cpu: {project.config.deployment.resources.cpu}
            memory: {project.config.deployment.resources.memory}
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
        securityContext:
          runAsNonRoot: true
          runAsUser: 1000
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: true
      restartPolicy: Always
"""
        (k8s_dir / "deployment.yaml").write_text(deployment_content)
        
        # Generate service
        service_content = f"""apiVersion: v1
kind: Service
metadata:
  name: {project.config.name}
  namespace: {project.config.name}
  labels:
    app: {project.config.name}
spec:
  type: ClusterIP
  ports:
  - port: 80
    targetPort: 8000
    protocol: TCP
    name: http
  selector:
    app: {project.config.name}
"""
        (k8s_dir / "service.yaml").write_text(service_content)
        
        # Generate ingress
        ingress_content = f"""apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: {project.config.name}
  namespace: {project.config.name}
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/rate-limit: "100"
spec:
  tls:
  - hosts:
    - {project.config.name}.example.com
    secretName: {project.config.name}-tls
  rules:
  - host: {project.config.name}.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: {project.config.name}
            port:
              number: 80
"""
        (k8s_dir / "ingress.yaml").write_text(ingress_content)
        
        # Generate HPA
        hpa_content = f"""apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: {project.config.name}
  namespace: {project.config.name}
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: {project.config.name}
  minReplicas: {project.config.deployment.min_replicas}
  maxReplicas: {project.config.deployment.max_replicas}
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
"""
        (k8s_dir / "hpa.yaml").write_text(hpa_content)
        
        # Generate ConfigMap
        configmap_content = f"""apiVersion: v1
kind: ConfigMap
metadata:
  name: {project.config.name}-config
  namespace: {project.config.name}
data:
  app.yaml: |
    environment: production
    log_level: info
    features:
      rate_limiting: true
      caching: true
      tracing: true
"""
        (k8s_dir / "configmap.yaml").write_text(configmap_content)
        
        # Generate Secret template
        secret_content = f"""apiVersion: v1
kind: Secret
metadata:
  name: {project.config.name}-secrets
  namespace: {project.config.name}
type: Opaque
stringData:
  database-url: "postgresql://user:password@postgres:5432/db"
  redis-url: "redis://redis:6379/0"
  api-key: "changeme"
  jwt-secret: "changeme"
"""
        (k8s_dir / "secret.yaml.template").write_text(secret_content)

"""Metrics viewing utilities."""

from typing import Any, Dict, Optional


class MetricsViewer:
    """Views application metrics."""
    
    def get_metrics(self, service: Optional[str] = None) -> Dict[str, Any]:
        """Get metrics.
        
        Args:
            service: Service name to filter metrics
            
        Returns:
            Dictionary of metrics
        """
        # Implementation would connect to metrics backend
        return {
            "requests_per_second": 100,
            "error_rate": 0.01,
            "p95_latency_ms": 150,
            "cpu_usage_percent": 45,
            "memory_usage_mb": 512,
        }
    
    def open_dashboard(self) -> str:
        """Open metrics dashboard.
        
        Returns:
            Dashboard URL
        """
        return "http://localhost:3000/d/overview"

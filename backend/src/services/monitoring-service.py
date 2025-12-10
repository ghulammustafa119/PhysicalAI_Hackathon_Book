"""
Monitoring service for application metrics and health checks
"""

import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from src.services.database-service import database_service
from src.services.qdrant-service import qdrant_service


@dataclass
class HealthStatus:
    """Data class for health check results"""
    status: str  # 'healthy', 'degraded', 'unhealthy'
    timestamp: datetime
    checks: Dict[str, Any]
    message: Optional[str] = None


class MonitoringService:
    """
    Service class for application monitoring and health checks
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def run_health_check(self) -> HealthStatus:
        """
        Run comprehensive health check for the application
        """
        start_time = time.time()
        checks = {}

        # Check database connectivity
        try:
            db_healthy = database_service.run_health_check()
            checks['database'] = {
                'status': 'healthy' if db_healthy else 'unhealthy',
                'response_time': time.time() - start_time
            }
        except Exception as e:
            checks['database'] = {
                'status': 'unhealthy',
                'error': str(e),
                'response_time': time.time() - start_time
            }

        # Check Qdrant connectivity
        try:
            # Try a simple operation to test Qdrant connection
            qdrant_healthy = qdrant_service.ensure_collection_exists()
            checks['qdrant'] = {
                'status': 'healthy' if qdrant_healthy else 'unhealthy',
                'response_time': time.time() - start_time
            }
        except Exception as e:
            checks['qdrant'] = {
                'status': 'unhealthy',
                'error': str(e),
                'response_time': time.time() - start_time
            }

        # Determine overall status
        overall_status = 'healthy'
        messages = []

        for service, check in checks.items():
            if check['status'] == 'unhealthy':
                overall_status = 'unhealthy'
                messages.append(f"{service} is unhealthy")
            elif check['status'] == 'degraded' and overall_status == 'healthy':
                overall_status = 'degraded'

        # Calculate total response time
        total_response_time = time.time() - start_time

        return HealthStatus(
            status=overall_status,
            timestamp=datetime.utcnow(),
            checks=checks,
            message='; '.join(messages) if messages else f"All services healthy (response time: {total_response_time:.3f}s)"
        )

    def get_system_metrics(self) -> Dict[str, Any]:
        """
        Get system metrics for monitoring
        """
        metrics = {
            'timestamp': datetime.utcnow().isoformat(),
            'database': {
                'pool_stats': database_service.get_connection_stats()
            },
            'qdrant': {
                'collection_name': qdrant_service.collection_name,
                'vector_size': qdrant_service.vector_size
            }
        }

        return metrics

    def log_metric(self, name: str, value: Any, tags: Optional[Dict[str, str]] = None):
        """
        Log a metric in a structured format
        """
        self.logger.info(
            "Metric recorded",
            extra={
                'metric_name': name,
                'metric_value': value,
                'tags': tags or {},
                'timestamp': datetime.utcnow().isoformat()
            }
        )

    def start_monitoring_loop(self):
        """
        Start a monitoring loop to periodically check system health
        """
        self.logger.info("Starting monitoring loop")
        while True:
            try:
                health = self.run_health_check()
                self.logger.info(
                    f"Health check completed: {health.status}",
                    extra={
                        'health_status': health.status,
                        'checks': health.checks,
                        'timestamp': health.timestamp.isoformat()
                    }
                )

                # Sleep for 30 seconds before next check
                time.sleep(30)
            except KeyboardInterrupt:
                self.logger.info("Monitoring loop stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(30)  # Wait before retrying


# Singleton instance
monitoring_service = MonitoringService()
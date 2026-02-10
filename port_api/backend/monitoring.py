from datetime import datetime
from typing import Dict, List
from collections import defaultdict, deque
import time
from dataclasses import dataclass, field
import threading


@dataclass
class Metrics:
    """Container for application metrics"""
    
    # Request metrics
    total_requests: int = 0
    requests_by_endpoint: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    requests_by_status: Dict[int, int] = field(default_factory=lambda: defaultdict(int))
    
    # Response time metrics (store last 1000 for percentile calculation)
    response_times: deque = field(default_factory=lambda: deque(maxlen=1000))
    response_times_by_endpoint: Dict[str, deque] = field(
        default_factory=lambda: defaultdict(lambda: deque(maxlen=100))
    )
    
    # Error metrics
    total_errors: int = 0
    errors_by_type: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    
    # Database metrics
    db_queries: int = 0
    db_query_times: deque = field(default_factory=lambda: deque(maxlen=1000))
    db_errors: int = 0
    
    # Uptime
    start_time: datetime = field(default_factory=datetime.utcnow)
    
    # Thread safety
    _lock: threading.Lock = field(default_factory=threading.Lock)
    
    def record_request(self, endpoint: str, status_code: int, response_time_ms: float):
        """Record a request metric"""
        with self._lock:
            self.total_requests += 1
            self.requests_by_endpoint[endpoint] += 1
            self.requests_by_status[status_code] += 1
            self.response_times.append(response_time_ms)
            self.response_times_by_endpoint[endpoint].append(response_time_ms)
    
    def record_error(self, error_type: str):
        """Record an error metric"""
        with self._lock:
            self.total_errors += 1
            self.errors_by_type[error_type] += 1
    
    def record_db_query(self, query_time_ms: float, error: bool = False):
        """Record a database query metric"""
        with self._lock:
            self.db_queries += 1
            self.db_query_times.append(query_time_ms)
            if error:
                self.db_errors += 1
    
    def get_percentile(self, values: List[float], percentile: int) -> float:
        """Calculate percentile from a list of values"""
        if not values:
            return 0.0
        sorted_values = sorted(values)
        index = int(len(sorted_values) * (percentile / 100))
        return sorted_values[min(index, len(sorted_values) - 1)]
    
    def get_metrics_summary(self) -> Dict:
        """Get a summary of all metrics"""
        with self._lock:
            uptime_seconds = (datetime.utcnow() - self.start_time).total_seconds()
            response_times_list = list(self.response_times)
            db_query_times_list = list(self.db_query_times)
            
            return {
                "uptime_seconds": round(uptime_seconds, 2),
                "requests": {
                    "total": self.total_requests,
                    "by_endpoint": dict(self.requests_by_endpoint),
                    "by_status": dict(self.requests_by_status),
                    "rate_per_minute": round(self.total_requests / (uptime_seconds / 60), 2) if uptime_seconds > 0 else 0,
                },
                "response_time_ms": {
                    "p50": round(self.get_percentile(response_times_list, 50), 2),
                    "p95": round(self.get_percentile(response_times_list, 95), 2),
                    "p99": round(self.get_percentile(response_times_list, 99), 2),
                    "avg": round(sum(response_times_list) / len(response_times_list), 2) if response_times_list else 0,
                    "min": round(min(response_times_list), 2) if response_times_list else 0,
                    "max": round(max(response_times_list), 2) if response_times_list else 0,
                },
                "errors": {
                    "total": self.total_errors,
                    "by_type": dict(self.errors_by_type),
                    "error_rate": round(self.total_errors / self.total_requests * 100, 2) if self.total_requests > 0 else 0,
                },
                "database": {
                    "total_queries": self.db_queries,
                    "total_errors": self.db_errors,
                    "error_rate": round(self.db_errors / self.db_queries * 100, 2) if self.db_queries > 0 else 0,
                    "query_time_ms": {
                        "p50": round(self.get_percentile(db_query_times_list, 50), 2),
                        "p95": round(self.get_percentile(db_query_times_list, 95), 2),
                        "p99": round(self.get_percentile(db_query_times_list, 99), 2),
                        "avg": round(sum(db_query_times_list) / len(db_query_times_list), 2) if db_query_times_list else 0,
                    }
                }
            }
    
    def get_prometheus_metrics(self) -> str:
        """Get metrics in Prometheus format"""
        with self._lock:
            uptime_seconds = (datetime.utcnow() - self.start_time).total_seconds()
            response_times_list = list(self.response_times)
            
            lines = [
                "# HELP port_api_uptime_seconds Time since the application started",
                "# TYPE port_api_uptime_seconds gauge",
                f"port_api_uptime_seconds {round(uptime_seconds, 2)}",
                "",
                "# HELP port_api_requests_total Total number of HTTP requests",
                "# TYPE port_api_requests_total counter",
                f"port_api_requests_total {self.total_requests}",
                "",
                "# HELP port_api_requests_by_endpoint Total requests by endpoint",
                "# TYPE port_api_requests_by_endpoint counter",
            ]
            
            for endpoint, count in self.requests_by_endpoint.items():
                lines.append(f'port_api_requests_by_endpoint{{endpoint="{endpoint}"}} {count}')
            
            lines.extend([
                "",
                "# HELP port_api_requests_by_status Total requests by status code",
                "# TYPE port_api_requests_by_status counter",
            ])
            
            for status, count in self.requests_by_status.items():
                lines.append(f'port_api_requests_by_status{{status="{status}"}} {count}')
            
            lines.extend([
                "",
                "# HELP port_api_response_time_ms Response time in milliseconds",
                "# TYPE port_api_response_time_ms summary",
            ])
            
            if response_times_list:
                lines.append(f"port_api_response_time_ms{{quantile=\"0.5\"}} {round(self.get_percentile(response_times_list, 50), 2)}")
                lines.append(f"port_api_response_time_ms{{quantile=\"0.95\"}} {round(self.get_percentile(response_times_list, 95), 2)}")
                lines.append(f"port_api_response_time_ms{{quantile=\"0.99\"}} {round(self.get_percentile(response_times_list, 99), 2)}")
            
            lines.extend([
                "",
                "# HELP port_api_errors_total Total number of errors",
                "# TYPE port_api_errors_total counter",
                f"port_api_errors_total {self.total_errors}",
                "",
                "# HELP port_api_db_queries_total Total number of database queries",
                "# TYPE port_api_db_queries_total counter",
                f"port_api_db_queries_total {self.db_queries}",
                "",
                "# HELP port_api_db_errors_total Total number of database errors",
                "# TYPE port_api_db_errors_total counter",
                f"port_api_db_errors_total {self.db_errors}",
            ])
            
            return "\n".join(lines)


# Global metrics instance
metrics = Metrics()


def get_metrics() -> Metrics:
    """Get the global metrics instance"""
    return metrics

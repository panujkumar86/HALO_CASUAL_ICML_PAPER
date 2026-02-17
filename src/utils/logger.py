"""
Structured Logging with Security and Performance Monitoring
"""
import logging
import structlog
from typing import Any
from src.config.settings import settings


def setup_logging():
    """Configure structured logging"""
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.set_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer() if settings.LOG_FORMAT == "json" 
            else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelName(settings.LOG_LEVEL)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    return structlog.get_logger()


logger = setup_logging()


def log_security_event(event_type: str, details: dict[str, Any], severity: str = "warning"):
    """Log security-related events"""
    logger.bind(
        event_type="security",
        security_event=event_type,
        severity=severity
    ).warning("Security event", **details)


def log_performance(operation: str, duration_ms: float, metadata: dict[str, Any] = None):
    """Log performance metrics"""
    logger.bind(
        event_type="performance",
        operation=operation,
        duration_ms=duration_ms
    ).info("Performance metric", **(metadata or {}))


def log_error(error: Exception, context: dict[str, Any] = None):
    """Log errors with context"""
    logger.bind(
        event_type="error",
        error_type=type(error).__name__,
        error_message=str(error)
    ).error("Error occurred", **(context or {}), exc_info=True)

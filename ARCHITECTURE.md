System Architecture

Overview

Production-ready causal discovery platform implementing best practices from "The Landscape of Causal Discovery Data" paper.

Architecture Diagram

The system follows a layered architecture. At the top is a load balancer that distributes traffic across multiple API instances. The API layer runs FastAPI servers that handle authentication, rate limiting, and request validation. Below that is the worker layer with Celery workers for async task processing. The data layer consists of Redis for caching and PostgreSQL for persistent storage. Finally, Prometheus and Grafana provide monitoring and visualization.

Components

API Layer (FastAPI)

Purpose: REST API for causal discovery

Features:
API key authentication
Rate limiting (60 req/min per IP)
Input validation
Request logging
Security headers

Scaling: Horizontal (3+ instances)

Algorithm Layer

PC Algorithm: Constraint-based discovery
GES Algorithm: Score-based discovery
Extensible: Easy to add new algorithms
Monitoring: Performance metrics per algorithm

Worker Layer (Celery)

Purpose: Async task processing

Features:
Long-running computations
Task queuing
Retry logic
Result caching

Scaling: Horizontal (5+ workers)

Data Layer

PostgreSQL: Persistent storage for user data, results, and audit logs
Redis: In-memory cache for session management, task queue, and rate limiting

Monitoring Layer

Prometheus: Metrics collection for request latency, error rates, and resource usage
Grafana: Visualization with real-time dashboards and alerts

Security Architecture

Defense in Depth

Network Layer: Firewall rules, VPC isolation, DDoS protection

Application Layer: API key authentication, rate limiting, input sanitization, SQL injection prevention

Data Layer: Encrypted connections, encrypted at rest, access control, audit logging

Container Layer: Non-root user, read-only filesystem, resource limits, security scanning

Performance Optimization

Caching Strategy

L1: In-memory (Redis)
L2: Database query cache
L3: CDN for static assets

Computation Optimization

Parallel Processing: Multi-core utilization
Batch Processing: Group similar requests
Lazy Loading: Load data on demand
Result Caching: Cache expensive computations

Fault Tolerance

High Availability

API: 3+ replicas with load balancing
Workers: 5+ replicas with auto-scaling
Database: Master-replica setup
Redis: Sentinel for failover

Error Handling

Graceful Degradation: Fallback to simpler algorithms
Circuit Breaker: Prevent cascade failures
Retry Logic: Exponential backoff
Dead Letter Queue: Handle failed tasks

Monitoring and Alerts

Health Checks: Every 30 seconds
Error Rate: Alert if over 1%
Latency: Alert if p99 over 5s
Resource Usage: Alert if over 80%

Data Flow

Discovery Request Flow

Client sends request to API with API key
API validates input
API checks rate limit
API queues task if large
Worker processes algorithm
Worker stores result
API returns response

Evaluation Request Flow

Client sends graphs to API
API validates graphs
API computes metrics
API returns evaluation

Scalability

Current Capacity

Requests: 1000/hour per instance
Variables: Up to 1000
Samples: Up to 100,000
Concurrent Users: 100+

Scaling Strategies

Vertical: Increase CPU/RAM
Horizontal: Add more instances
Distributed: Multi-region deployment
Caching: Reduce computation

Technology Stack

Language: Python 3.11
Framework: FastAPI
Algorithms: causal-learn, pgmpy
Database: PostgreSQL 15
Cache: Redis 7
Queue: Celery
Monitoring: Prometheus + Grafana
Container: Docker + Docker Compose
Orchestration: Kubernetes (optional)

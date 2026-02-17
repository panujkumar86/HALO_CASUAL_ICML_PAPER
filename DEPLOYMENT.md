Deployment Guide

Production Deployment Checklist

Security Setup

Generate secure secret key:
python -c "import secrets; print(secrets.token_urlsafe(32))"

Copy and configure environment:
cp .env.example .env
(Edit .env with your secure values)

Docker Deployment

Build and start all services:
docker-compose up -d

Check service health:
docker-compose ps

View logs:
docker-compose logs -f api

Database Migration

Run database migrations:
docker-compose exec api alembic upgrade head

Monitoring Setup

Prometheus: http://localhost:9090
Grafana: http://localhost:3000 (admin/your-password)

API Testing

Health check:
curl http://localhost:8000/health

Test discovery (with API key):
curl -X POST http://localhost:8000/api/v1/discover \
  -H "X-API-Key: sk-your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "data": [[1,2,3],[4,5,6],[7,8,9]],
    "algorithm": "pc"
  }'

Scaling

Horizontal Scaling

Scale API workers:
docker-compose up -d --scale api=3

Scale Celery workers:
docker-compose up -d --scale worker=5

Load Balancing

Use nginx or cloud load balancer. Configure upstream servers and proxy pass to distribute traffic across multiple API instances.

Security Hardening

Enable HTTPS: Use Let's Encrypt or cloud SSL
Firewall Rules: Restrict access to necessary ports
API Key Rotation: Implement key rotation policy
Rate Limiting: Adjust based on usage patterns
Monitoring: Set up alerts for suspicious activity

Backup Strategy

Backup database:
docker-compose exec db pg_dump -U postgres causal_discovery > backup.sql

Backup results:
tar -czf results_backup.tar.gz ./results

Troubleshooting

High Memory Usage

Reduce MAX_VARIABLES and MAX_SAMPLES
Increase worker memory limits
Enable data streaming for large datasets

Slow Performance

Check Prometheus metrics
Scale workers horizontally
Optimize algorithm parameters
Enable caching

Connection Issues

Check network configuration
Verify firewall rules
Check service health: docker-compose ps

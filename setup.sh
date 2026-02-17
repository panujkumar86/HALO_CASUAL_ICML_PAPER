#!/bin/bash
# Setup script for Causal Discovery Platform

set -e

echo "🔬 Causal Discovery Platform - Setup Script"
echo "==========================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo "❌ Python 3.11+ required. Found: $python_version"
    exit 1
fi
echo "✅ Python $python_version"

# Check Docker
echo ""
echo "📋 Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi
echo "✅ Docker $(docker --version | awk '{print $3}')"

# Check Docker Compose
echo ""
echo "📋 Checking Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose first."
    exit 1
fi
echo "✅ Docker Compose $(docker-compose --version | awk '{print $4}')"

# Create .env file
echo ""
echo "🔐 Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    
    # Generate secure secret key
    secret_key=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    sed -i.bak "s/your-secret-key-min-32-characters-long-change-this/$secret_key/" .env
    
    # Generate secure passwords
    db_password=$(python3 -c "import secrets; print(secrets.token_urlsafe(16))")
    redis_password=$(python3 -c "import secrets; print(secrets.token_urlsafe(16))")
    grafana_password=$(python3 -c "import secrets; print(secrets.token_urlsafe(16))")
    
    sed -i.bak "s/your-secure-database-password/$db_password/g" .env
    sed -i.bak "s/your-secure-redis-password/$redis_password/g" .env
    sed -i.bak "s/your-secure-grafana-password/$grafana_password/g" .env
    
    rm .env.bak
    
    echo "✅ Created .env file with secure credentials"
else
    echo "⚠️  .env file already exists, skipping..."
fi

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p data cache results logs
echo "✅ Directories created"

# Install Python dependencies (optional, for local development)
echo ""
read -p "📦 Install Python dependencies locally? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
    echo "✅ Dependencies installed"
fi

# Build Docker images
echo ""
read -p "🐳 Build Docker images? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Building Docker images..."
    docker-compose build
    echo "✅ Docker images built"
fi

# Start services
echo ""
read -p "🚀 Start services now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Starting services..."
    docker-compose up -d
    echo "✅ Services started"
    
    echo ""
    echo "⏳ Waiting for services to be ready..."
    sleep 10
    
    # Health check
    if curl -s http://localhost:8000/health > /dev/null; then
        echo "✅ API is healthy!"
    else
        echo "⚠️  API health check failed. Check logs: docker-compose logs api"
    fi
fi

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "📊 Service URLs:"
echo "  - API:        http://localhost:8000"
echo "  - API Docs:   http://localhost:8000/docs"
echo "  - Prometheus: http://localhost:9090"
echo "  - Grafana:    http://localhost:3000"
echo ""
echo "🔑 Credentials saved in .env file"
echo ""
echo "📚 Next steps:"
echo "  1. Read USAGE_GUIDE.md for API examples"
echo "  2. Generate API key: python -c \"import secrets; print(f'sk-{secrets.token_urlsafe(32)}')\""
echo "  3. Test API: curl http://localhost:8000/health"
echo ""
echo "🛠️  Useful commands:"
echo "  - View logs:    docker-compose logs -f"
echo "  - Stop:         docker-compose down"
echo "  - Restart:      docker-compose restart"
echo "  - Run tests:    pytest tests/"
echo ""

#!/bin/bash

# 🚀 AnasFlow MVP - Quick Start Script
# This script sets up everything automatically!

echo "🚀 AnasFlow MVP - Automatic Setup"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python installed
echo "📝 Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python not installed! Please install Python 3.9+${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python installed: $(python3 --version)${NC}"

# Check if Node installed
echo "📝 Checking Node.js..."
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not installed! Please install Node 18+${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Node.js installed: $(node --version)${NC}"

# Check if PostgreSQL installed
echo "📝 Checking PostgreSQL..."
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}⚠️  PostgreSQL not found locally.${NC}"
    echo "You can either:"
    echo "  1. Install PostgreSQL locally"
    echo "  2. Use Railway.app (recommended for beginners)"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✅ PostgreSQL installed${NC}"
fi

echo ""
echo "=================================="
echo "📦 BACKEND SETUP"
echo "=================================="
echo ""

# Setup backend
cd backend

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
echo -e "${GREEN}✅ Virtual environment created${NC}"

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}"

# Install dependencies
echo "Installing Python dependencies (this may take a minute)..."
pip install -r requirements.txt -q
echo -e "${GREEN}✅ Python dependencies installed${NC}"

# Setup .env if not exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    
    # Generate secret key
    SECRET_KEY=$(openssl rand -hex 32)
    sed -i.bak "s/your-secret-key-here-change-this-in-production/$SECRET_KEY/" .env
    rm .env.bak
    
    echo -e "${GREEN}✅ .env file created${NC}"
    echo -e "${YELLOW}⚠️  Please edit backend/.env and add your DATABASE_URL${NC}"
else
    echo -e "${YELLOW}⚠️  .env already exists, skipping${NC}"
fi

echo ""
echo "=================================="
echo "⚛️  FRONTEND SETUP"
echo "=================================="
echo ""

# Setup frontend
cd ../frontend

# Install dependencies
echo "Installing Node.js dependencies (this may take a minute)..."
npm install
echo -e "${GREEN}✅ Node.js dependencies installed${NC}"

# Create .env if not exists
if [ ! -f .env ]; then
    echo "Creating frontend .env file..."
    echo "VITE_API_URL=http://localhost:8000" > .env
    echo -e "${GREEN}✅ Frontend .env created${NC}"
fi

cd ..

echo ""
echo "=================================="
echo "✅ SETUP COMPLETE!"
echo "=================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Configure database:"
echo "   Edit backend/.env and set DATABASE_URL"
echo ""
echo "2. Start backend:"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   uvicorn app.main:app --reload"
echo ""
echo "3. Start frontend (in new terminal):"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "4. Open browser:"
echo "   http://localhost:5173"
echo ""
echo "🎉 Happy coding!"
echo ""

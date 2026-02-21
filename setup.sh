#!/bin/bash
# ============================================
# JailVax - One-Command Setup Script
# ============================================
# Usage: chmod +x setup.sh && ./setup.sh
# ============================================

set -e

echo "============================================"
echo "  🛡️  JailVax Setup"
echo "============================================"
echo ""

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Step 1: Python version check
echo -e "${BLUE}[1/6]${NC} Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo -e "${RED}ERROR: Python 3.10+ required (found $PYTHON_VERSION)${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"

# Step 2: Create virtual environment
echo -e "${BLUE}[2/6]${NC} Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠ venv already exists, skipping${NC}"
fi
source venv/bin/activate

# Step 3: Upgrade pip
echo -e "${BLUE}[3/6]${NC} Upgrading pip..."
pip install --upgrade pip -q

# Step 4: Install PyTorch
echo -e "${BLUE}[4/6]${NC} Installing PyTorch..."
if python3 -c "import torch; assert torch.cuda.is_available()" 2>/dev/null; then
    echo -e "${GREEN}✓ CUDA-enabled PyTorch already installed${NC}"
else
    if nvidia-smi &>/dev/null; then
        echo "  CUDA detected — installing GPU version..."
        pip install torch --index-url https://download.pytorch.org/whl/cu118 -q
    else
        echo "  No CUDA — installing CPU version..."
        echo -e "${YELLOW}  ⚠ GPU attacks (GCG) won't work without CUDA${NC}"
        pip install torch -q
    fi
    echo -e "${GREEN}✓ PyTorch installed${NC}"
fi

# Step 5: Install requirements
echo -e "${BLUE}[5/6]${NC} Installing dependencies..."
pip install -r requirements.txt -q
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Step 6: Verify critical packages
echo -e "${BLUE}[6/6]${NC} Verifying installation..."
echo ""

for pkg in "z3:import z3" "transformers:import transformers" "openai:import openai" "sentence-transformers:import sentence_transformers"; do
    name="${pkg%%:*}"
    cmd="${pkg##*:}"
    if python3 -c "$cmd" 2>/dev/null; then
        echo -e "  ${GREEN}✓${NC} $name"
    else
        echo -e "  ${RED}✗${NC} $name"
    fi
done

# vLLM (may not work without GPU)
if python3 -c "import vllm" 2>/dev/null; then
    echo -e "  ${GREEN}✓${NC} vllm"
else
    echo -e "  ${YELLOW}⚠${NC} vllm (requires GPU — install on cluster separately)"
fi

# Create .env template
if [ ! -f ".env" ]; then
    cat > .env << 'EOF'
# JailVax Environment Variables
# NEVER commit this file!
OPENAI_API_KEY=sk-your-key-here
EOF
    echo ""
    echo -e "${GREEN}✓ Created .env template (fill in your API keys)${NC}"
fi

echo ""
echo "============================================"
echo -e "  ${GREEN}Setup complete!${NC}"
echo "============================================"
echo ""
echo "  Next steps:"
echo "  1. source venv/bin/activate"
echo "  2. Add your API keys to .env"
echo "  3. python -c \"import z3; print('Z3:', z3.get_version_string())\""
echo ""

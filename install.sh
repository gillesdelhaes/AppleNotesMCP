#!/bin/bash

# Installation script for Apple Notes MCP Server with RAG support
# This script sets up the complete environment, dependencies, and configuration

set -e  # Exit on error

echo "🍎 Apple Notes MCP Server - Full Installation"
echo "=============================================="
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Detect Python environment manager
if command -v conda &> /dev/null; then
    echo "✅ Found conda"
    USE_CONDA=true
else
    echo "ℹ️  Conda not found, will use venv"
    USE_CONDA=false
fi

# Setup Python environment
if [ "$USE_CONDA" = true ]; then
    # Conda setup
    if conda env list | grep -q "applenotes-mcp"; then
        echo "✅ Environment 'applenotes-mcp' already exists"
        ENV_EXISTS=true
    else
        echo "📦 Creating new conda environment 'applenotes-mcp' with Python 3.11..."
        conda create -n applenotes-mcp python=3.11 -y
        ENV_EXISTS=false
    fi
    
    echo "🔄 Activating conda environment..."
    source "$(conda info --base)/etc/profile.d/conda.sh"
    conda activate applenotes-mcp
else
    # venv setup
    if [ -d "applenotes-mcp" ]; then
        echo "✅ Virtual environment 'applenotes-mcp' already exists"
        ENV_EXISTS=true
    else
        echo "📦 Creating new virtual environment 'applenotes-mcp'..."
        
        # Try different Python 3 commands to find a suitable version
        if command -v python3.11 &> /dev/null; then
            echo "   Using python3.11"
            python3.11 -m venv applenotes-mcp
        elif command -v python3.12 &> /dev/null; then
            echo "   Using python3.12"
            python3.12 -m venv applenotes-mcp
        elif command -v python3.13 &> /dev/null; then
            echo "   Using python3.13"
            python3.13 -m venv applenotes-mcp
        elif command -v python3 &> /dev/null; then
            # Check if python3 is >= 3.11
            PYTHON_VERSION_CHECK=$(python3 --version 2>&1 | awk '{print $2}')
            PYTHON_MAJOR=$(echo $PYTHON_VERSION_CHECK | cut -d. -f1)
            PYTHON_MINOR=$(echo $PYTHON_VERSION_CHECK | cut -d. -f2)
            
            if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
                echo "   Using python3 (version $PYTHON_VERSION_CHECK)"
                python3 -m venv applenotes-mcp
            else
                echo "❌ Error: Python 3.11 or higher is required. Found: $PYTHON_VERSION_CHECK"
                echo "   Please install Python 3.11+ and try again."
                exit 1
            fi
        else
            echo "❌ Error: No suitable Python 3 installation found"
            echo "   Please install Python 3.11 or higher and try again."
            exit 1
        fi
        
        ENV_EXISTS=false
    fi
    
    echo "🔄 Activating virtual environment..."
    source "$SCRIPT_DIR/applenotes-mcp/bin/activate"
fi

# Verify Python version
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "✅ Python version: $PYTHON_VERSION"

# Install/upgrade dependencies
echo ""
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "🤖 Verifying embedding model..."
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')" && echo "✅ Embedding model ready" || echo "⚠️  Model will be downloaded on first use"

echo ""
echo "🧪 Testing RAG system..."
python -c "
from rag_storage import check_rag_availability
available, message = check_rag_availability()
if available:
    print('✅ RAG system is ready!')
    print(f'   {message}')
else:
    print('❌ RAG system check failed:')
    print(f'   {message}')
    exit(1)
"

# Create or verify run_server.sh
if [ -f "run_server.sh" ]; then
    echo ""
    echo "✅ Found run_server.sh"
    chmod +x run_server.sh
else
    echo ""
    echo "📝 Creating run_server.sh..."
    
    if [ "$USE_CONDA" = true ]; then
        cat > run_server.sh << 'EOF'
#!/bin/bash
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate applenotes-mcp
cd "$SCRIPT_DIR"
python applenotes_server.py
EOF
    else
        cat > run_server.sh << 'EOF'
#!/bin/bash
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$SCRIPT_DIR/applenotes-mcp/bin/activate"
cd "$SCRIPT_DIR"
python applenotes_server.py
EOF
    fi
    
    chmod +x run_server.sh
    echo "✅ Created run_server.sh"
fi

echo ""
echo "📝 Detecting MCP clients..."
echo ""

MCP_CLIENTS_FOUND=false
CLAUDE_CONFIG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
LMSTUDIO_CONFIG="$HOME/.cache/lm-studio/mcp-config.json"

# Check for Claude Desktop
if [ -d "/Applications/Claude.app" ] || [ -f "$CLAUDE_CONFIG" ]; then
    MCP_CLIENTS_FOUND=true
    echo "✅ Found Claude Desktop"
    
    if [ -f "$CLAUDE_CONFIG" ]; then
        if grep -q "applenotes" "$CLAUDE_CONFIG"; then
            echo "   ✅ Already configured"
        else
            echo "   ⚠️  Add this to: $CLAUDE_CONFIG"
            echo ""
            echo "   {"
            echo "     \"mcpServers\": {"
            echo "       \"applenotes\": {"
            echo "         \"command\": \"/bin/bash\","
            echo "         \"args\": [\"$SCRIPT_DIR/run_server.sh\"]"
            echo "       }"
            echo "     }"
            echo "   }"
        fi
    else
        echo "   ⚠️  Create config: $CLAUDE_CONFIG"
        echo ""
        echo "   {"
        echo "     \"mcpServers\": {"
        echo "       \"applenotes\": {"
        echo "         \"command\": \"/bin/bash\","
        echo "         \"args\": [\"$SCRIPT_DIR/run_server.sh\"]"
        echo "       }"
        echo "     }"
        echo "   }"
    fi
    echo ""
fi

# Check for LM Studio
if [ -d "/Applications/LM Studio.app" ] || [ -f "$LMSTUDIO_CONFIG" ]; then
    MCP_CLIENTS_FOUND=true
    echo "✅ Found LM Studio"
    
    if [ -f "$LMSTUDIO_CONFIG" ]; then
        if grep -q "applenotes" "$LMSTUDIO_CONFIG"; then
            echo "   ✅ Already configured"
        else
            echo "   ⚠️  Add this to: $LMSTUDIO_CONFIG"
            echo ""
            echo "   {"
            echo "     \"mcpServers\": {"
            echo "       \"applenotes\": {"
            echo "         \"command\": \"/bin/bash\","
            echo "         \"args\": [\"$SCRIPT_DIR/run_server.sh\"]"
            echo "       }"
            echo "     }"
            echo "   }"
        fi
    else
        echo "   ⚠️  Create config: $LMSTUDIO_CONFIG"
        echo ""
        echo "   {"
        echo "     \"mcpServers\": {"
        echo "       \"applenotes\": {"
        echo "         \"command\": \"/bin/bash\","
        echo "         \"args\": [\"$SCRIPT_DIR/run_server.sh\"]"
        echo "       }"
        echo "     }"
        echo "   }"
    fi
    echo ""
fi

# Generic config if no clients found
if [ "$MCP_CLIENTS_FOUND" = false ]; then
    echo "ℹ️  No known MCP clients detected"
    echo ""
    echo "   For any MCP client, add this to its config:"
    echo ""
    echo "   {"
    echo "     \"mcpServers\": {"
    echo "       \"applenotes\": {"
    echo "         \"command\": \"/bin/bash\","
    echo "         \"args\": [\"$SCRIPT_DIR/run_server.sh\"]"
    echo "       }"
    echo "     }"
    echo "   }"
    echo ""
    echo "   Config locations:"
    echo "   - Claude: ~/Library/Application Support/Claude/claude_desktop_config.json"
    echo "   - LM Studio: ~/.cache/lm-studio/mcp-config.json"
    echo ""
fi

echo "=============================================="
echo "✅ Installation complete!"
echo "=============================================="
echo ""
echo "Summary:"
echo "  ✅ Environment: $(if [ "$USE_CONDA" = true ]; then echo "conda"; else echo "venv"; fi) (applenotes-mcp)"
echo "  ✅ Python: $PYTHON_VERSION"
echo "  ✅ Dependencies: MCP + RAG"
echo "  ✅ Launch script: run_server.sh"
echo ""
echo "Next steps:"
echo "  1. Configure your MCP client (see above)"
echo "  2. Restart your MCP client"
echo "  3. Test: 'List all my notes'"
echo "  4. Test RAG: 'Show me RAG stats'"
echo ""
echo "📚 Documentation: README.md"
echo "=============================================="

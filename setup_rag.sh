#!/bin/bash

# Setup script for Apple Notes MCP Server with RAG support
# This script helps you install and configure the server

set -e  # Exit on error

echo "🍎 Apple Notes MCP Server - RAG Setup"
echo "======================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Detect Python environment
if command -v conda &> /dev/null; then
    echo "✅ Found conda"
    USE_CONDA=true
else
    echo "ℹ️  Conda not found, will use venv"
    USE_CONDA=false
fi

# Check if environment already exists
if [ "$USE_CONDA" = true ]; then
    if conda env list | grep -q "applenotes-mcp"; then
        echo "✅ Environment 'applenotes-mcp' already exists"
        ENV_EXISTS=true
    else
        echo "📦 Creating new conda environment 'applenotes-mcp'"
        conda create -n applenotes-mcp python=3.11 -y
        ENV_EXISTS=false
    fi
    
    echo "🔄 Activating environment..."
    source "$(conda info --base)/etc/profile.d/conda.sh"
    conda activate applenotes-mcp
else
    if [ -d "applenotes-mcp" ]; then
        echo "✅ Virtual environment 'applenotes-mcp' already exists"
        ENV_EXISTS=true
    else
        echo "📦 Creating new virtual environment 'applenotes-mcp'"
        python3.11 -m venv applenotes-mcp
        ENV_EXISTS=false
    fi
    
    echo "🔄 Activating environment..."
    source applenotes-mcp/bin/activate
fi

# Install/upgrade dependencies
echo ""
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Download embedding model (this happens automatically on first use, but we can verify)
echo ""
echo "🤖 Verifying embedding model..."
python3 -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')" && echo "✅ Embedding model ready" || echo "⚠️  Model will be downloaded on first use"

# Create a basic test
echo ""
echo "🧪 Testing RAG system..."
python3 -c "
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

# Verify run_server.sh exists and is executable
if [ -f "run_server.sh" ]; then
    echo ""
    echo "✅ Found run_server.sh"
    chmod +x run_server.sh
    echo "   Made executable"
else
    echo ""
    echo "⚠️  run_server.sh not found. Creating it..."
    
    if [ "$USE_CONDA" = true ]; then
        cat > run_server.sh << 'EOF'
#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Activate conda environment
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate applenotes-mcp

# Run the server
cd "$SCRIPT_DIR"
python applenotes_server.py
EOF
    else
        cat > run_server.sh << 'EOF'
#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Activate virtual environment
source "$SCRIPT_DIR/applenotes-mcp/bin/activate"

# Run the server
cd "$SCRIPT_DIR"
python applenotes_server.py
EOF
    fi
    
    chmod +x run_server.sh
    echo "✅ Created run_server.sh"
fi

# Check Claude Desktop config
CLAUDE_CONFIG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"

echo ""
echo "📝 Checking Claude Desktop configuration..."

if [ -f "$CLAUDE_CONFIG" ]; then
    if grep -q "applenotes" "$CLAUDE_CONFIG"; then
        echo "✅ Claude Desktop already configured for Apple Notes MCP"
    else
        echo "⚠️  Claude Desktop config exists but Apple Notes MCP not found"
        echo ""
        echo "Add this to your config file:"
        echo "$CLAUDE_CONFIG"
        echo ""
        echo "{"
        echo "  \"mcpServers\": {"
        echo "    \"applenotes\": {"
        echo "      \"command\": \"/bin/bash\","
        echo "      \"args\": ["
        echo "        \"$SCRIPT_DIR/run_server.sh\""
        echo "      ]"
        echo "    }"
        echo "  }"
        echo "}"
    fi
else
    echo "⚠️  Claude Desktop config not found"
    echo ""
    echo "Create this file:"
    echo "$CLAUDE_CONFIG"
    echo ""
    echo "With this content:"
    echo "{"
    echo "  \"mcpServers\": {"
    echo "    \"applenotes\": {"
    echo "      \"command\": \"/bin/bash\","
    echo "      \"args\": ["
    echo "        \"$SCRIPT_DIR/run_server.sh\""
    echo "      ]"
    echo "    }"
    echo "  }"
    echo "}"
fi

echo ""
echo "======================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Make sure Claude Desktop is configured (see above)"
echo "2. Restart Claude Desktop completely"
echo "3. In Claude, try: 'Show me RAG stats'"
echo "4. Index your notes: 'Index all my notes'"
echo "5. Try a semantic search: 'Search for notes about [topic]'"
echo ""
echo "📚 For more info, see RAG_GUIDE.md"
echo "======================================"

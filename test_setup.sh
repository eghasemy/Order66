#!/bin/bash

# Test script for methylong-gui setup

echo "=========================================="
echo "methylong-gui Setup Test"
echo "=========================================="
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

# Check Python
echo -n "Checking Python 3... "
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version)
    echo -e "${GREEN}✓${NC} $VERSION"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Not found"
    ((FAILED++))
fi

# Check pip
echo -n "Checking pip... "
if command -v pip3 &> /dev/null; then
    echo -e "${GREEN}✓${NC} Found"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Not found"
    ((FAILED++))
fi

# Check Flask
echo -n "Checking Flask... "
if python3 -c "import flask" 2>/dev/null; then
    VERSION=$(python3 -c "import flask; print(flask.__version__)")
    echo -e "${GREEN}✓${NC} Version $VERSION"
    ((PASSED++))
else
    echo -e "${YELLOW}✗${NC} Not installed (run: pip3 install -r requirements.txt)"
    ((FAILED++))
fi

# Check Nextflow
echo -n "Checking Nextflow... "
if command -v nextflow &> /dev/null; then
    VERSION=$(nextflow -version 2>&1 | grep "version" | head -n 1)
    echo -e "${GREEN}✓${NC} $VERSION"
    ((PASSED++))
else
    echo -e "${YELLOW}✗${NC} Not found (pipeline will not run)"
    echo "  Install: https://www.nextflow.io/docs/latest/getstarted.html"
    ((FAILED++))
fi

# Check Docker
echo -n "Checking Docker... "
if command -v docker &> /dev/null; then
    if docker ps &> /dev/null; then
        echo -e "${GREEN}✓${NC} Running"
        ((PASSED++))
    else
        echo -e "${YELLOW}△${NC} Installed but not running"
        ((FAILED++))
    fi
else
    echo -e "${YELLOW}△${NC} Not found (optional, can use Singularity/Conda)"
fi

# Check Singularity
echo -n "Checking Singularity... "
if command -v singularity &> /dev/null; then
    VERSION=$(singularity --version)
    echo -e "${GREEN}✓${NC} $VERSION"
else
    echo -e "${YELLOW}△${NC} Not found (optional)"
fi

# Check required files
echo ""
echo "Checking project files..."

FILES=("app.py" "requirements.txt" "templates/index.html" "static/style.css" "static/script.js")
for file in "${FILES[@]}"; do
    echo -n "  $file... "
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC}"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC}"
        ((FAILED++))
    fi
done

# Create directories if needed
echo ""
echo "Checking directories..."
DIRS=("uploads" "results")
for dir in "${DIRS[@]}"; do
    echo -n "  $dir... "
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✓${NC}"
    else
        mkdir -p "$dir"
        echo -e "${YELLOW}created${NC}"
    fi
done

# Summary
echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}All critical checks passed!${NC}"
    echo ""
    echo "Ready to start:"
    echo "  ./start.sh"
    echo "  or"
    echo "  python3 app.py"
    echo ""
    echo "Then open: http://localhost:5000"
    exit 0
else
    echo -e "${YELLOW}Some checks failed. Please review above.${NC}"
    echo ""
    echo "To install Flask:"
    echo "  pip3 install -r requirements.txt"
    echo ""
    echo "To install Nextflow:"
    echo "  curl -s https://get.nextflow.io | bash"
    echo "  sudo mv nextflow /usr/local/bin/"
    exit 1
fi

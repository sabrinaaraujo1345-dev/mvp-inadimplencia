import sys
from pathlib import Path

# Permite "from modelo import ..." ao rodar pytest da raiz ou de backend/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

#!/usr/bin/env python3
"""Roda os testes das três skills."""
import subprocess, sys
from pathlib import Path

falhou = False
for pasta in sorted(Path(__file__).parent.glob("skills/*/tests")):
    print(f"\n== {pasta.parent.name}", flush=True)
    falhou |= subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(pasta)]).returncode != 0
print("Algo falhou." if falhou else "Tudo passou.")
sys.exit(falhou)

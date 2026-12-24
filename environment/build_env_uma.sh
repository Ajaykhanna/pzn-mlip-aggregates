#!/bin/bash
set -x
BASEPY=python3
ENV=$PROJECT_ROOT/envs/pzn_uma
PY=$ENV/bin/python; PIP=$ENV/bin/pip
[ -x "$PY" ] || $BASEPY -m venv $ENV
$PY -m pip install --upgrade pip setuptools wheel
if ! $PIP install torch --index-url https://download.pytorch.org/whl/cu126; then $PIP install torch --index-url https://download.pytorch.org/whl/cu124; fi
$PIP install numpy scipy ase huggingface_hub
$PIP install fairchem-core
echo "=== versions ==="
$PY -c "import torch,ase,fairchem.core as f;print('torch',torch.__version__,'fairchem',getattr(f,'__version__','?'))" 2>&1 | tail -3
echo "=== BUILD_UMA DONE $(date) ==="

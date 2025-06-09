#!/bin/bash

set -x -euo pipefail

setup_venv(){ 
python3 -m venv venv
}
if [[ ! -d "venv" ]]; then
    echo "Setting up python venv!"
    setup_venv
fi

activate_venv(){ 
source venv/bin/activate 
} 
echo "Activating Virtual Python Env!!"
activate_venv

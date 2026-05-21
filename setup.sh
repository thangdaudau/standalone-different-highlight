#!/usr/bin/env bash
set -e

echo "==> Add .NET PPA"
sudo add-apt-repository -y ppa:dotnet/backports

echo "==> Update apt"
sudo apt-get update

echo "==> Install .NET SDK 10"
sudo apt-get install -y dotnet-sdk-10.0

echo "==> pdf-diff dependencies"
sudo apt-get install python3-lxml poppler-utils

echo "==> Create Python virtual environment"
python3 -m venv .venv

echo "==> Activate virtual environment"
source .venv/bin/activate

echo "==> Upgrade pip"
pip install --upgrade pip

echo "==> Install dependencies"
pip install pdf-diff
pip install git+https://github.com/JSv4/Python-Redlines
pip install pyinstaller

echo "==> Done"
echo "Run this to activate venv:"
echo "source .venv/bin/activate"
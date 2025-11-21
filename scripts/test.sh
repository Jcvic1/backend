#!/bin/bash
set -e

echo "Running tests with coverage..."
python -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing

echo "Running linters..."

python -m black src/ tests/
python -m isort src/ tests/
python -m flake8 --extend-ignore=E501 src/ tests/
python -m mypy src/

echo "All checks passed!"

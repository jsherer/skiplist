# Makefile for SkipList project

# Python interpreter
PYTHON := env/bin/python3

# Pytest options
PYTEST_OPTS := -v --tb=short
PYTEST_COVERAGE := --cov=skiplist --cov-report=term-missing --cov-report=html

# Directories
TEST_DIR := skiplist/__tests__
SRC := skiplist

.PHONY: help test test-verbose test-coverage test-performance test-basic test-indexing test-closest test-edge clean install lint benchmark benchmark-small benchmark-large

help:
	@echo "Available targets:"
	@echo "  make test           - Run all tests"
	@echo "  make test-verbose   - Run tests with verbose output"
	@echo "  make test-coverage  - Run tests with coverage report"
	@echo "  make test-performance - Run performance benchmarks"
	@echo "  make test-basic     - Run basic operation tests only"
	@echo "  make test-indexing  - Run indexing tests only"
	@echo "  make test-closest   - Run closest/range tests only"
	@echo "  make test-edge      - Run edge case tests only"
	@echo "  make benchmark      - Run skiplist vs sorted list benchmarks"
	@echo "  make benchmark-small - Run quick benchmark with small datasets"
	@echo "  make benchmark-large - Run extensive benchmark with large datasets"
	@echo "  make clean          - Remove cache and coverage files"
	@echo "  make install        - Install test dependencies"
	@echo "  make lint           - Run code linting"

test:
	@echo "Running all tests..."
	@$(PYTHON) -m pytest $(TEST_DIR) $(PYTEST_OPTS)

test-verbose:
	@echo "Running all tests (verbose)..."
	@$(PYTHON) -m pytest $(TEST_DIR) -vv --tb=long

test-coverage:
	@echo "Running tests with coverage..."
	@$(PYTHON) -m pytest $(TEST_DIR) $(PYTEST_OPTS) $(PYTEST_COVERAGE)
	@echo "Coverage report generated in htmlcov/index.html"

test-performance:
	@echo "Running performance benchmarks..."
	@$(PYTHON) -m pytest $(TEST_DIR)/test_performance.py -v -s --tb=short

test-basic:
	@echo "Running basic operation tests..."
	@$(PYTHON) -m pytest $(TEST_DIR)/test_basic_operations.py $(PYTEST_OPTS)

test-indexing:
	@echo "Running indexing tests..."
	@$(PYTHON) -m pytest $(TEST_DIR)/test_indexing.py $(PYTEST_OPTS)

test-closest:
	@echo "Running closest and range tests..."
	@$(PYTHON) -m pytest $(TEST_DIR)/test_closest_and_range.py $(PYTEST_OPTS)

test-edge:
	@echo "Running edge case tests..."
	@$(PYTHON) -m pytest $(TEST_DIR)/test_edge_cases.py $(PYTEST_OPTS)

clean:
	@echo "Cleaning up..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "Clean complete"

install:
	@echo "Installing test dependencies..."
	@$(PYTHON) -m pip install pytest pytest-cov

lint:
	@echo "Running linting checks..."
	@$(PYTHON) -m flake8 $(SRC) $(TEST_DIR) --max-line-length=120 --ignore=E501 2>/dev/null || \
		(echo "flake8 not installed. Install with: pip install flake8" && exit 1)

benchmark:
	@echo "Running SkipList vs SortedList benchmarks..."
	@$(PYTHON) tools/benchmark.py

benchmark-small:
	@echo "Running small benchmark suite..."
	@$(PYTHON) tools/benchmark.py --small

benchmark-large:
	@echo "Running large benchmark suite (this may take a while)..."
	@$(PYTHON) tools/benchmark.py --large

# Run tests by default
.DEFAULT_GOAL := test
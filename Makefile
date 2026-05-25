.DEFAULT_GOAL := help

VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
STREAMLIT := $(VENV)/bin/streamlit

.PHONY: help venv install run freeze clean

help: ## show the available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

venv: ## create the virtual environment when it is missing
	test -d $(VENV) || python3 -m venv $(VENV)

install: venv ## install the project dependencies
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run: ## start the streamlit app
	$(STREAMLIT) run app.py

freeze: ## pin the current dependency versions
	$(PIP) freeze > requirements.txt

clean: ## remove the virtual environment and python caches
	rm -rf $(VENV)
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

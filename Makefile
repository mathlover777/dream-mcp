SHELL := /bin/bash

STAGE ?= dev
DOTENV_FILE := .env.$(STAGE)
VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

.PHONY: install run run-stdio freeze clean

$(VENV):
	python3 -m venv $(VENV)

install: $(VENV)
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt

# Run MCP server over stdio (for MCP clients)
run: install
	DOTENV_FILE=$(DOTENV_FILE) $(PY) -m dream_mcp.mcp_server

# Explicit stdio alias
run-stdio: run

freeze: install
	$(PIP) freeze > requirements.lock

clean:
	rm -rf $(VENV)


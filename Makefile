.DEFAULT_GOAL := help

SHELL := /bin/bash
ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PID_FILE := $(ROOT)/.dashboard.pid
LOG_FILE := $(ROOT)/.dashboard.log
# SecurSpaces' workspace proxy connects to services over loopback (as used by
# Knowledge Worker Agent); callers can override HOST for other environments.
HOST ?= 127.0.0.1
PORT ?= 8050

# Positional shorthand: make sim 80 40 32 -> generations, population, seed.
SIM_ARGS := $(filter-out sim,$(MAKECMDGOALS))

.PHONY: help build run stop sim

help:
	@printf '%s\n' \
	  'make build              Install dashboard dependencies' \
	  'make run                Start dashboard in the background' \
	  'make stop               Stop dashboard started with make run' \
	  'make sim 80 40 32       Run 80 generations, population 40, seed 32' \
	  'make sim HELP=1         Show genetic algorithm options'

build:
	cd "$(ROOT)" && uv sync --extra dashboard

run:
	@if [[ -f "$(PID_FILE)" ]] && kill -0 "$$(cat "$(PID_FILE)")" 2>/dev/null; then \
	  echo "Dashboard already running (PID $$(cat "$(PID_FILE)")) at http://localhost:$(PORT)/ (port $(PORT))"; \
	else \
	  cd "$(ROOT)" && nohup ./run-dashboard --host "$(HOST)" --port "$(PORT)" >"$(LOG_FILE)" 2>&1 & \
	  echo $$! > "$(PID_FILE)"; \
	  echo "Dashboard starting at http://localhost:$(PORT)/ (port $(PORT), listening on $(HOST))"; \
	  echo "Log: $(LOG_FILE)"; \
	fi

stop:
	@if [[ -f "$(PID_FILE)" ]] && kill -0 "$$(cat "$(PID_FILE)")" 2>/dev/null; then \
	  kill "$$(cat "$(PID_FILE)")"; \
	  rm -f "$(PID_FILE)"; \
	  echo 'Dashboard stopped'; \
	else \
	  rm -f "$(PID_FILE)"; \
	  echo 'No dashboard started by make run is running'; \
	fi

sim:
	@if [[ "$(HELP)" == "1" || "$(firstword $(SIM_ARGS))" == "--help" || "$(firstword $(SIM_ARGS))" == "-h" ]]; then \
	  cd "$(ROOT)" && ./run-demo --help; \
	else \
	  set -- $(SIM_ARGS); \
	  generations=$${1:-40}; population=$${2:-60}; seed=$${3:-42}; \
	  shift $$(( $# > 3 ? 3 : $# )); \
	  cd "$(ROOT)" && ./run-demo --generations "$$generations" --population "$$population" --seed "$$seed" "$$@"; \
	fi

# Numeric arguments following `sim` are parsed by make as additional goals.
%:
	@:

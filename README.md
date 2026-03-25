# Store Mockup Bot

Internal API-first baseline for generating, judging, refining, and storing constrained retail screen-placement mockups from existing store images.

## What is included

- Typed Pydantic contracts for every pipeline handoff
- Dedicated validation for supported screen, mount, and orientation combinations
- Heuristic DSPy-style reasoning modules for placement, prompting, judging, and refinement
- Mock image-edit adapter for local development without vendor APIs
- Structured QA, ranking, metadata persistence, and experiment logging
- FastAPI endpoints for running and inspecting requests

## Project layout

- `app/`: FastAPI wiring, app config, and dependency assembly
- `models/`: enums, typed schemas, and supported hardware presets
- `pipeline/`: intake, validation, scene, prompting, orchestration, refinement, and ranking
- `dspy_programs/`: DSPy-compatible signatures and baseline reasoning modules
- `image_engine/`: adapter interface plus mock, Gemini, and OpenAI adapters
- `qa/`: pass/fail rules, scoring helpers, and the baseline judge
- `storage/`: local artifact persistence, experiment logging, and Drive integration interface
- `tests/`: baseline tests for contracts, validation, QA, pipeline, API, and storage

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the API:

```bash
uvicorn app.main:app --reload
```

4. Run tests:

```bash
pytest tests
```

## API endpoints

- `POST /mockups/run`
- `GET /mockups/{request_id}`
- `GET /health`
- `GET /screen-specs`

## Current status

This repository contains the Phase 1 baseline:

- end-to-end typed pipeline
- mock image adapter
- structured QA and ranking
- local artifact persistence with a Drive client interface
- API surface ready for real adapter integration

Real Gemini/OpenAI editing and real multimodal judging are intentionally left behind adapter and judge interfaces for Phase 2.

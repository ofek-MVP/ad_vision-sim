# AGENTS.md

## Project
Build an internal API-first DSPy-based retail mockup system for generating realistic in-store screen placement visualizations from existing store photos.

This system is for in-house use only.
It does NOT send outputs to customers.
Its purpose is to generate up to 3 mockup variations, evaluate them, refine them if needed, and save approved results into Google Drive.

---

## Product Goal
The system receives:
- one input store image
- one short placement note
- manually selected screen configuration for that image

The system returns:
- up to 3 edited mockup variations
- structured QA scores
- structured failure tags
- refinement instructions
- approved outputs saved to Drive
- rejected outputs saved separately for review and learning

---

## Hard Constraints
These are non-negotiable.

The system must:
- never change store geometry
- never move objects
- never modify shelves, walls, fridges, floor, or ceiling structure
- never significantly change lighting
- only allow extremely subtle lighting adaptation if absolutely required by the editor
- never add reflection effects
- never add glow
- never add halo
- never add padding around the screen
- never make the screen look pasted, floating, or physically implausible
- preserve the original spatial realism of the scene

If any hard constraint is violated, the render must fail QA.

---

## Visual Standard
The screen should be immediately noticeable, but should not look glowing, pasted, or fake.
The screen may be slightly emphasized relative to the environment, but without glow.

Each generated screen should display an AdVision logo placeholder on the screen content.

---

## Selection Per Image
For every image, the user manually selects:
- screen size
- mount type
- orientation

These values are not inferred globally.
They are chosen separately for each image request.

---

## Allowed Screen Sizes
- 32"
- 37" stretch
- 43"

---

## Allowed Orientations
- landscape
- stretch

Portrait is not allowed.

---

## Allowed Mount Types
- flush wall mount
- wall arm mount
- ceiling mount
- gondola head mount
- fridge side mount

---

## Valid Hardware Combinations
The system must enforce these rules:

### 37" stretch
Allowed only on:
- flush wall mount
- fridge side mount

### 32"
Allowed only on:
- flush wall mount
- wall arm mount
- ceiling mount
- gondola head mount

### 43"
Allowed only on:
- flush wall mount
- wall arm mount
- ceiling mount

If an invalid combination is requested, validation must fail before generation.

---

## High-Level Architecture
Use a modular pipeline with these layers:

1. Intake Layer
2. Validation Layer
3. Scene Understanding Layer
4. Placement Resolution Layer
5. Prompt Construction Layer
6. Image Edit Adapter Layer
7. QA Judge Layer
8. Refinement Layer
9. Ranking Layer
10. Persistence Layer
11. API Layer

Do not collapse these into a monolithic script.

---

## Tech Stack
- Python
- FastAPI
- DSPy
- Pydantic
- Google Drive integration
- Gemini and/or GPT for reasoning, judging, and prompt construction
- external image-edit adapter interface

Use image edit workflows only.
Do not use image generation from scratch.

---

## Output Policy
The system should generate up to 3 candidate variations per request.

Then:
- score each variation
- rank them
- refine failed outputs up to 3 iterations maximum
- save approved outputs to the approved area
- save rejected outputs and metadata separately for analysis

---

## Google Drive Storage Policy
The system must save outputs using the user's existing hierarchy:

project/
  "פרוייקטים לביצוע"/
  "פרוייקטים שנכשלו"/
  "פרוייקטים שבוצעו"/
    <chain_name>/
      <store_name>/
        "image 1"/
        "image 2"/
        ...

Each image folder under "פרוייקטים לביצוע" contains:
- source image
- note / notes file

For each processed image, the system must also save:
- generated candidates
- approved outputs
- rejected outputs
- prompts
- judge scores
- failure reasons
- iteration metadata
- ranking metadata

Implementation detail:
Inside each image folder, create structured subfolders such as:
- input/
- candidates/
- approved/
- rejected/
- metadata/

Store metadata files such as:
- request.json
- screen_spec.json
- scene_summary.json
- placement.json
- prompts.json
- judgments.json
- ranking.json
- batch_result.json

---

## Project Structure
Create and maintain this structure:

store_mockup_bot/
  AGENTS.md
  README.md
  requirements.txt
  .env.example

  app/
    main.py
    api.py
    config.py
    dependencies.py

  models/
    enums.py
    schemas.py
    presets.py

  pipeline/
    orchestrator.py
    intake.py
    validation.py
    scene.py
    placement.py
    prompting.py
    refinement.py
    ranking.py

  dspy_programs/
    signatures.py
    modules.py
    programs.py
    metrics.py
    optimizer.py

  image_engine/
    base.py
    gemini_adapter.py
    openai_adapter.py
    mock_adapter.py

  qa/
    judge.py
    rules.py
    tags.py
    scoring.py

  storage/
    drive_client.py
    artifact_store.py
    experiment_logger.py

  data/
    local_cache/
    experiments/
    approved/
    rejected/

  tests/
    test_models.py
    test_validation.py
    test_pipeline.py
    test_judge.py
    test_storage.py

---

## Typed Data Contracts
All internal communication must use typed Pydantic models.
Do not pass loose dictionaries between internal pipeline steps.

Create these models:

### MockupRequest
- request_id: str
- image_path: str
- placement_note: str
- chain_name: str | None
- store_name: str | None
- image_folder_name: str | None
- requested_variations: int
- max_refinement_rounds: int
- screen_size: str
- mount_type: str
- orientation: str

### ScreenSpec
- spec_id: str
- screen_size: str
- orientation: str
- mount_type: str
- brightness_nits: int | None
- hardware_notes: list[str]

### SceneSummary
- camera_angle: str
- visible_surfaces: list[str]
- candidate_zones: list[str]
- obstacles: list[str]
- forbidden_regions: list[str]
- scene_notes: list[str]

### PlacementDecision
- chosen_zone: str
- reasoning: str
- confidence: float
- risk_flags: list[str]

### PromptPackage
- system_goal: str
- edit_prompt: str
- negative_prompt: str
- placement_reasoning: str
- constraints_applied: list[str]

### RenderCandidate
- candidate_id: str
- variation_index: int
- iteration: int
- image_path: str
- prompt_package: PromptPackage
- engine_name: str
- engine_metadata: dict

### JudgeResult
- passed: bool
- realism_score: float
- placement_score: float
- constraint_compliance_score: float
- client_readiness_score: float
- issues: list[str]
- reason_tags: list[str]
- summary: str

### RefinementPlan
- should_retry: bool
- new_prompt: str
- fixes: list[str]
- preserved_constraints: list[str]

### RankedCandidate
- candidate_id: str
- rank: int
- score_summary: str

### BatchResult
- request_id: str
- approved_candidates: list[RenderCandidate]
- rejected_candidates: list[RenderCandidate]
- ranked_candidates: list[RankedCandidate]
- top_candidate_id: str | None
- summary: str

---

## Enumerations
Create enums for:

### ScreenSize
- SCREEN_32
- SCREEN_37_STRETCH
- SCREEN_43

### Orientation
- LANDSCAPE
- STRETCH

### MountType
- FLUSH_WALL
- WALL_ARM
- CEILING
- GONDOLA_HEAD
- FRIDGE_SIDE

### ReasonTag
- BAD_PLACEMENT
- WRONG_SCALE
- UNREALISTIC_MOUNT
- GEOMETRY_CHANGED
- LIGHTING_CHANGED
- HALO_OR_PADDING
- REFLECTION_ADDED
- WEAK_VISIBILITY
- LOW_REALISM
- NOT_CLIENT_READY

---

## Validation Rules
Implement a dedicated validation module.

Validation must reject invalid combinations before any prompt generation.

Rules:
- 37" stretch -> only FLUSH_WALL or FRIDGE_SIDE
- 32" -> only FLUSH_WALL, WALL_ARM, CEILING, GONDOLA_HEAD
- 43" -> only FLUSH_WALL, WALL_ARM, CEILING
- portrait is forbidden

Validation must return machine-readable errors.

---

## DSPy Responsibilities
DSPy is responsible for reasoning, decomposition, and improvement.
DSPy is NOT the image renderer.

Create these DSPy signatures:

### ResolvePlacement
Inputs:
- placement_note
- scene_summary
- screen_spec
Outputs:
- chosen_zone
- reasoning
- confidence
- risk_flags

### BuildEditPrompt
Inputs:
- scene_summary
- placement_decision
- screen_spec
- hard_constraints
Outputs:
- edit_prompt
- negative_prompt
- placement_reasoning

### JudgeRender
Inputs:
- original_scene_summary
- rendered_scene_summary
- expected_placement
- hard_constraints
Outputs:
- realism_score
- placement_score
- constraint_compliance_score
- client_readiness_score
- reason_tags
- issues
- passed
- summary

### RefinePrompt
Inputs:
- previous_prompt
- judge_result
- hard_constraints
Outputs:
- new_prompt
- fixes

### RankCandidates
Inputs:
- candidate_judgments
Outputs:
- ranked_candidate_ids
- ranking_reason

---

## Scene Understanding
Implement a dedicated scene module that extracts:
- likely mounting surfaces
- shopper visibility path
- low-clearance areas
- unrealistic mounting zones
- geometry-sensitive regions

This may initially be heuristic or placeholder-based, but must return a typed SceneSummary.

---

## Prompt Construction Rules
Do not write one giant prompt inline.

Prompt construction must be component-based:
- context block
- placement block
- hardware block
- realism block
- forbidden edits block
- screen content block

Every prompt must explicitly include:
- selected screen type
- selected mount type
- selected orientation
- physical plausibility requirement
- no-geometry-change rule
- no-object-movement rule
- no-reflection rule
- no-glow / no-halo / no-padding rule
- AdVision logo placeholder requirement

---

## Image Adapter Rules
Create a base adapter interface:

edit_image(input_image_path, prompt_package, variation_index, iteration) -> RenderCandidate

Adapters:
- mock_adapter.py for development
- gemini_adapter.py as primary target
- openai_adapter.py optional secondary target

Vendor-specific payloads must remain inside adapters only.
Do not mix vendor logic into the pipeline.

---

## QA Policy
QA is mandatory.

Scoring dimensions:
- realism_score
- placement_score
- constraint_compliance_score
- client_readiness_score

Pass policy:
- realism_score >= 8.0
- placement_score >= 8.0
- constraint_compliance_score >= 9.5
- client_readiness_score >= 8.0
- any critical hard-constraint violation => automatic fail

Critical fail tags:
- GEOMETRY_CHANGED
- LIGHTING_CHANGED
- HALO_OR_PADDING
- REFLECTION_ADDED
- UNREALISTIC_MOUNT

If a critical fail tag exists, passed must be false.

---

## Refinement Policy
Refinement is allowed up to 3 rounds only.

Refinement must:
- preserve all hard constraints
- respond directly to judge issues
- not invent new placement goals
- not drift from the original note
- not become visually more aggressive if realism already failed

If after 3 rounds no candidate passes, mark request as unresolved and save all artifacts for manual review.

---

## Ranking Policy
Among passed candidates, rank by:
1. constraint_compliance_score
2. placement_score
3. realism_score
4. client_readiness_score

If no candidates pass, still return the least bad candidate only as best_available_not_approved.

---

## API Design
Use FastAPI.

Create endpoints:

### POST /mockups/run
Accept a new request and run pipeline.

### GET /mockups/{request_id}
Return status and result metadata.

### GET /health
Simple health endpoint.

### GET /screen-specs
Return allowed hardware combinations and presets.

Do not add authentication unless explicitly requested later.

---

## Logging Rules
Use structured logging only.
No print statements.

Log:
- request start
- validation outcome
- candidate generation
- judge outputs
- refinement attempts
- storage writes
- final status

Also save experiment records as JSONL.

---

## Testing Rules
Write tests for:
- model validation
- hardware combination validation
- pass/fail QA logic
- refinement stopping at 3 rounds
- ranking behavior
- storage metadata generation
- API endpoint sanity

Do not leave the baseline pipeline untested.

---

## Delivery Sequence
Implement in this exact order:

1. models/enums
2. models/schemas
3. models/presets
4. validation module
5. image adapter base interface
6. mock image adapter
7. scene summary module
8. DSPy signatures
9. DSPy modules
10. QA rules and judge
11. pipeline orchestrator
12. storage and Drive integration interface
13. FastAPI endpoints
14. tests
15. README

Do not implement optimization before the baseline pipeline works.

---

## Phase Roadmap
### Phase 1
- working end-to-end typed pipeline
- preset validation
- mock adapter
- structured QA
- API
- Drive storage interface
- metadata persistence

### Phase 2
- real Gemini image-edit adapter
- real GPT/Gemini judge interface
- reason-tag-driven refinement loop

### Phase 3
- DSPy optimization with small labeled dataset
- improved ranking
- stronger scene understanding

---

## Code Quality Rules
- Use small focused modules
- Prefer composition over giant classes
- Keep side effects at the edges
- Use docstrings for public interfaces
- Add type hints everywhere
- Keep business logic framework-agnostic where possible

---

## Important Product Context
This is not an art generator.
It is a constrained commercial mockup system for retail media visuals.

Optimize for:
- realism
- placement accuracy
- physical plausibility
- hard-constraint obedience
- repeatability
- traceability

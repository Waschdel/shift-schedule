# Architecture Overview

This document describes the technical architecture of the Shift Schedule custom component for Home Assistant.

## Directory Structure

```text
custom_components/shift_schedule/
├── __init__.py              # Integration setup and unload
├── config_flow.py           # Config flow entry point
├── const.py                 # Constants and configuration keys
├── coordinator/             # Data update coordinator package
│   ├── __init__.py          # Exports ShiftScheduleDataUpdateCoordinator
│   └── base.py              # Main coordinator class
├── data.py                  # Data classes and type definitions
├── diagnostics.py           # Diagnostic data for troubleshooting
├── entity/                  # Base entity package
│   ├── __init__.py          # Exports ShiftScheduleEntity
│   └── base.py              # Base entity class implementation
├── frontend/                # Dashboard cards
│   ├── __init__.py          # Serves the cards and loads them on dashboards
│   └── cards.js             # Week card for entering, list card for viewing; plain JavaScript, no build step
├── icons.json               # Entity and service action icons
├── manifest.json            # Integration metadata
├── services.yaml            # Service action definitions (legacy filename)
├── logic/                   # Shift model and computation, without Home Assistant
│   ├── parser.py            # Reads typed plans such as `06:00-14:00, -`
│   ├── schedule.py          # Current, next, today's and tomorrow's shift
│   └── shift.py             # Shift and shift type
├── config_flow_handler/     # Config flow implementation
│   ├── __init__.py          # Package exports
│   ├── config_flow.py       # Main config flow (user)
│   ├── options_flow.py      # Options flow
│   ├── schemas/             # probatio schemas
│   │   ├── __init__.py      # Schema exports
│   │   ├── config.py        # Config flow schemas
│   │   └── options.py       # Options flow schemas
│   └── validators/          # Input validation
│       ├── __init__.py      # Validator exports
│       └── shift_types.py   # Shift type validation
├── service_actions/         # Service action implementations
│   ├── __init__.py          # Registration in async_setup()
│   └── shifts.py            # set_shifts, delete_shifts, get_shifts
├── translations/            # Localization files
│   └── en.json              # English translations
└── <platform>/              # Platform-specific implementations
    ├── __init__.py          # Platform setup and PARALLEL_UPDATES
    └── <entity>.py          # Entity descriptions and entity class
```

`entity_utils/` and `utils/` are part of the permitted package set in
[`AGENTS.md`](../../AGENTS.md) but do not exist until something needs them — an entity helper
used by three or more entity classes, or an integration-wide utility.

`api/` is absent because nothing is fetched. `coordinator/sources/` would hold one adapter per source once the integration reads the same data from two
or more sources. Code in `logic/` can leave the integration later without being restructured first:
see [Moving code into a library](#moving-code-into-a-library).

## Core Components

### Data Update Coordinator

**Directory:** `coordinator/`

The coordinator owns the shifts of one config entry and hands the same `Schedule` to every entity.

**Core functionality:**

- Loads the shifts from Home Assistant's storage (`.storage/shift_schedule.<entry_id>`) and saves every change
- Recomputes the schedule when the shifts change, and at the next shift start, shift end, or local midnight
- Translates calendar events and typed plans into shifts, with translated errors for what cannot be entered

A shift is stored with its own start and end in UTC. A shift type is only a shortcut while entering, so changing one
leaves existing shifts alone. A shift belongs to the local day it starts on.

**Key class:** `ShiftScheduleDataUpdateCoordinator` (exported from `coordinator/__init__.py`)

There is no polling: `update_interval` is `None`, and one timer waits for the next moment the result changes.

**Design rationale:**

The coordinator is a package rather than a single file so that transform helpers, a cache or a
push listener can be added as separate modules once they are needed — each staying under the
200–400 line guideline and testable on its own.

### Computed values

An integration that derives its values from other entities' states or from the clock has no `api/`, but it keeps the
coordinator: entities still read `coordinator.data`, and nothing else changes for them. The coordinator is created
with `update_interval=None`, and its `_async_update_data` computes the first value, which
`async_config_entry_first_refresh()` needs at setup. From then on a state-change listener
(`async_track_state_change_event`) or a time listener (`async_track_point_in_utc_time`, `async_track_time_change`) —
registered through `entry.async_on_unload()` so it goes away with the entry — calls the computation in `logic/` and
passes the result to `async_set_updated_data()`.

Polling instead would recompute on a timer whether or not an input changed, and replacing the coordinator with the
listener alone would leave every entity reaching for its own copy of the inputs.

### Logic

**Directory:** `logic/`

The data model the coordinator hands to the entities, and every computation on it. No `homeassistant` import and no
I/O, so it is tested without a running instance and can be shared with another integration as a library. The
coordinator and the service actions call it; entities read its results through `coordinator.data`.

### Sources

**Directory:** `coordinator/sources/` (only with two or more sources)

When the same data comes from interchangeable sources, one adapter per source translates it into the `logic/` model
behind a single interface, so the coordinator and the entities never learn which source an entry uses. The adapters
sit beside the coordinator rather than in `api/` because they may need `hass`; the clients may not. The shape is in
[`blueprint.coordinator`](../../.agents/instructions/blueprint.coordinator.instructions.md#several-sources).

### Config Flow

**Directory:** `config_flow_handler/`

Implements the configuration UI for adding and configuring the integration. The package
is organized modularly to support complex flows without becoming monolithic.

**Structure:**

- `config_flow.py`: Main flow (user setup)
- `options_flow.py`: Options flow for post-setup configuration
- `schemas/`: probatio schemas for all forms
- `validators/`: Validation logic separated from flow logic

**Supported flows:**

- Initial user setup with validation
- Options flow for the shift types

A subentry flow goes in `config_flow_handler/subentry_flow.py` when the integration grows to
need one; see `haci-config-flow`.

**Key classes:**

- `ShiftScheduleConfigFlowHandler` (main flow)
- `ShiftScheduleOptionsFlow` (options)

### Base Entity

**Package:** `entity/`

Provides common functionality for all entities in the integration:

- Device information
- Unique ID generation
- Coordinator integration
- Availability tracking

**Key class:** `ShiftScheduleEntity` (in `entity/base.py`)

## Platform Organization

Each platform (sensor, binary_sensor, switch, etc.) follows this pattern:

```text
<platform>/
├── __init__.py              # Platform setup: async_setup_entry()
└── <entity_name>.py         # Individual entity implementation
```

Platform entities inherit from both:

1. Home Assistant platform base (e.g., `SensorEntity`)
2. `ShiftScheduleEntity` for common functionality

## Data Flow

```text
┌─────────────────┐
│  Config Entry   │ ← Created by config flow
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Coordinator   │ ← Loads shifts, recomputes on change
└────────┬────────┘
         │
         ▼
    ┌────┴────┐
    │  Data   │ ← Stored in coordinator.data
    └────┬────┘
         │
    ┌────┴────────────────┐
    │                     │
    ▼                     ▼
┌─────────┐         ┌─────────┐
│ Sensor  │         │Calendar │ ← Entities read from coordinator
└─────────┘         └─────────┘
```

## AI Agent Context

Agent-facing content is layered so each piece is loaded only when it is relevant:

| Layer                             | Loaded                      | Contains                                          |
| --------------------------------- | --------------------------- | ------------------------------------------------- |
| `AGENTS.md`                       | always                      | project identity, workflow rules, validation loop |
| `.agents/instructions/*.md`       | per touched file            | passive style rules for one file type             |
| `.agents/skills/*/SKILL.md`       | when a task matches         | active procedures for a specific kind of work     |
| `docs/development/`, `docs/user/` | when a human or agent reads | explanations, decisions, guides — this document   |

Style rules belong in `.agents/instructions/`, procedures belong in a skill, explanations belong in `docs/`.

One copy of each instruction file serves two agents: GitHub Copilot and VS Code match its `applyTo` glob string,
Claude Code matches the same patterns via `paths` (a YAML list, one pattern per item) and reaches the same files
through the `.claude/rules/instructions` symlink. Codex and OpenCode have no comparable file-triggered mechanism —
their nested `AGENTS.md` support keys off the working directory or the files read, not on file-type patterns — so
they rely on the root `AGENTS.md` plus the pointers each skill carries.

The skill catalogue, the symlink layout that makes one directory work for every agent vendor, and the rules for writing
a new skill are documented in [`.agents/skills/README.md`](../../.agents/skills/README.md).

For working with AI coding agents in this repository, see [`AI_AGENTS.md`](./AI_AGENTS.md).

## Key Design Decisions

Architectural and design decisions made during development are records in [decisions/](decisions/README.md).

## Extension Points

To add new functionality:

### Adding a New Platform

1. Create directory: `custom_components/shift_schedule/<platform>/`
2. Implement `__init__.py` with `async_setup_entry()`
3. Create entity classes inheriting from platform base + `ShiftScheduleEntity`
4. Add platform to `PLATFORMS` in `__init__.py`

### Adding a New Service Action

1. Create service action handler in `service_actions/<service_name>.py`
2. Define service action in `services.yaml` (legacy filename) with schema
3. Register service action in `__init__.py:async_setup()` (NOT `async_setup_entry`)

### Moving code into a library

Nothing here has to be a separate package from the start. When it should be — Home Assistant Core accepts only
integrations whose device and service communication is a PyPI library, and two integrations may want the same
computation — `api/` and `logic/` move out as they are: neither imports Home Assistant, and `logic/` classes carry no
class prefix to rename. The integration then lists the library in `manifest.json` → `requirements` and imports it in
place of the package.

### Modifying Data Structure

1. Update the model in `logic/`
2. Keep `Shift.from_dict` able to read what is already stored
3. Update entity property implementations to match new structure

## Testing Strategy

- **Unit tests:** Test individual functions and classes in isolation
- **Integration tests:** Test the loaded integration with frozen time
- **Fixtures:** Shared test fixtures in `tests/conftest.py`

Tests mirror the source structure under `tests/`.

## Dependencies

Core dependencies (see `manifest.json`):

- `aiohttp` - Async HTTP client
- Home Assistant 2025.7.0+ - Platform requirements

Development dependencies (see `requirements_dev.txt`, `requirements_test.txt`).

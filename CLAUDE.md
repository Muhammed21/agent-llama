# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains a Python-based multi-skill conversational agent that interfaces with a local LLaMA server (llama.cpp). The system uses a slot-filling architecture to handle different types of user requests (weather, restaurant booking, file operations, audio playback) through a unified conversational interface.

## Core Architecture

### LLM Integration (`llama.py`)

- **Server Connection**: Communicates with llama.cpp server via OpenAI-compatible API at `http://localhost:8080/v1/chat/completions`
- **Default Model**: `Qwen_Qwen3-0.6B-Q8_0` (configurable via `MODEL_NAME` constant)
- **Function**: `send_llama_chat()` handles all LLM interactions with system prompts, conversation history, temperature, and max_tokens parameters
- The server must be running locally before executing any scripts that use this module

### Multi-Skill Agent System (`home_assistant/demo_agent/agent.py`)

This is the core conversational engine with several key components:

**GenericDialog Class**: Implements slot-filling for structured information extraction
- Manages slot values and conversation state (COLLECTING → READY)
- Uses LLM to extract slot values from user messages with retry logic
- Handles both string and numeric values, converting all to strings

**MultiSkillAgent Class**: Orchestrates multiple conversation skills
- Routes user intents to appropriate skills via LLM-based classification
- Implements "smart switch" mechanism: when waiting for slot answer, determines if user is continuing current skill or switching to new one
- Tracks conversation state: `current_skill_name`, `awaiting_slot_answer`, `last_asked_slot_name`
- Resets context on commands: "reset", "annule", "annuler", "stop"

**Skill Architecture**:
- Each Skill has: name, description, list of Slots, final_answer_system_prompt, optional `on_ready` callback
- Slots define: name, description, question (asked when slot is missing)
- When all slots filled, `on_ready` handler executes or falls back to LLM response

### State Machine Patterns

**Text File Processing** (`home_assistant/agent/txt_file.py`):
- Uses State pattern with `ReadFile` and `WriteFile` states
- `FileProcessor` context switches states based on operations
- Initial state depends on file existence

**Audio Playback** (`home_assistant/agent/sound_file.py`):
- Three states: `PlayState`, `PauseState`, `StopState`
- Uses macOS `afplay` command via subprocess
- Controls playback with UNIX signals (SIGSTOP for pause, SIGCONT for resume)

**Demo State Machine** (`demo.py`):
- Demonstrates combined state management for date/city information
- Uses `CombinedState` to track multiple boolean flags
- Integrates with LLM to parse user intent from natural language into structured state

## Running the Project

### Prerequisites

1. **Start llama.cpp server**:
```bash
# From your llama.cpp directory
./llama-server --model path/to/your/model.gguf --port 8080
```

2. **Activate virtual environment**:
```bash
source venv/bin/activate
```

### Run Main Agent

```bash
python home_assistant/demo_agent/exemple_agent.py
```

This launches the interactive multi-skill assistant. Available skills:
- Weather queries (requires city + date)
- Restaurant booking (requires restaurant/type + date + time + people)
- Smalltalk (no slots)
- Audio playback (requires file_path, uses `afplay` on macOS)
- File read/write operations (requires file_path, write also needs content)

Type "quit" or "exit" to stop, "reset" to clear conversation context.

### Run Individual Demos

```bash
# State machine demo with LLM
python demo.py

# Basic LLM chat
python llama.py
```

## Key Patterns and Conventions

### LLM Prompt Engineering

- All LLM calls use structured JSON responses with explicit format instructions
- System prompts include examples when teaching complex extraction tasks
- Retry mechanism with stricter prompts when JSON parsing fails
- Temperature 0.0 for structured extraction, 0.7 for natural responses

### JSON Parsing

`parse_json_loose()` utility handles:
- Markdown code fences (```json ... ```)
- Text before/after JSON
- Fallback extraction by finding first '{' to last '}'

### Error Handling

- LLM server errors raise `RuntimeError` with descriptive messages
- 60-second timeout on all HTTP requests
- Graceful fallbacks when slot extraction fails or LLM returns unexpected format

## Important Notes

- **Language**: All prompts, responses, and user interactions are in French
- **File Paths**: Audio files in `home_assistant/agent/sounds/`, text files use absolute or relative paths
- **Platform Dependency**: Audio playback uses macOS-specific `afplay` command
- **No Tests**: Repository contains no test suite currently

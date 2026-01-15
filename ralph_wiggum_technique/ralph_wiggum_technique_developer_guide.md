# Ralph Wiggum Technique - Developer Guide

## Overview

The Ralph Wiggum Technique is a portable, automated code review and fix system. It processes assignments through a batch script loop, uses AI agents to review code for critical issues, and iteratively fixes problems until the code works correctly.

## Folder Structure

```
ralph_wiggum_technique/
├── ralph_wiggum_technique.bat   # Main batch script entry point
├── agent_handler.py             # Python script for AI integration
├── assignment.txt               # List of assignments to process
├── review.txt                   # Log of reviews and fixes
├── completed_assignments.txt    # Tracks finished assignments
└── docs/                        # Sample documentation files
    ├── README.md
    ├── CONTRIBUTING.md
    └── USAGE.md
```

## Required Project Root Files

The technique expects these files in the **parent directory** (project root):

| File | Purpose | Required |
|------|---------|----------|
| `AGENTS.md` | Core instructions for all agents | Yes |
| `CLAUDE.md` | Claude-specific instructions | When using Claude |
| `CODEX.md` | Codex-specific instructions | When using Codex |
| `GEMINI.md` | Gemini-specific instructions | When using Gemini |

## How It Works

### 1. Assignment Processing Loop

The batch script (`ralph_wiggum_technique.bat`) reads assignments from `assignment.txt` line by line:

```
FOR /F "tokens=*" %%A IN (assignment.txt) DO (
    1. Check if assignment is in completed_assignments.txt
    2. If not completed:
       a. Call agent_handler.py with selected AI agent
       b. Agent reviews all code files
       c. Agent finds critical issues
       d. Agent generates fixes
       e. Repeat until no issues remain
       f. Mark as completed
)
```

### 2. AI Agent Selection

Users select an agent at runtime:
- **codex** - Code-focused analysis (OpenAI GPT/Codex)
- **claude** - Thorough review with best practices (Anthropic Claude)
- **gemini** - Cross-file analysis (Google Gemini)

### 3. Review and Fix Cycle

The `agent_handler.py` script performs:

1. Load agent instructions from project root `.md` files
2. Scan project for code files (`.kt`, `.java`, `.py`, `.js`, etc.)
3. Build review prompt with code content
4. Call AI API for review
5. Parse response for issues and fixes
6. Apply fixes or log suggestions
7. Re-review until no critical issues remain (max 10 iterations)

## File Descriptions

### ralph_wiggum_technique.bat

Main entry point. Handles:
- User prompts for agent selection
- Validation of required files
- Assignment loop processing
- Calls Python handler for each assignment
- Updates completed_assignments.txt

Key variables:
- `SCRIPT_DIR` - Location of this folder
- `PROJECT_ROOT` - Parent directory (project root)
- `AGENT` - Selected AI agent name

### agent_handler.py

Python script for AI integration. Contains:

| Function | Purpose |
|----------|---------|
| `find_code_files()` | Discovers all code files in project |
| `load_agent_instructions()` | Reads AGENTS.md and agent-specific .md |
| `call_ai_agent()` | Routes to appropriate API |
| `call_codex_api()` | OpenAI API integration |
| `call_claude_api()` | Anthropic API integration |
| `call_gemini_api()` | Google Gemini API integration |
| `build_review_prompt()` | Constructs prompt for AI |
| `parse_review_response()` | Extracts issues from AI response |
| `apply_fixes()` | Logs or applies code fixes |
| `run_review_cycle()` | Main iterative loop |

### assignment.txt

Format: One assignment per line. Supports:
- Task description only: `Fix authentication bug`
- Task with files: `Fix login: src/auth/Login.kt`
- Comments: Lines starting with `#` are skipped
Use this file to keep the active task list for the current project, such as the car rental web app subtasks.

### review.txt

Append-only log file. Records:
- Assignment name and agent used
- Start/end timestamps
- Issues found
- Suggested fixes
- Completion status

### completed_assignments.txt

Simple list of completed assignment strings. Used to skip re-processing.

## API Configuration

### Environment Variables

Set these for API access:

```bash
# For Codex/OpenAI
set OPENAI_API_KEY=your_key_here

# For Claude
set ANTHROPIC_API_KEY=your_key_here

# For Gemini
set GOOGLE_API_KEY=your_key_here
```

### Python Dependencies

Install required libraries:

```bash
pip install openai        # For Codex
pip install anthropic     # For Claude
pip install google-generativeai  # For Gemini
```

### Optional: api_config.json

Create in this folder for persistent API key storage:

```json
{
    "openai_api_key": "sk-...",
    "anthropic_api_key": "sk-ant-...",
    "google_api_key": "..."
}
```

## Usage

### Basic Usage

1. Copy `ralph_wiggum_technique/` folder to your project root
2. Ensure project has `AGENTS.md` and agent-specific `.md` files
3. Edit `assignment.txt` with your tasks
4. Run: `ralph_wiggum_technique.bat`
5. Select an AI agent when prompted
6. Monitor progress in console and `review.txt`

### Portable Deployment

To use in a new project:

1. Copy entire `ralph_wiggum_technique/` folder
2. Create required `.md` files in project root:
   - `AGENTS.md` (required)
   - `CLAUDE.md`, `CODEX.md`, or `GEMINI.md` (for chosen agent)
3. Configure API keys as environment variables
4. Run the batch script

## Code File Types Supported

The system scans for these extensions:
- Kotlin/Java: `.kt`, `.java`
- Python: `.py`
- JavaScript: `.js`, `.jsx`, `.mjs`
- TypeScript: `.ts`, `.tsx`
- C/C++: `.c`, `.cpp`, `.h`, `.hpp`
- C#: `.cs`
- Go: `.go`
- Rust: `.rs`
- Swift: `.swift`
- Ruby: `.rb`
- PHP: `.php`

## Excluded Directories

These directories are skipped during code scanning:
- `.git`, `.gradle`, `.idea`
- `build`, `node_modules`, `dist`, `target`
- `__pycache__`, `.venv`, `venv`
- `ralph_wiggum_technique` (self-reference)

## Iteration Limits

- Maximum 10 iterations per assignment
- Each iteration re-reviews after fixes
- Stops early when no critical issues found
- Logs warning if max iterations reached

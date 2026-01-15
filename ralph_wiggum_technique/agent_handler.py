"""
Ralph Wiggum Technique - Agent Handler (Implementation Mode)
============================================================
This Python script handles AI-powered code IMPLEMENTATION and review.
It reads assignments, calls the AI to implement the task, reviews the
implementation, and fixes issues iteratively until the task is complete.

Flow:
1. Read assignment (e.g., "Create snake_game folder with index.html...")
2. Call AI to IMPLEMENT the task (create files, write code)
3. Review the implementation for issues
4. Fix any issues found
5. Repeat until no issues remain

Usage: python agent_handler.py <agent> <assignment> <project_root> <script_dir>
"""

import sys
import os
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

# ============================================================
# Configuration
# ============================================================

# Maximum review iterations to prevent infinite loops
MAX_REVIEW_ITERATIONS = 5

# Directories to exclude from scanning
EXCLUDE_DIRS = [
    '.git', '.gradle', '.idea', 'build', 'node_modules',
    '__pycache__', '.venv', 'venv', 'dist', 'target',
    'ralph_wiggum_technique'
]

# Supported code file extensions for context gathering
CODE_EXTENSIONS = [
    '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
    '.kt', '.java', '.py', '.c', '.cpp', '.h', '.hpp',
    '.cs', '.go', '.rs', '.swift', '.rb', '.php', '.md'
]


# ============================================================
# File Operations
# ============================================================

def read_file(file_path):
    """Read and return file contents."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return None


def write_file(file_path, content):
    """Write content to file, creating directories if needed."""
    try:
        # Create parent directories if they don't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  [CREATED] {file_path}")
        return True
    except Exception as e:
        print(f"  [ERROR] Writing {file_path}: {e}")
        return False


def append_to_review_log(script_dir, message):
    """Append message to review.txt log file."""
    review_file = os.path.join(script_dir, 'review.txt')
    try:
        with open(review_file, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Error appending to review log: {e}")


# ============================================================
# Context Gathering
# ============================================================

def get_existing_files_context(project_root, target_folder=None):
    """
    Get context about existing files that might be relevant.
    If target_folder is specified, focus on that folder.
    """
    context = []
    search_root = os.path.join(project_root, target_folder) if target_folder else project_root

    if not os.path.exists(search_root):
        return ""

    for root, dirs, files in os.walk(search_root):
        # Remove excluded directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in CODE_EXTENSIONS:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, project_root)
                content = read_file(full_path)
                if content and len(content) < 3000:  # Only include smaller files
                    context.append(f"\n--- EXISTING FILE: {rel_path} ---\n{content}")

    return "\n".join(context[:10])  # Limit to 10 files


def extract_target_folder(assignment):
    """Extract the target folder from the assignment text."""
    # Look for folder patterns like "snake_game/" or "snake_game/scripts/"
    patterns = [
        r'(\w+_\w+)/scripts/',
        r'(\w+_\w+)/styles/',
        r'(\w+_\w+)/',
        r'Create (\w+) folder',
        r'in (\w+_\w+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, assignment, re.IGNORECASE)
        if match:
            return match.group(1)

    return None


# ============================================================
# Agent Instructions Loading
# ============================================================

def load_agent_instructions(agent, project_root):
    """Load AGENTS.md and agent-specific .md file."""
    instructions = ""

    # Always load AGENTS.md first
    agents_md = os.path.join(project_root, 'AGENTS.md')
    if os.path.exists(agents_md):
        content = read_file(agents_md)
        if content:
            instructions += f"=== PROJECT RULES (AGENTS.md) ===\n{content}\n\n"

    # Load agent-specific file
    agent_md = os.path.join(project_root, f'{agent.upper()}.md')
    if os.path.exists(agent_md):
        content = read_file(agent_md)
        if content:
            instructions += f"=== AGENT INSTRUCTIONS ({agent.upper()}.md) ===\n{content}\n\n"

    return instructions


# ============================================================
# AI Agent Integration - Using CLI Tools
# ============================================================

def call_ai_agent_cli(agent, prompt, project_root):
    """
    Call the AI agent using the command-line interface.
    This uses claude, codex, or gemini CLI tools directly.
    """

    if agent == 'claude':
        return call_claude_cli(prompt, project_root)
    elif agent == 'codex':
        return call_codex_cli(prompt, project_root)
    elif agent == 'gemini':
        return call_gemini_cli(prompt, project_root)
    else:
        print(f"Unknown agent: {agent}, defaulting to claude")
        return call_claude_cli(prompt, project_root)


def call_claude_cli(prompt, project_root):
    """Call Claude using the claude CLI tool."""
    try:
        # Write prompt to a temp file to avoid command line length issues
        prompt_file = os.path.join(project_root, 'ralph_wiggum_technique', '.temp_prompt.txt')
        write_file(prompt_file, prompt)

        # Call claude CLI with the prompt
        result = subprocess.run(
            ['claude', '-p', prompt, '--no-input'],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        # Clean up temp file
        if os.path.exists(prompt_file):
            os.remove(prompt_file)

        if result.returncode == 0:
            return result.stdout
        else:
            print(f"Claude CLI error: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        print("Claude CLI timed out")
        return None
    except FileNotFoundError:
        print("Claude CLI not found. Make sure 'claude' is installed and in PATH.")
        return call_claude_api_fallback(prompt)
    except Exception as e:
        print(f"Error calling Claude CLI: {e}")
        return call_claude_api_fallback(prompt)


def call_claude_api_fallback(prompt):
    """Fallback to Claude API if CLI is not available."""
    try:
        import anthropic

        api_key = os.environ.get('ANTHROPIC_API_KEY')
        if not api_key:
            print("ANTHROPIC_API_KEY not set")
            return None

        client = anthropic.Anthropic(api_key=api_key)

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8000,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text

    except ImportError:
        print("Anthropic library not installed. Run: pip install anthropic")
        return None
    except Exception as e:
        print(f"Claude API error: {e}")
        return None


def call_codex_cli(prompt, project_root):
    """Call Codex using the codex CLI tool."""
    try:
        result = subprocess.run(
            ['codex', '-p', prompt],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode == 0:
            return result.stdout
        else:
            print(f"Codex CLI error: {result.stderr}")
            return None

    except FileNotFoundError:
        print("Codex CLI not found. Falling back to OpenAI API...")
        return call_openai_api_fallback(prompt)
    except Exception as e:
        print(f"Error calling Codex CLI: {e}")
        return None


def call_openai_api_fallback(prompt):
    """Fallback to OpenAI API if CLI is not available."""
    try:
        import openai

        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            print("OPENAI_API_KEY not set")
            return None

        client = openai.OpenAI(api_key=api_key)

        response = client.chat.completions.create(
            model="gpt-4",
            max_tokens=8000,
            messages=[
                {"role": "system", "content": "You are a code implementation assistant. Generate complete, working code files."},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content

    except ImportError:
        print("OpenAI library not installed. Run: pip install openai")
        return None
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None


def call_gemini_cli(prompt, project_root):
    """Call Gemini using the gemini CLI tool."""
    try:
        result = subprocess.run(
            ['gemini', '-p', prompt],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode == 0:
            return result.stdout
        else:
            print(f"Gemini CLI error: {result.stderr}")
            return None

    except FileNotFoundError:
        print("Gemini CLI not found. Falling back to Gemini API...")
        return call_gemini_api_fallback(prompt)
    except Exception as e:
        print(f"Error calling Gemini CLI: {e}")
        return None


def call_gemini_api_fallback(prompt):
    """Fallback to Gemini API if CLI is not available."""
    try:
        import google.generativeai as genai

        api_key = os.environ.get('GOOGLE_API_KEY')
        if not api_key:
            print("GOOGLE_API_KEY not set")
            return None

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')

        response = model.generate_content(prompt)
        return response.text

    except ImportError:
        print("Google Generative AI library not installed. Run: pip install google-generativeai")
        return None
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None


# ============================================================
# Implementation Phase
# ============================================================

def build_implementation_prompt(agent_instructions, assignment, existing_context, project_root):
    """Build the prompt for the AI to implement the task."""

    prompt = f"""You are a code implementation assistant. Your task is to IMPLEMENT the following assignment by creating or modifying files.

{agent_instructions}

=== ASSIGNMENT TO IMPLEMENT ===
{assignment}

=== EXISTING PROJECT CONTEXT ===
Project root: {project_root}
{existing_context if existing_context else "No existing files in target folder yet."}

=== INSTRUCTIONS ===
1. Implement the assignment by creating/modifying the necessary files
2. Output ONLY the file operations in this EXACT format:

For creating/writing a file:
```FILE: relative/path/to/file.ext
<complete file content here>
```ENDFILE

For each file you need to create or modify, use the FILE/ENDFILE blocks.

3. Make sure to:
   - Create complete, working code (not placeholders)
   - Follow the project rules from AGENTS.md
   - Keep files under 1000 lines
   - Use proper indentation and formatting

4. After the file blocks, add a brief summary:
SUMMARY: <one line description of what was implemented>

IMPORTANT: Output ONLY the FILE blocks and SUMMARY. No explanations or markdown outside the blocks.
"""

    return prompt


def parse_implementation_response(response):
    """Parse the AI response to extract files to create/modify."""

    files = []

    if not response:
        return files

    # Pattern to match FILE blocks
    # Match ```FILE: path or FILE: path
    pattern = r'(?:```)?FILE:\s*([^\n]+)\n(.*?)(?:```ENDFILE|ENDFILE)'

    matches = re.findall(pattern, response, re.DOTALL)

    for match in matches:
        file_path = match[0].strip()
        content = match[1].strip()

        # Clean up content - remove leading/trailing ``` if present
        content = re.sub(r'^```\w*\n?', '', content)
        content = re.sub(r'\n?```$', '', content)

        if file_path and content:
            files.append({
                'path': file_path,
                'content': content
            })

    # Extract summary if present
    summary_match = re.search(r'SUMMARY:\s*(.+)', response)
    summary = summary_match.group(1).strip() if summary_match else "Implementation complete"

    return files, summary


def apply_implementation(files, project_root, script_dir):
    """Apply the implementation by creating/modifying files."""

    created = 0

    for file_info in files:
        rel_path = file_info['path']
        content = file_info['content']

        # Build full path
        full_path = os.path.join(project_root, rel_path)

        # Ensure we're not writing outside project root
        if not os.path.abspath(full_path).startswith(os.path.abspath(project_root)):
            print(f"  [SKIPPED] {rel_path} - outside project root")
            continue

        # Write the file
        if write_file(full_path, content):
            created += 1
            append_to_review_log(script_dir, f"Created/Modified: {rel_path}")

    return created


# ============================================================
# Review Phase
# ============================================================

def build_review_prompt(agent_instructions, assignment, created_files, project_root):
    """Build the prompt for the AI to review the implementation."""

    files_content = ""
    for file_info in created_files:
        full_path = os.path.join(project_root, file_info['path'])
        if os.path.exists(full_path):
            content = read_file(full_path)
            if content:
                files_content += f"\n--- FILE: {file_info['path']} ---\n{content}\n"

    prompt = f"""You are a code reviewer. Review the following implementation for CRITICAL issues only.

{agent_instructions}

=== ORIGINAL ASSIGNMENT ===
{assignment}

=== IMPLEMENTED FILES ===
{files_content}

=== REVIEW INSTRUCTIONS ===
1. Check for CRITICAL issues only:
   - Syntax errors that would prevent the code from running
   - Missing imports or dependencies
   - Null/undefined reference errors
   - Logic errors that break core functionality
   - Missing files that are referenced but not created

2. DO NOT report:
   - Style preferences
   - Minor optimizations
   - "Nice to have" features
   - Documentation issues

3. If there are CRITICAL issues, respond with:
ISSUES_FOUND
For each issue:
FILE: <relative path>
ISSUE: <brief description>
FIX: <exact code or instruction to fix>

4. If no critical issues, respond with:
NO_ISSUES_FOUND
The implementation is complete and functional.

Be strict but fair. Only report issues that would actually break the code.
"""

    return prompt


def parse_review_response(response):
    """Parse the review response to extract issues."""

    if not response:
        return [], True

    # Check for no issues
    if 'NO_ISSUES_FOUND' in response.upper():
        return [], True

    issues = []

    # Simple parsing for issues
    if 'ISSUES_FOUND' in response.upper():
        # Extract FILE/ISSUE/FIX blocks
        current_issue = {}

        for line in response.split('\n'):
            line = line.strip()
            if line.startswith('FILE:'):
                if current_issue.get('file'):
                    issues.append(current_issue)
                current_issue = {'file': line[5:].strip()}
            elif line.startswith('ISSUE:'):
                current_issue['issue'] = line[6:].strip()
            elif line.startswith('FIX:'):
                current_issue['fix'] = line[4:].strip()

        if current_issue.get('file'):
            issues.append(current_issue)

    return issues, len(issues) == 0


# ============================================================
# Main Process
# ============================================================

def run_implementation_cycle(agent, assignment, project_root, script_dir):
    """Run the complete implementation and review cycle."""

    print(f"\n{'='*60}")
    print(f"Ralph Wiggum Technique - Implementation Mode")
    print(f"Agent: {agent}")
    print(f"Assignment: {assignment}")
    print(f"{'='*60}\n")

    append_to_review_log(script_dir, f"\n{'='*60}")
    append_to_review_log(script_dir, f"Assignment: {assignment}")
    append_to_review_log(script_dir, f"Agent: {agent}")

    # Load agent instructions
    agent_instructions = load_agent_instructions(agent, project_root)

    # Get existing files context
    target_folder = extract_target_folder(assignment)
    existing_context = get_existing_files_context(project_root, target_folder)

    # ============================================================
    # Phase 1: Implementation
    # ============================================================
    print("\n[PHASE 1: IMPLEMENTATION]")
    print("-" * 40)

    impl_prompt = build_implementation_prompt(
        agent_instructions, assignment, existing_context, project_root
    )

    print(f"Calling {agent} to implement the task...")
    impl_response = call_ai_agent_cli(agent, impl_prompt, project_root)

    if not impl_response:
        print("ERROR: No response from AI agent")
        append_to_review_log(script_dir, "ERROR: No response from AI agent")
        return False

    # Parse and apply implementation
    files, summary = parse_implementation_response(impl_response)

    if not files:
        print("WARNING: No files extracted from AI response")
        print("Raw response preview:")
        print(impl_response[:500] if impl_response else "Empty response")
        append_to_review_log(script_dir, "WARNING: No files in response")
        # Don't fail - the AI might have determined no files needed
        return True

    print(f"\nImplementing {len(files)} file(s)...")
    created = apply_implementation(files, project_root, script_dir)
    print(f"Created/Modified: {created} file(s)")
    print(f"Summary: {summary}")

    append_to_review_log(script_dir, f"Implemented {created} file(s): {summary}")

    # ============================================================
    # Phase 2: Review and Fix Loop
    # ============================================================
    print("\n[PHASE 2: REVIEW & FIX]")
    print("-" * 40)

    iteration = 0
    all_clear = False

    while iteration < MAX_REVIEW_ITERATIONS and not all_clear:
        iteration += 1
        print(f"\nReview iteration {iteration}/{MAX_REVIEW_ITERATIONS}...")

        # Build review prompt
        review_prompt = build_review_prompt(
            agent_instructions, assignment, files, project_root
        )

        # Call AI for review
        print(f"Calling {agent} to review implementation...")
        review_response = call_ai_agent_cli(agent, review_prompt, project_root)

        if not review_response:
            print("WARNING: No review response, assuming OK")
            all_clear = True
            break

        # Parse review
        issues, all_clear = parse_review_response(review_response)

        if all_clear:
            print("No critical issues found!")
            append_to_review_log(script_dir, "Review passed - no critical issues")
            break

        print(f"Found {len(issues)} issue(s) to fix:")
        for issue in issues:
            print(f"  - {issue.get('file', 'unknown')}: {issue.get('issue', 'unknown issue')}")

        append_to_review_log(script_dir, f"Found {len(issues)} issues in iteration {iteration}")

        # Build fix prompt
        fix_prompt = f"""Fix the following issues in the implementation:

{agent_instructions}

=== ORIGINAL ASSIGNMENT ===
{assignment}

=== ISSUES TO FIX ===
"""
        for issue in issues:
            fix_prompt += f"\nFile: {issue.get('file')}\nIssue: {issue.get('issue')}\nSuggested fix: {issue.get('fix', 'Apply appropriate fix')}\n"

        fix_prompt += """
=== INSTRUCTIONS ===
Output the corrected files using the FILE/ENDFILE format:

```FILE: relative/path/to/file.ext
<complete corrected file content>
```ENDFILE

Output ONLY the files that need to be fixed with their COMPLETE corrected content.
"""

        # Call AI for fixes
        print(f"Calling {agent} to fix issues...")
        fix_response = call_ai_agent_cli(agent, fix_prompt, project_root)

        if fix_response:
            fixed_files, _ = parse_implementation_response(fix_response)
            if fixed_files:
                print(f"Applying {len(fixed_files)} fix(es)...")
                apply_implementation(fixed_files, project_root, script_dir)
                # Update files list for next review
                for fixed in fixed_files:
                    for f in files:
                        if f['path'] == fixed['path']:
                            f['content'] = fixed['content']
                            break
                    else:
                        files.append(fixed)

    if iteration >= MAX_REVIEW_ITERATIONS and not all_clear:
        print(f"\nWARNING: Reached max iterations ({MAX_REVIEW_ITERATIONS})")
        append_to_review_log(script_dir, "WARNING: Max review iterations reached")

    # ============================================================
    # Complete
    # ============================================================
    print(f"\n{'='*60}")
    print("Implementation cycle complete!")
    print(f"{'='*60}\n")

    append_to_review_log(script_dir, "Implementation cycle complete")

    return True


def main():
    """Main entry point."""

    if len(sys.argv) < 5:
        print("Usage: python agent_handler.py <agent> <assignment> <project_root> <script_dir>")
        print("  agent: codex, claude, or gemini")
        print("  assignment: The assignment text from assignment.txt")
        print("  project_root: Path to the project root directory")
        print("  script_dir: Path to the ralph_wiggum_technique directory")
        sys.exit(1)

    agent = sys.argv[1].lower()
    assignment = sys.argv[2]
    project_root = sys.argv[3]
    script_dir = sys.argv[4]

    # Validate agent
    if agent not in ['codex', 'claude', 'gemini']:
        print(f"Invalid agent: {agent}. Using claude as default.")
        agent = 'claude'

    # Validate paths
    if not os.path.isdir(project_root):
        print(f"Error: Project root not found: {project_root}")
        sys.exit(1)

    if not os.path.isdir(script_dir):
        print(f"Error: Script directory not found: {script_dir}")
        sys.exit(1)

    # Run the implementation cycle
    success = run_implementation_cycle(agent, assignment, project_root, script_dir)

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

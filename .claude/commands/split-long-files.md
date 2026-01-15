---
allowed-tools: Bash(*)
argument-hint: [filename.ext]
description: Directly split a code file >1000 lines into multiple logical files each ≤1000 lines if needed, preserving functionality, structure, and dependencies; create subfolders if logical, with their own .md guides; then update the folder's .md developer guide to reflect changes. If no filename provided, scan project for oversized files via test_file_length.bat.
---

# Split Code File Directly

## Input Handling
Filename: $1

If $1 is empty or not provided:
- Run the batch file: app/src/main/java/com/dji/sdk/sample/test_file_length.bat
- Let CANDIDATES = output of the bat file (list of files exceeding 1000 lines, parsed as filenames).
- Respond: "No filename provided. Scanned project for oversized files: [list CANDIDATES]. Run /split-file [filename.ext] on each to split."
- Stop here.

## Step 1: Check Line Count
check the line count of $1

Let LINE_COUNT = the output number (ignore filename in wc output).

## Step 2: If Already Split-Friendly
If LINE_COUNT ≤ 1000:
- Respond: "The file '$1' is already ≤1000 lines ($LINE_COUNT lines). No split needed."
- Stop here. Do not edit.

## Step 3: Split Content (If LINE_COUNT > 1000)
- Read full content:
- Detect the programming language (e.g., via file extension or shebang/header).
- Analyze the code structure as a cohesive module:
    - Purpose: Maintain full functionality post-split—any developer should be able to run/use the code without breakage.
    - Must preserve: All logic, variables, functions/classes, comments, and error handling.
    - Identify logical split points: Group related elements (e.g., utility functions, main classes, event handlers, data models) into self-contained modules. Prioritize:
        - High cohesion: Related code together (e.g., all auth functions in one file).
        - Low coupling: Minimize cross-file dependencies.
        - Balance: Aim for 600-900 lines per new file for buffer/maintainability.
    - Decide on subfolders: If splits form clear categories (e.g., utils, models, components, services), create subfolders (e.g., /utils, /models) to organize files. Place related files in appropriate subfolders; keep entry point in root if possible. Avoid subfolders if splits are minor/unrelated.
    - Naming: Use descriptive, semantic names (e.g., authUtils.js, dataModels.js, mainApp.js). Append numbers only if needed (e.g., uiComponents1.js).
    - Total files: Minimum needed to keep each ≤1000 lines; aim for 2-5 files initially, adjust as needed.
    - Handle dependencies:
        - For JS/TS: Use ES6 modules (export/import). Export all necessary items from split files; import in the main/original file (adjust paths for subfolders, e.g., import { func } from './utils/authUtils.js').
        - For Python: Use import statements (from module import func); create __init__.py if turning into a package; adjust for subfolders (e.g., from utils.auth_utils import func).
        - For other langs: Adapt to standard (e.g., #include for C++, require for Ruby), updating paths as needed.
        - Update original file: Keep as entry point (e.g., rename to index.js/main.py if needed), import from new files/subfolders, re-export if applicable.
    - Structure new files: Retain original formatting, indentation, and Markdown-like comments if present. Add brief header comments explaining the split (e.g., "// Split from original: [purpose]").
    - Write new files directly in the same directory or subfolders.
    - Do not exceed 1000 lines per file; if a single function/class >1000, refactor lightly (e.g., inline short helpers) but flag in response.

## Step 3.5: Update Developer Guide .md
- Locate the .md file in the folder.
- Read and analyze the .md as a developer guide:
    - Update it to reflect the split:
        - Modify the entry for original $1 to note it's now the entry point importing from split files/subfolders.
        - Add new subsections for each split file: "### newfile.ext - Role & Key Functionalities" with 1-3 bullet points summarizing (e.g., "Handles authentication logic; exports login(), validateToken()"). Use sub-subsections or paths for subfolder files (e.g., "### utils/authUtils.js").
        - If subfolders created: Add overview subsections like "### utils/ - Utility Functions" linking to subfolder guide.
        - In "Making Changes" or similar: Add guidance like "For auth changes, edit utils/authUtils.js".
    - Preserve overall structure and other sections; tighten if needed to keep total ≤500 lines.
    - Write the updated .md directly.
    - developer guide .md files may not be over 500 lines long

## Step 3.6: Create Subfolder .md Guides (If Subfolders Created)
- For each new subfolder:
    - Create a README.md or developer-guide.md in the subfolder.
    - Structure it similarly to the main .md but focused:
        - ## Subfolder Overview (brief purpose).
        - ## Files Breakdown (one subsection per file in subfolder).
        - ## Making Changes (subfolder-specific guidance).
    - Aim for ≤300 lines; concise summaries of roles and interactions.
    - Cross-reference main .md if needed (e.g., "See root README for full setup").
    - Write directly.
    - - developer guide .md files may not be over 500 lines long

## Step 4: Verify
- For each new file (including updated original), check line count.
- Let NEW_COUNTS = list of filenames/paths and their line counts (all ≤1000).
- Check main .md line count; Let MD_COUNT = new line count (≤500 preferred).
- If subfolders: Check each subfolder .md count; Let SUB_MD_COUNTS = list of subfolder .md paths and counts (≤500 preferred).
- Respond: "Split '$1': Original $LINE_COUNT lines → Now split into [list files/paths with counts]. All files ≤1000 lines. Functionality preserved via [imports/exports]. [If subfolders: Created subfolders [list] with their .md guides ($SUB_MD_COUNTS).] Main developer guide .md updated ($MD_COUNT lines). Files updated directly."
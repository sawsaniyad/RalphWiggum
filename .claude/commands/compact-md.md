---
allowed-tools: Bash(*)
argument-hint: [filename.md]
description: Directly compact a developer guide .md file to ≤500 lines if needed, preserving structure and key info
---

# Compact Developer Guide Directly

## Input File
Filename: $1

## Step 1: Check Line Count
check the line count of $1

Let LINE_COUNT = the output number (ignore filename in wc output).

## Step 2: If Already Compact
If LINE_COUNT ≤ 500:
- Respond: "The file '$1' is already ≤500 lines ($LINE_COUNT lines). No compaction needed."
- Stop here. Do not edit.

## Step 3: Compact Content (If LINE_COUNT > 500)
- Read full content:
- Analyze all files in the folder to understand what needs to appear in the developer guide.
- Analyze the original .md as a developer guide for the folder:
    - Purpose: Enables any dev to understand all files/roles without reading code.
    - Must include: Folder overview, per-file breakdown (role, key functionalities, dependencies), quick start guide, structured change guidelines (e.g., "For UI changes, edit X.js"), all up-to-date info needed to develop immediately.
    - Exclude: Any legacy notes, update histories, or outdated details.
    - Structure: Use Markdown sections for scannability:
        - ## Folder Overview
        - ## Files Breakdown (one subsection per file: ### filename.ext - Role & Functionalities)
        - ## Quick Start (setup, run commands)
        - ## Making Changes (which file for what, with examples)
- Compact to ≤500 lines total (aim for 400-450 for buffer):
    - Preserve ALL essential info—do not omit key details, roles, or guidance.
    - Shorten by: Removing redundancy, tightening prose (e.g., bullet points over paragraphs), combining similar sections, using concise language.
    - Maintain Markdown formatting for readability.
    - Ensure structure guides devs to exact files for changes without code inspection.

## Step 4: Verify
- Verify new line count.
- Let NEW_LINE_COUNT = the output number.
- Respond: "Compacted '$1': Original $LINE_COUNT lines → Now $NEW_LINE_COUNT lines. File updated directly."


# Orphan Branch Finder

A command-line tool to identify and manage local Git branches that don't have corresponding remote branches (orphaned branches).

## Description

Orphan Branch Finder helps you identify local branches that no longer have corresponding remote branches, making it easier to clean up your local repository. The tool provides information about each orphaned branch including the last commit date, author, and commit message.

## Features

- List all orphaned local branches
- Show detailed information (last commit date, author, subject)
- Sort branches by various criteria
- Delete orphaned branches (with confirmation)
- Support for different output formats
- Safe operations with confirmation prompts

## How to use

```bash
python scripts/run_tool.py
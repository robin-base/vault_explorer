# Claude Code Project Configuration

## Git Commit Conventions

**Commit messages should describe only the contents of the change.**

Do NOT include:
- Claude email signatures
- "Generated with Claude Code" messages
- Co-authored-by lines

Example good commit message:
```
Add core data models (Link, Note)

Implement immutable dataclasses for Link and Note with full type hints.
Add tests for creation and immutability.
```

Example bad commit message:
```
Add core data models (Link, Note)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>
```

## Worktree Configuration

Worktrees should be created in `.worktrees/` (already configured in .gitignore).

# Zwei

Python library for interacting with Obsidian vaults.

## Installation

```bash
uv sync
```

## Usage

```python
from zwei import VaultService

vault = VaultService(Path("/path/to/vault"))
notes = vault.get_all_notes()
```

## Development

```bash
# Install dependencies
uv sync --dev

# Run tests
uv run pytest

# Lint
uv run ruff check src tests
```

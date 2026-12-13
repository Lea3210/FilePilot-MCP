# FilePilot MCP

A Python-based MCP server that provides AI assistants with safe file management capabilities.

## Features

- **File Scanning** – Scan directories and retrieve file information.
- **File Search** – Search for files by name, including subdirectories.
- **Duplicate Detection** – Identify duplicate files using SHA-256 hashing.
- **Storage Report** – Calculate total file count and storage usage.
- **Organization Preview** – Preview how files will be organized by category.
- **File Organization** – Organize files into category folders with explicit approval.

## Safety

- File access is restricted to a designated workspace.
- Path validation prevents access outside the allowed directory.
- File organization requires explicit approval.
- Preview operations do not modify files.

## Technologies

- Python
- FastMCP
- Pydantic
- Pytest
- SHA-256

## Project Structure

```text
FilePilot-MCP/
├── main.py
├── models/
├── services/
├── utils/
└── tests/
```

## Getting Started

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the MCP server:

```bash
python main.py
```

## Workspace

The server creates a dedicated workspace directory in the user's home directory:

`FilePilotWorkspace`

## License

MIT
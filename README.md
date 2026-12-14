
# FilePilot MCP

A Python-based Model Context Protocol (MCP) server that provides AI assistants with safe and structured file management capabilities.

## Features

- **File Scanning** – Scan directories and retrieve file information, including names, extensions, sizes, and categories.
- **File Search** – Search for files by name, including files in subdirectories.
- **Duplicate Detection** – Identify duplicate files using SHA-256 hashing.
- **Storage Report** – Calculate total file count and storage usage.
- **Organization Preview** – Preview how files will be organized by category without modifying them.
- **File Organization** – Organize files into category folders with explicit approval.
- **Pagination** – Retrieve large result sets in smaller pages.
- **Input Validation** – Validate user inputs and pagination parameters.
- **Standardized Responses** – Return consistent success and error response structures.
- **Error Handling** – Handle common file system errors and invalid inputs.
- **Logging** – Record application events and errors in a log file.
- **Timeout Protection** – Check execution time during long-running file operations.

## Safety

FilePilot is designed with file-system safety in mind:

- File access is restricted to a dedicated workspace.
- Path validation helps prevent access outside the allowed directory.
- File organization requires explicit approval.
- Preview operations do not modify files.
- Large responses are limited through pagination.
- File organization returns a limited list of affected file names.

## Technologies

- Python
- FastMCP
- Pydantic
- Pytest
- SHA-256
- Python Logging

## Project Structure

```text
FilePilot-MCP/
├── main.py
├── models/
├── services/
├── utils/
├── tests/
├── logs/
├── manifest.json
├── pyproject.toml
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Lea3210/FilePilot-MCP.git
cd FilePilot-MCP
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows:

```bash
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the MCP server

```bash
python main.py
```

## Installing as a Claude Desktop Extension

FilePilot can be packaged as an `.mcpb` bundle and installed in Claude Desktop.

### 1. Build the bundle

```bash
npm install -g @anthropic-ai/mcpb
mcpb pack . FilePilot.mcpb
```

Files listed in `.mcpbignore` (tests, logs, caches, virtual environment) are excluded from the bundle.

### 2. Install the bundle

Open Claude Desktop, go to **Settings → Extensions**, and drag `FilePilot.mcpb` into the window (or double-click the file).

The bundle runs the server with [uv](https://docs.astral.sh/uv/), so `uv` must be installed on the machine.

## Workspace

FilePilot automatically creates a dedicated workspace directory in the user's home directory:

```text
FilePilotWorkspace/
```

All file management operations are restricted to this workspace.

## Response Format

All MCP tools return a standardized response structure.

Successful response:

```json
{
  "success": true,
  "message": "Files scanned successfully.",
  "data": {}
}
```

Error response:

```json
{
  "success": false,
  "message": "Directory does not exist",
  "data": {
    "error_code": "NOT_FOUND"
  }
}
```

## Testing

Run the test suite using:

```bash
python -m pytest -v
```

## Logging

Application logs are stored in:

```text
logs/filepilot.log
```

The log file records application events, successful operations, warnings, and errors.

## License

MIT
```

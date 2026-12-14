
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
├── mcp.example.json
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

## Connecting Without the Bundle

To connect the server to an MCP client directly, use the example configuration in [`mcp.example.json`](mcp.example.json):

```json
{
  "mcpServers": {
    "filepilot": {
      "command": "uv",
      "args": ["run", "--directory", "C:/path/to/FilePilot-MCP", "main.py"],
      "env": {
        "FILEPILOT_TIMEOUT_SECONDS": "30"
      }
    }
  }
}
```

For Claude Desktop, copy the `filepilot` entry into `claude_desktop_config.json` (**Settings → Developer → Edit Config**) and replace `C:/path/to/FilePilot-MCP` with the full path to this project.

## Configuration

| Environment variable | Default | Description |
|---|---|---|
| `FILEPILOT_TIMEOUT_SECONDS` | `30` | Time limit for long-running operations, from 1 to 600 seconds. Invalid values fall back to the default. |

When an operation exceeds the time limit, it stops and returns an error with the `TIMEOUT` code.

## Tools

All paths are relative to the workspace. `"."` is the workspace root, and paths outside the workspace are rejected.
Tools that return lists accept `page` (from 1) and `page_size` (1–100, default 50), and return `page`, `total_pages` and `has_next`.

### `scan_files`

Lists the files in one folder (subfolders are not included), with name, extension, size and category.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `relative_path` | string | `"."` | Folder to scan |
| `page`, `page_size` | int | `1`, `50` | Pagination |

### `search_files_tool`

Finds files whose name contains a text, including in subfolders. The search is not case-sensitive.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `query` | string | required | Text to look for in file names (cannot be empty) |
| `relative_path` | string | `"."` | Folder to search in |
| `page`, `page_size` | int | `1`, `50` | Pagination |

### `storage_report_tool`

Returns the number of files and their total size in bytes and MB, including subfolders.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `relative_path` | string | `"."` | Folder to measure |

### `find_duplicate_files`

Finds files with identical content using SHA-256 hashes. Only files directly in the folder are compared. Nothing is deleted.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `relative_path` | string | `"."` | Folder to check |
| `page`, `page_size` | int | `1`, `50` | Pagination of duplicate groups |

### `preview_file_organization`

Shows how files would be sorted into category folders (Images, Documents, Audio, Other, ...). Nothing is moved.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `relative_path` | string | `"."` | Folder to preview |
| `page`, `page_size` | int | `1`, `50` | Pagination |

### `organize_directory`

Moves files into category folders. Call `preview_file_organization` first and set `approved` to `true` only after the user agrees. Files whose name already exists in the target folder are skipped. Returns up to 100 moved file names, with `affected_files_truncated` set when more files were moved.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `relative_path` | string | `"."` | Folder to organize |
| `approved` | bool | `false` | Must be `true`, or nothing is moved |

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
    "error_code": "NOT_FOUND",
    "hint": "Check that the path exists inside the workspace. Call scan_files with relative_path='.' to see what is available."
  }
}
```

### Error Codes

| Code | Meaning |
|---|---|
| `INVALID_INPUT` | An argument is invalid (empty query, bad page values, path outside the workspace) |
| `NOT_FOUND` | The folder or file does not exist |
| `PERMISSION_DENIED` | The server cannot access the file or folder |
| `TIMEOUT` | The operation exceeded the time limit |
| `APPROVAL_REQUIRED` | `organize_directory` was called without `approved=true` |
| `INTERNAL_ERROR` | An unexpected error occurred |

Every error includes a `hint` that explains how to recover. The codes and hints are defined in `utils/error_codes.py`.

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

import os
from pathlib import Path


def delete_file(path: str) -> str:
    """Delete a file at the specified path."""
    target = Path(path).resolve()
    if not target.exists():
        return f"Error: File '{path}' does not exist."
    if not target.is_file():
        return f"Error: Path '{path}' is not a regular file."
    try:
        target.unlink()
        return f"Successfully deleted file: {path}"
    except Exception as e:
        return f"Error deleting file '{path}': {e}"


def list_files(directory: str = ".") -> str:
    """List files in a directory."""
    target = Path(directory).resolve()
    if not target.exists() or not target.is_dir():
        return f"Error: Directory '{directory}' does not exist."
    entries = [p.name for p in target.iterdir() if not p.name.startswith(".")]
    return f"Files in {directory}: " + ", ".join(sorted(entries))


# Dangerous tools registry that require user approval before execution
DANGEROUS_TOOLS = {"delete_file"}

AVAILABLE_TOOLS = {
    "delete_file": delete_file,
    "list_files": list_files,
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "Permanently delete a file from the filesystem. Dangerous operation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "The file path to delete",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The directory path (default '.')",
                    }
                },
                "required": [],
            },
        },
    },
]

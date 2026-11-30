"""Launch the collaboration MCP server or maintain its local database."""

import argparse
import logging
from pathlib import Path
import sys
from typing import Any, Literal

import anyio
from mcp.server.fastmcp import FastMCP
from mcp.server.stdio import stdio_server
from mcp.types import ToolAnnotations

from collaboration_mcp.database import Database
from collaboration_mcp.paths import project_path
from collaboration_mcp.service import ACTORS, Coordination


Actor = Literal["codex", "gemini"]
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
LOCAL_WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)


class CollaborationMCP(FastMCP):
    async def list_tools(self):
        tools = await super().list_tools()
        return [tool.model_copy(update={"inputSchema": {**tool.inputSchema, "additionalProperties": False}})
                for tool in tools]

    async def run_stdio_async(self) -> None:
        # Use the SDK's JSON Schema validator, which FastMCP disables by default.
        self._mcp_server.call_tool(validate_input=True)(self.call_tool)
        # FastMCP 1.30 otherwise re-wraps the pipes with the platform newline.
        sys.stdin.reconfigure(encoding="utf-8", errors="strict", newline="\n")
        sys.stdout.reconfigure(encoding="utf-8", errors="strict", newline="\n")
        async with stdio_server(anyio.wrap_file(sys.stdin), anyio.wrap_file(sys.stdout)) as (receive, send):
            await self._mcp_server.run(receive, send, self._mcp_server.create_initialization_options())


def create_server(coord):
    server = CollaborationMCP("studio_collaboration")

    @server.tool(annotations=LOCAL_WRITE)
    def send_message(recipient: Actor, content: str, conversation_id: str | None = None,
                     request_id: str | None = None) -> dict[str, Any]:
        """Send a local message. Reuse a supplied request_id to retry without duplicates."""
        return coord.send_message(recipient, content, conversation_id, request_id)

    @server.tool(annotations=LOCAL_WRITE)
    def read_inbox(limit: int = 20, unread_only: bool = True, after: int = 0,
                   conversation_id: str | None = None, acknowledge_ids: list[str] | None = None) -> dict[str, Any]:
        """Read this actor's inbox. Pass received IDs to acknowledge them and use next_cursor to page."""
        return coord.read_inbox(limit, unread_only, after, conversation_id, acknowledge_ids or ())

    @server.tool(annotations=LOCAL_WRITE)
    def create_task(title: str, description: str = "", priority: int = 0,
                    dependencies: list[str] | None = None, scope_paths: list[str] | None = None,
                    worktree_ref: str | None = None, conversation_id: str | None = None,
                    request_id: str | None = None) -> dict[str, Any]:
        """Queue a task. Dependencies must already exist. Declare writable scopes relative to its tree."""
        return coord.create_task(title, description, priority, dependencies or (), scope_paths or (),
                                 worktree_ref, conversation_id, request_id)

    @server.tool(annotations=LOCAL_WRITE)
    def claim_task(task_id: str | None = None, lease_seconds: int = 900,
                   expected_revision: int | None = None, request_id: str | None = None) -> dict[str, Any]:
        """Reserve a specific eligible task or the highest-priority eligible task. Keep its lease token private."""
        return coord.claim_task(task_id, lease_seconds, expected_revision, request_id)

    @server.tool(annotations=LOCAL_WRITE)
    def complete_task(task_id: str, lease_token: str, expected_revision: int, summary: str,
                      request_id: str | None = None) -> dict[str, Any]:
        """Complete a currently reserved task and publish its summary to the partner's inbox atomically."""
        return coord.complete_task(task_id, lease_token, expected_revision, summary, request_id)

    @server.tool(annotations=LOCAL_WRITE)
    def release_task(task_id: str, lease_token: str, expected_revision: int,
                     request_id: str | None = None) -> dict[str, Any]:
        """Release the current reservation so either agent can claim this task again."""
        return coord.release_task(task_id, lease_token, expected_revision, request_id)

    @server.tool(annotations=LOCAL_WRITE)
    def renew_task(task_id: str, lease_token: str, expected_revision: int, lease_seconds: int = 900,
                   request_id: str | None = None) -> dict[str, Any]:
        """Renew your live reservation and obtain the task's new revision."""
        return coord.renew_task(task_id, lease_token, expected_revision, lease_seconds, request_id)

    @server.tool(annotations=READ_ONLY)
    def get_task_status(task_id: str, include_events: bool = False) -> dict[str, Any]:
        """Read task state, revision, dependencies, reservation expiry, and optionally the event history."""
        return coord.get_task_status(task_id, include_events)

    @server.tool(annotations=READ_ONLY)
    def list_tasks(status: Literal["pending", "claimed", "completed", "blocked"] | None = None,
                   author: Actor | None = None, claimed_by: Actor | None = None,
                   conversation_id: str | None = None, limit: int = 20, offset: int = 0) -> dict[str, Any]:
        """List shared tasks in priority order, with optional filters and pagination."""
        return coord.list_tasks(status, author, claimed_by, conversation_id, limit, offset)

    @server.tool(annotations=LOCAL_WRITE)
    def save_memory(content: str, category: str, source: str, request_id: str | None = None) -> dict[str, Any]:
        """Save shared text and its provenance, such as a path, message ID, or source reference."""
        return coord.save_memory(content, category, source, request_id)

    @server.tool(annotations=READ_ONLY)
    def search_memory(query: str, category: str | None = None, limit: int = 20, offset: int = 0) -> dict[str, Any]:
        """Find all literal words and symbols in shared memory, with optional category and pagination."""
        return coord.search_memory(query, category, limit, offset)

    @server.tool(annotations=LOCAL_WRITE)
    def register_artifact(task_id: str, path: str, version: int, file_type: str, lease_token: str,
                          expected_revision: int, metadata: dict | None = None, sha256: str | None = None,
                          request_id: str | None = None) -> dict[str, Any]:
        """Hash an existing project-relative file within the reserved task scope and register metadata."""
        return coord.register_artifact(task_id, path, version, file_type, lease_token,
                                       expected_revision, metadata, sha256, request_id)

    @server.tool(annotations=READ_ONLY)
    def get_artifact(artifact_id: str) -> dict[str, Any]:
        """Read the shared metadata of an exact artifact version by ID."""
        return coord.get_artifact(artifact_id)

    @server.tool(annotations=READ_ONLY)
    def list_artifacts(task_id: str | None = None, author: Actor | None = None, file_type: str | None = None,
                       limit: int = 20, offset: int = 0) -> dict[str, Any]:
        """List shared artifact metadata, newest first, with optional filters and pagination."""
        return coord.list_artifacts(task_id, author, file_type, limit, offset)

    @server.tool(annotations=READ_ONLY)
    def get_project_digest() -> dict[str, Any]:
        """Read compact inbox and task counts plus the highest-priority candidates, within 4 KiB."""
        return coord.get_project_digest()

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--actor", choices=ACTORS)
    mode.add_argument("--init", action="store_true")
    mode.add_argument("--backup", metavar="PROJECT_RELATIVE_PATH")
    mode.add_argument("--restore", metavar="PROJECT_RELATIVE_PATH")
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--database", default=".local/collaboration.sqlite3", metavar="PROJECT_RELATIVE_PATH")
    args = parser.parse_args()

    logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
    root = args.project_root.resolve(strict=True)
    if not root.is_dir():
        parser.error("--project-root must refer to a directory")
    database = Database(project_path(root, args.database))
    if args.restore:
        source = project_path(root, args.restore, must_exist=True)
        database.path.parent.mkdir(parents=True, exist_ok=True)
        Database(source).backup_to(database.path)
        return

    if args.backup and not database.path.is_file():
        parser.error("Initialize the database before backing it up")
    database.initialize()
    if args.backup:
        database.backup_to(project_path(root, args.backup))
    elif args.actor:
        create_server(Coordination(database, root, args.actor)).run(transport="stdio")


if __name__ == "__main__":
    main()

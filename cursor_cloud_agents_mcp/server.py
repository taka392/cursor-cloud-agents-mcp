"""Cursor Cloud Agents MCP server (FastMCP)."""
from __future__ import annotations

from typing import Any, Dict, Optional

from mcp.server.fastmcp import FastMCP

from .client import CursorCloudAgentsClient, CursorCloudAgentsError

mcp = FastMCP("cursor_cloud_agents")


def _client() -> CursorCloudAgentsClient:
    try:
        return CursorCloudAgentsClient()
    except CursorCloudAgentsError as exc:
        raise RuntimeError(str(exc)) from exc


@mcp.tool()
def verify() -> Dict[str, Any]:
    """Verify CURSOR_API_KEY against GET /v1/me (API key name, email, createdAt)."""
    return _client().verify()


@mcp.tool()
def list_models() -> Dict[str, Any]:
    """List model IDs you can pass to create_agent (GET /v1/models)."""
    return _client().list_models()


@mcp.tool()
def list_repositories() -> Dict[str, Any]:
    """List GitHub repository URLs available to this key (GET /v1/repositories).

    Heavy rate limits (~1 request/minute per user) and slow for large orgs.
    Prefer passing a known repo URL to create_agent when possible.
    """
    return _client().list_repositories()


@mcp.tool()
def list_agents(
    limit: Optional[int] = None,
    page_cursor: Optional[str] = None,
    pr_url: Optional[str] = None,
    include_archived: Optional[bool] = None,
) -> Dict[str, Any]:
    """List cloud agents (GET /v1/agents). Newest first. Use page_cursor from response nextCursor."""
    return _client().list_agents(
        limit=limit,
        page_cursor=page_cursor,
        pr_url=pr_url,
        include_archived=include_archived,
    )


@mcp.tool()
def get_agent(agent_id: str) -> Dict[str, Any]:
    """Get one agent including repos and latestRunId (GET /v1/agents/{id})."""
    return _client().get_agent(agent_id)


@mcp.tool()
def create_agent(
    prompt_text: str,
    repo_url: str = "",
    starting_ref: Optional[str] = None,
    pr_url: Optional[str] = None,
    model_id: Optional[str] = None,
    branch_name: Optional[str] = None,
    auto_create_pr: Optional[bool] = None,
    auto_generate_branch: Optional[bool] = None,
    skip_reviewer_request: Optional[bool] = None,
) -> Dict[str, Any]:
    """Create a cloud agent and start its first run (POST /v1/agents).

    Costs/quota apply on Cursor side. Use repo_url + starting_ref for a branch,
    or pr_url to work from an existing GitHub PR (url/starting_ref ignored).

    Args:
        prompt_text: Task instructions for the agent.
        repo_url: HTTPS GitHub repo URL (required unless pr_url is set).
        starting_ref: Optional branch, tag, or commit to start from.
        pr_url: Optional GitHub PR URL; when set, repo_url is not used.
        model_id: Optional; omit to use account default (see list_models).
        branch_name: Optional custom branch name for the agent.
        auto_create_pr: If true, Cursor may open a PR when the run completes.
        auto_generate_branch: When using pr_url, branch generation behavior.
        skip_reviewer_request: When auto_create_pr, skip requesting you as reviewer.
    """
    return _client().create_agent(
        prompt_text=prompt_text,
        repo_url=repo_url,
        starting_ref=starting_ref,
        pr_url=pr_url,
        model_id=model_id,
        branch_name=branch_name,
        auto_create_pr=auto_create_pr,
        auto_generate_branch=auto_generate_branch,
        skip_reviewer_request=skip_reviewer_request,
    )


@mcp.tool()
def create_run(agent_id: str, prompt_text: str) -> Dict[str, Any]:
    """Send a follow-up prompt to an existing agent (POST /v1/agents/{id}/runs).

    Returns 409 agent_busy if another run is CREATING/RUNNING.
    """
    return _client().create_run(agent_id, prompt_text)


@mcp.tool()
def list_runs(
    agent_id: str,
    limit: Optional[int] = None,
    page_cursor: Optional[str] = None,
) -> Dict[str, Any]:
    """List runs for an agent (GET /v1/agents/{id}/runs). page_cursor from nextCursor."""
    return _client().list_runs(agent_id, limit=limit, page_cursor=page_cursor)


@mcp.tool()
def get_run(agent_id: str, run_id: str) -> Dict[str, Any]:
    """Get run status (GET /v1/agents/{id}/runs/{runId})."""
    return _client().get_run(agent_id, run_id)


@mcp.tool()
def cancel_run(agent_id: str, run_id: str) -> Dict[str, Any]:
    """Cancel a run (POST .../cancel). Terminal; start a new run to continue."""
    return _client().cancel_run(agent_id, run_id)


@mcp.tool()
def list_artifacts(agent_id: str) -> Dict[str, Any]:
    """List artifact paths for an agent (GET /v1/agents/{id}/artifacts)."""
    return _client().list_artifacts(agent_id)


@mcp.tool()
def get_artifact_download_url(agent_id: str, path: str) -> Dict[str, Any]:
    """Get a short-lived presigned URL for an artifact path (GET .../artifacts/download).

    path must match list_artifacts (e.g. artifacts/screenshot.png).
    """
    return _client().get_artifact_download_url(agent_id, path)


@mcp.tool()
def archive_agent(agent_id: str) -> Any:
    """Archive an agent so it cannot accept new runs until unarchived."""
    return _client().archive_agent(agent_id)


@mcp.tool()
def unarchive_agent(agent_id: str) -> Any:
    """Unarchive an agent."""
    return _client().unarchive_agent(agent_id)


@mcp.tool()
def delete_agent(agent_id: str) -> Any:
    """Permanently delete an agent. Irreversible; prefer archive_agent to hide."""
    return _client().delete_agent(agent_id)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

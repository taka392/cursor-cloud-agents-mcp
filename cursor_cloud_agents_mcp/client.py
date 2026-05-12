"""Cursor Cloud Agents API v1 client (api.cursor.com).

Uses HTTP Basic auth: username = API key, password empty.
Docs: https://cursor.com/docs/cloud-agent/api/endpoints
OpenAPI: https://cursor.com/docs-static/cloud-agents-openapi.yaml
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

import requests

REQUEST_TIMEOUT = 30
REPOSITORIES_TIMEOUT = 120  # API docs: can take tens of seconds
DEFAULT_API_BASE = "https://api.cursor.com"


class CursorCloudAgentsError(RuntimeError):
    """Raised when the Cloud Agents API returns an error."""


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name, default) or "").strip()


class CursorCloudAgentsClient:
    """Cursor Cloud Agents API v1.

    Environment (MCP `env` block):
    - CURSOR_API_KEY: required (Integrations / cloud agents key; `crsr_...`).
    - CURSOR_API_BASE: optional, default https://api.cursor.com
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
    ) -> None:
        self.api_key = api_key or _env("CURSOR_API_KEY")
        if not self.api_key:
            raise CursorCloudAgentsError(
                "CURSOR_API_KEY is not set. Add it to the MCP server's env block."
            )
        self.api_base = (api_base or _env("CURSOR_API_BASE", DEFAULT_API_BASE)).rstrip(
            "/"
        )
        self._session = requests.Session()
        self._session.auth = (self.api_key, "")

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
        timeout: int = REQUEST_TIMEOUT,
    ) -> Any:
        if not path.startswith("/"):
            path = "/" + path
        url = f"{self.api_base}{path}"
        try:
            resp = self._session.request(
                method,
                url,
                params=params,
                json=json_body,
                timeout=timeout,
            )
        except requests.RequestException as exc:
            raise CursorCloudAgentsError(f"request failed: {exc}") from exc
        if resp.status_code >= 400:
            raise CursorCloudAgentsError(
                f"{resp.status_code} {method} {path}: {resp.text[:2000]}"
            )
        if resp.status_code == 204 or not (resp.content or "").strip():
            return {}
        try:
            return resp.json()
        except json.JSONDecodeError as exc:
            raise CursorCloudAgentsError(
                f"invalid JSON from {path}: {resp.text[:500]}"
            ) from exc

    # --- Metadata ---

    def verify(self) -> Dict[str, Any]:
        """GET /v1/me — API key metadata."""
        return self._request("GET", "/v1/me")

    def list_models(self) -> Dict[str, Any]:
        """GET /v1/models — model IDs for create_agent."""
        return self._request("GET", "/v1/models")

    def list_repositories(self) -> Dict[str, Any]:
        """GET /v1/repositories — GitHub repos via Cursor GitHub App.

        Strict rate limits (about 1/min per user); may be slow.
        """
        return self._request(
            "GET", "/v1/repositories", timeout=REPOSITORIES_TIMEOUT
        )

    # --- Agents ---

    def list_agents(
        self,
        *,
        limit: Optional[int] = None,
        page_cursor: Optional[str] = None,
        pr_url: Optional[str] = None,
        include_archived: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """GET /v1/agents"""
        params: Dict[str, Any] = {}
        if limit is not None:
            params["limit"] = limit
        if page_cursor:
            params["cursor"] = page_cursor
        if pr_url:
            params["prUrl"] = pr_url
        if include_archived is not None:
            params["includeArchived"] = include_archived
        return self._request("GET", "/v1/agents", params=params or None)

    def get_agent(self, agent_id: str) -> Dict[str, Any]:
        """GET /v1/agents/{id}"""
        return self._request("GET", f"/v1/agents/{agent_id}")

    def create_agent(
        self,
        *,
        prompt_text: str,
        repo_url: str = "",
        starting_ref: Optional[str] = None,
        pr_url: Optional[str] = None,
        model_id: Optional[str] = None,
        model_params: Optional[List[Dict[str, Any]]] = None,
        branch_name: Optional[str] = None,
        auto_create_pr: Optional[bool] = None,
        auto_generate_branch: Optional[bool] = None,
        skip_reviewer_request: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """POST /v1/agents — create cloud agent and enqueue first run.

        Provide either (repo_url) or (pr_url) for repos[0]. v1 supports one repo.
        """
        body: Dict[str, Any] = {
            "prompt": {"text": prompt_text},
        }
        if pr_url:
            repo: Dict[str, Any] = {"prUrl": pr_url}
            if auto_generate_branch is not None:
                body["autoGenerateBranch"] = auto_generate_branch
        else:
            if not repo_url:
                raise CursorCloudAgentsError(
                    "repo_url is required when pr_url is not set."
                )
            repo = {"url": repo_url}
            if starting_ref:
                repo["startingRef"] = starting_ref
        body["repos"] = [repo]

        if model_id:
            m: Dict[str, Any] = {"id": model_id}
            if model_params:
                m["params"] = model_params
            body["model"] = m
        if branch_name:
            body["branchName"] = branch_name
        if auto_create_pr is not None:
            body["autoCreatePR"] = auto_create_pr
        if skip_reviewer_request is not None:
            body["skipReviewerRequest"] = skip_reviewer_request

        return self._request("POST", "/v1/agents", json_body=body)

    def archive_agent(self, agent_id: str) -> Any:
        """POST /v1/agents/{id}/archive"""
        return self._request("POST", f"/v1/agents/{agent_id}/archive")

    def unarchive_agent(self, agent_id: str) -> Any:
        """POST /v1/agents/{id}/unarchive"""
        return self._request("POST", f"/v1/agents/{agent_id}/unarchive")

    def delete_agent(self, agent_id: str) -> Any:
        """DELETE /v1/agents/{id} — irreversible."""
        return self._request("DELETE", f"/v1/agents/{agent_id}")

    # --- Runs ---

    def create_run(self, agent_id: str, prompt_text: str) -> Dict[str, Any]:
        """POST /v1/agents/{id}/runs — follow-up prompt."""
        return self._request(
            "POST",
            f"/v1/agents/{agent_id}/runs",
            json_body={"prompt": {"text": prompt_text}},
        )

    def list_runs(
        self,
        agent_id: str,
        *,
        limit: Optional[int] = None,
        page_cursor: Optional[str] = None,
    ) -> Dict[str, Any]:
        """GET /v1/agents/{id}/runs"""
        params: Dict[str, Any] = {}
        if limit is not None:
            params["limit"] = limit
        if page_cursor:
            params["cursor"] = page_cursor
        return self._request(
            "GET",
            f"/v1/agents/{agent_id}/runs",
            params=params or None,
        )

    def get_run(self, agent_id: str, run_id: str) -> Dict[str, Any]:
        """GET /v1/agents/{id}/runs/{runId}"""
        return self._request("GET", f"/v1/agents/{agent_id}/runs/{run_id}")

    def cancel_run(self, agent_id: str, run_id: str) -> Dict[str, Any]:
        """POST /v1/agents/{id}/runs/{runId}/cancel"""
        return self._request(
            "POST",
            f"/v1/agents/{agent_id}/runs/{run_id}/cancel",
        )

    # --- Artifacts ---

    def list_artifacts(self, agent_id: str) -> Dict[str, Any]:
        """GET /v1/agents/{id}/artifacts"""
        return self._request("GET", f"/v1/agents/{agent_id}/artifacts")

    def get_artifact_download_url(
        self, agent_id: str, path: str
    ) -> Dict[str, Any]:
        """GET /v1/agents/{id}/artifacts/download?path=..."""
        return self._request(
            "GET",
            f"/v1/agents/{agent_id}/artifacts/download",
            params={"path": path},
        )

# MIT License
# Copyright (c) 2025 Surya Murugan
#
# Excerpt only: sdk/langgraph_approval_hub/client.py
# https://github.com/suryamr2002/langgraph-approval-hub
# The rest of that repository is not included.

import time
import requests
from typing import Literal, Optional


def _post_approval(
    hub_url: str,
    api_token: str,
    agent_name: str,
    action_description: str,
    assignee: str,
    assignee_type: Literal["person", "team"],
    agent_reasoning: Optional[str],
    escalate_to: Optional[str],
    timeout_minutes: int,
) -> str:
    """Create an approval request and return the approval_id."""
    try:
        response = requests.post(
            f"{hub_url}/api/interrupt",
            headers={
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json",
            },
            json={
                "agent_name": agent_name,
                "action_description": action_description,
                "agent_reasoning": agent_reasoning,
                "assignee": assignee,
                "assignee_type": assignee_type,
                "escalate_to": escalate_to,
                "timeout_minutes": timeout_minutes,
            },
            timeout=30,
        )
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Network error contacting approval hub: {exc}") from exc

    if response.status_code != 201:
        raise RuntimeError(f"Failed to create approval: {response.text}")

    return response.json()["approval_id"]


def _poll_status(hub_url: str, api_token: str, approval_id: str) -> dict:
    """Fetch the current status dict for an approval."""
    try:
        resp = requests.get(
            f"{hub_url}/api/approvals/{approval_id}",
            headers={"Authorization": f"Bearer {api_token}"},
            timeout=30,
        )
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Network error polling approval hub: {exc}") from exc
    return resp.json()


def _fetch_pending(hub_url: str, api_token: str) -> list:
    """Fetch all pending approvals from the hub."""
    try:
        resp = requests.get(
            f"{hub_url}/api/approvals",
            headers={"Authorization": f"Bearer {api_token}"},
            params={"status": "pending"},
            timeout=30,
        )
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Network error fetching pending approvals: {exc}") from exc

    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch pending approvals: {resp.text}")

    return resp.json().get("approvals", [])


def request_approval(
    hub_url: str,
    api_token: str,
    agent_name: str,
    action_description: str,
    assignee: str,
    assignee_type: Literal["person", "team"],
    agent_reasoning: Optional[str] = None,
    escalate_to: Optional[str] = None,
    timeout_minutes: int = 60,
    poll_interval: int = 10,
) -> Literal["approved", "rejected"]:
    """Submit an approval request and block until a human decides.

    Returns "approved" or "rejected". Expired is returned as "rejected".
    """
    approval_id = _post_approval(
        hub_url, api_token, agent_name, action_description,
        assignee, assignee_type, agent_reasoning, escalate_to, timeout_minutes,
    )
    deadline = time.monotonic() + timeout_minutes * 60

    while True:
        if time.monotonic() >= deadline:
            raise TimeoutError(
                f"No decision received for approval {approval_id} within {timeout_minutes} minutes"
            )

        data = _poll_status(hub_url, api_token, approval_id)
        status = data.get("status")

        if status in ("approved", "rejected", "expired"):
            return "approved" if status == "approved" else "rejected"

        time.sleep(poll_interval)


def submit_approval(
    hub_url: str,
    api_token: str,
    agent_name: str,
    action_description: str,
    assignee: str,
    assignee_type: Literal["person", "team"],
    agent_reasoning: Optional[str] = None,
    escalate_to: Optional[str] = None,
    timeout_minutes: int = 60,
) -> str:
    """Submit an approval request and return immediately with the approval_id."""
    return _post_approval(
        hub_url, api_token, agent_name, action_description,
        assignee, assignee_type, agent_reasoning, escalate_to, timeout_minutes,
    )


def get_decision(
    hub_url: str,
    api_token: str,
    approval_id: str,
) -> Optional[Literal["approved", "rejected", "expired", "pending", "escalated"]]:
    """Check the current decision for a previously submitted approval."""
    data = _poll_status(hub_url, api_token, approval_id)
    return data.get("status")


def get_pending(
    hub_url: str,
    api_token: str,
) -> list:
    """Return all approvals that are currently pending."""
    return _fetch_pending(hub_url, api_token)

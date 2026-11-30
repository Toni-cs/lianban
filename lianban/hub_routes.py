"""给已引进的 client.py 提供本地地址。

client 会请求：
- POST {hub}/api/interrupt
- GET  {hub}/api/approvals/{id}
- GET  {hub}/api/approvals?status=pending

本路由挂在 /hub，因此 hub_url 填 http://127.0.0.1:8814/hub。
"""
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from lianban.config import settings
from lianban.db import get_db
from lianban.hub import list_by_status, open_interrupt, read_approval, to_record
from lianban.turns import expire_pending

router = APIRouter()


class InterruptIn(BaseModel):
    agent_name: str = Field(min_length=1, max_length=64)
    action_description: str = Field(min_length=1, max_length=500)
    assignee: str = Field(default="", max_length=64)
    assignee_type: str = Field(default="person", pattern="^(person|team)$")
    agent_reasoning: str | None = Field(default=None, max_length=2000)
    escalate_to: str | None = Field(default=None, max_length=64)
    timeout_minutes: int = Field(default=10, ge=1, le=120)


def _check_token(authorization: str | None) -> None:
    expected = settings.hub_token.strip()
    if not expected:
        return
    if authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="审批接口令牌不对")


@router.post("/interrupt", status_code=201)
def create_interrupt(
    payload: InterruptIn,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> dict:
    _check_token(authorization)
    approval = open_interrupt(
        db,
        agent_name=payload.agent_name,
        action_description=payload.action_description,
        assignee=payload.assignee,
        assignee_type=payload.assignee_type,
        agent_reasoning=payload.agent_reasoning,
        escalate_to=payload.escalate_to,
        timeout_minutes=payload.timeout_minutes,
    )
    return {"approval_id": approval.id}


@router.get("/approvals/{approval_id}")
def approval_status(
    approval_id: str,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> dict:
    _check_token(authorization)
    expire_pending(db)
    found = read_approval(db, approval_id)
    if found is None:
        raise HTTPException(status_code=404, detail="没有这条确认")
    item, name = found
    return to_record(item, name)


@router.get("/approvals")
def approvals(
    status: str = "pending",
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> dict:
    _check_token(authorization)
    expire_pending(db)
    return {"approvals": list_by_status(db, status)}

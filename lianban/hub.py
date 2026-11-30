"""本地确认接口，对接 third_party/langgraph-approval-hub/client.py。

只实现该文件实际请求的三个地址，不运行它的线上服务，也不调用会阻塞的 request_approval。
"""
import json
from datetime import datetime

from sqlalchemy.orm import Session

from lianban.gate import hold_until
from lianban.models import Approval, Bot
from lianban.util import new_id

OPEN_STATUSES = ("pending", "escalated")


def clamp_minutes(value: int | None) -> int:
    if value is None:
        return 10
    try:
        minutes = int(value)
    except (TypeError, ValueError):
        return 10
    return min(120, max(1, minutes))


def meta_of(item: Approval) -> dict:
    try:
        payload = json.loads(item.payload or "{}")
    except json.JSONDecodeError:
        return {}
    hub = payload.get("hub") if isinstance(payload, dict) else None
    return hub if isinstance(hub, dict) else {}


def to_record(item: Approval, agent_name: str) -> dict:
    meta = meta_of(item)
    return {
        "approval_id": item.id,
        "status": item.status,
        "agent_name": meta.get("agent_name") or agent_name,
        "action_description": meta.get("action_description") or item.action,
        "agent_reasoning": meta.get("agent_reasoning") or item.detail,
        "assignee": meta.get("assignee") or "",
        "assignee_type": meta.get("assignee_type") or "person",
        "escalate_to": meta.get("escalate_to") or "",
        "timeout_minutes": meta.get("timeout_minutes") or 10,
    }


def ensure_bot(db: Session, agent_name: str) -> Bot:
    name = (agent_name or "队友").strip()[:64] or "队友"
    found = db.query(Bot).filter(Bot.name == name).one_or_none()
    if found is not None:
        return found
    bot = Bot(id=new_id(), name=name, role="外部代理", persona="确认由本地审批接口接收，执行前仍要人点同意。")
    db.add(bot)
    db.flush()
    return bot


def open_interrupt(
    db: Session,
    *,
    agent_name: str,
    action_description: str,
    assignee: str,
    assignee_type: str,
    agent_reasoning: str | None = None,
    escalate_to: str | None = None,
    timeout_minutes: int | None = None,
) -> Approval:
    minutes = clamp_minutes(timeout_minutes)
    action = (action_description or "需要确认").strip()[:128] or "需要确认"
    bot = ensure_bot(db, agent_name)
    hub = {
        "agent_name": bot.name,
        "action_description": action,
        "agent_reasoning": (agent_reasoning or "").strip(),
        "assignee": (assignee or "").strip()[:64],
        "assignee_type": "team" if assignee_type == "team" else "person",
        "escalate_to": (escalate_to or "").strip()[:64],
        "timeout_minutes": minutes,
    }
    approval = Approval(
        id=new_id(),
        bot_id=bot.id,
        action=action,
        detail=hub["agent_reasoning"] or action,
        kind="hub",
        payload=json.dumps({"hub": hub}, ensure_ascii=False),
        status="pending",
        expires_at=hold_until(minutes),
    )
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


def read_approval(db: Session, approval_id: str) -> tuple[Approval, str] | None:
    row = (
        db.query(Approval, Bot.name)
        .join(Bot, Bot.id == Approval.bot_id)
        .filter(Approval.id == approval_id)
        .one_or_none()
    )
    if row is None:
        return None
    return row[0], row[1]


def list_by_status(db: Session, status: str) -> list[dict]:
    query = db.query(Approval, Bot.name).join(Bot, Bot.id == Approval.bot_id)
    if status:
        query = query.filter(Approval.status == status)
    rows = query.order_by(Approval.created_at.desc()).all()
    return [to_record(item, name) for item, name in rows]


def settle_timeout(item: Approval, at: datetime) -> str | None:
    """到点后：有升级人则改为 escalated 并再等一轮，否则 expired。两种都不执行。"""
    if item.status not in OPEN_STATUSES or item.expires_at is None or at < item.expires_at:
        return None
    meta = meta_of(item)
    if item.status == "pending" and meta.get("escalate_to"):
        item.status = "escalated"
        item.expires_at = hold_until(clamp_minutes(meta.get("timeout_minutes")), at)
        return "escalated"
    item.status = "expired"
    item.decided_at = at
    return "expired"

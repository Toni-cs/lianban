"""确认卡片的时限。超时未决算拒绝，不执行动作。

是否放行只采用 LangGraph Approval Hub 的 client.py 里这一条：
approved 可以执行，rejected 和 expired 都不执行。
不调用该文件里的 request_approval、submit_approval、get_pending，也不连接它的线上服务。
"""
from datetime import datetime, timedelta

from lianban.util import now

DEFAULT_HOLD_MINUTES = 10


def hold_until(minutes: int = DEFAULT_HOLD_MINUTES, at: datetime | None = None) -> datetime:
    start = at or now()
    return start + timedelta(minutes=minutes)


def timed_out(status: str, expires_at: datetime | None, at: datetime | None = None) -> bool:
    if status != "pending" or expires_at is None:
        return False
    return (at or now()) >= expires_at


def may_execute(status: str) -> bool:
    """与 client.request_approval 的返回值一致：只有 approved 为真。"""
    return status == "approved"

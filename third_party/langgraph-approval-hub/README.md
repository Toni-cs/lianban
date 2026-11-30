# Vendored excerpt

Only `client.py` from LangGraph Approval Hub is kept here.

Not included: the Next.js app, dashboard, Supabase schema, tests, or demo notebook.

`lianban/gate.py` uses one outcome from `request_approval`: `approved` may run; `rejected` and `expired` do not.

`lianban/hub_routes.py` serves the three URLs this client calls, on this computer:

- `POST /hub/api/interrupt`
- `GET /hub/api/approvals/{id}`
- `GET /hub/api/approvals?status=pending`

Point `hub_url` at `http://127.0.0.1:8814/hub`. Do not point it at the upstream hosted hub. `request_approval` stays unused because it blocks the caller.

Source: https://github.com/suryamr2002/langgraph-approval-hub
File: `sdk/langgraph_approval_hub/client.py`
License: MIT. Copyright (c) 2025 Surya Murugan.

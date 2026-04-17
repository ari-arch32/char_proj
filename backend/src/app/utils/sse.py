from __future__ import annotations

import json


def encode_sse(data: dict[str, object], event: str = "message") -> str:
    payload = json.dumps(data)
    return f"event: {event}\ndata: {payload}\n\n"

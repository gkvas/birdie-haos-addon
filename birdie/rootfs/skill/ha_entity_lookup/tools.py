"""Read-only Home Assistant entity search for Birdie.

The HA MCP Server only exposes entities that are exposed to Assist and has no
way to search by device or room. This tool asks Home Assistant itself (template
API) so the agent can answer questions such as "which room is the thermostat
with the low battery in?".

It deliberately bypasses the Assist exposure list (read-only); the add-on option
``enable_entity_lookup`` turns it off.

Configuration (environment, exported by run.sh): ``HA_URL``, ``HA_TOKEN``.
"""

from __future__ import annotations

import json
import os
from typing import Any

import requests

MAX_LIMIT = 100

# Rendered inside Home Assistant. ``words`` and ``limit`` are passed as template
# variables, never interpolated into the template text.
_TEMPLATE = """
{%- set ns = namespace(rows=[], total=0) -%}
{%- for s in states -%}
  {%- set dev = device_attr(s.entity_id, 'name_by_user') or device_attr(s.entity_id, 'name') or '' -%}
  {%- set area = area_name(s.entity_id) or '' -%}
  {%- set dc = s.attributes.device_class or '' -%}
  {%- set hay = (s.entity_id ~ ' ' ~ s.name ~ ' ' ~ dev ~ ' ' ~ area ~ ' ' ~ dc) | lower -%}
  {%- set m = namespace(ok=true) -%}
  {%- for w in words -%}{%- if w not in hay -%}{%- set m.ok = false -%}{%- endif -%}{%- endfor -%}
  {%- if m.ok -%}
    {%- set ns.total = ns.total + 1 -%}
    {%- if ns.total <= limit -%}
      {%- set ns.rows = ns.rows + [{
        'entity_id': s.entity_id,
        'name': s.name,
        'state': s.state ~ (s.attributes.unit_of_measurement or ''),
        'device_class': dc,
        'room': area or 'unknown',
        'device': dev,
      }] -%}
    {%- endif -%}
  {%- endif -%}
{%- endfor -%}
{{ {'total_matches': ns.total, 'shown': ns.rows | length, 'entities': ns.rows} | tojson }}
"""


def search_entities(query: str, limit: int | None = 40) -> Any:
    """Return all HA entities whose id/name/device/room/device_class contain every word of *query*."""
    words = [w for w in str(query or "").lower().split() if w]
    if not words:
        return {"error": "query must contain at least one word"}
    try:
        limit = int(limit) if limit is not None else 40
    except (TypeError, ValueError):
        limit = 40
    limit = min(max(limit, 1), MAX_LIMIT)

    url = os.environ.get("HA_URL", "").rstrip("/")
    token = os.environ.get("HA_TOKEN", "")
    if not url or not token:
        return {"error": "HA_URL / HA_TOKEN are not set; entity lookup is unavailable"}

    try:
        resp = requests.post(
            f"{url}/api/template",
            headers={"Authorization": f"Bearer {token}"},
            json={"template": _TEMPLATE, "variables": {"words": words, "limit": limit}},
            timeout=30,
        )
        resp.raise_for_status()
        result = json.loads(resp.text)
    except Exception as exc:  # report to the model instead of crashing the turn
        return {"error": f"Home Assistant lookup failed: {exc}"}

    if result.get("total_matches", 0) > result.get("shown", 0):
        result["note"] = "More entities matched than shown; narrow the query with more words."
    return result

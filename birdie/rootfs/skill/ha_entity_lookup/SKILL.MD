---
name: ha_entity_lookup
version: 1.0.0
description: Read-only search across ALL Home Assistant entities (state, room, device), including ones not exposed to Assist
tags: [home_assistant, read_only]
enabled_by_default: false
always_inject: true
---

The Home Assistant MCP tools (GetLiveContext, ...) only show entities that are
exposed to Assist. When a question is about something they do not show - a
sensor, a battery, which room or device an entity belongs to - call
`search_entities` instead of retrying the MCP tools. It is read-only.

If you still cannot find what was asked for after about three tool calls, stop
searching and tell the user briefly what is missing (for example: the device
has no room assigned in Home Assistant).

## Tools

### search_entities
description: Read-only search over all Home Assistant entities, whether or not they are exposed to Assist. Returns entity_id, name, current state (with unit), device_class, room (area) and device for every entity matching ALL given words. For binary battery sensors, state "on" means the battery is low.
entrypoint: python:ha_entity_lookup.tools.search_entities
schema:
  type: object
  properties:
    query:
      type: string
      description: One or more words; every word must occur in the entity_id, name, device name, room or device_class. Examples - "battery", "wth battery", "kitchen temperature", "update".
    limit:
      type: integer
      description: Maximum number of entities to return (1-100, default 40)
      default: 40
  required: [query]

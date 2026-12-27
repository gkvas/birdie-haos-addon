# Birdie

Birdie is a LangGraph agent that uses an LLM provider of your choice as its brain
and the **Home Assistant MCP Server** as its tools. Talk to it from the terminal in
the sidebar.

## Configuration

| Option | Description |
|---|---|
| `vendor` | LLM provider: `mistral` (default), `anthropic`, or `openai`. |
| `model` | Model name for the vendor. Default `mistral-large-latest` (e.g. `claude-sonnet-4-6`, `gpt-4o`). |
| `api_key` | API key for the selected vendor (required). |
| `ha_token` | A Home Assistant long-lived access token (required). Profile → Security → Long-lived access tokens. |
| `ha_url` | Internal URL to HA core. Default `http://homeassistant:8123` — leave as-is. |
| `extra_skills` | Extra Birdie skills to enable, e.g. `["Shell", "DuckDuckGo"]`. Off by default. |
| `enable_entity_lookup` | Give Birdie a read-only `search_entities` tool that finds any entity by name, device, room or device class and returns its state. Bypasses the Assist exposure list for reading. Default off. See "Entity lookup" below. |
| `enable_conversation_api` | Start the HTTP bridge (port 7682) used by the Birdie Conversation integration so you can talk to Birdie via Assist. Default on. |
| `api_secret` | Shared secret required by the conversation bridge. Leave empty to disable the bridge even if `enable_conversation_api` is on. |

## Conversation agent (Assist)

To talk to Birdie through Home Assistant Assist (chat/voice), set `api_secret`, then
install the `birdie_conversation` custom integration and point it at this add-on's host
port 7682. See the repository README's "Conversation agent (Assist)" section for the
full steps.

## Before first use

1. Enable the **Model Context Protocol Server** integration in Home Assistant
   (Settings → Devices & Services → Add Integration), exposing the `Assist` API.
2. Expose the entities Birdie may control under Settings → Voice assistants → Expose.

## Entity lookup

The MCP Server only shows Birdie the entities you exposed to Assist, and it cannot
search by device or room. With `enable_entity_lookup: true`, Birdie also
gets a read-only `search_entities` tool that asks Home Assistant directly, so it can
answer questions like *"which room is the thermostat with the low battery in?"*.

The option is **off by default** because this tool **ignores the Assist exposure list**: names and states of
any entity (presence, locks, alarm, ...) can end up in a request to your LLM
provider when Birdie searches for them. It can never change anything - controlling
devices still only works for exposed entities. Leave the option off if you want
Home Assistant's exposure list to stay the only boundary for what Birdie can see.

Rooms come from Home Assistant areas; devices without an area are reported as
room `unknown`.

## Usage

Open **Birdie** from the sidebar. The `home_assistant` skill is enabled
automatically — try:

- `what is the temperature in the office?`
- `turn off the kitchen light`
- `/skill list` to see all skills and their status

Sessions and long-term memory persist across restarts (stored in `/data`).

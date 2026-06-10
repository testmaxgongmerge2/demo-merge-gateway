# demo-merge-gateway

Demo service for **AgentForge**: a model gateway that routes LLM completion
requests across providers, plus connectors to third-party tools (Slack,
GitHub, Jira) via Merge Gateway. Used for internal testing and demos.

## Structure

```
src/
  models/
    registry.py          # Routes requests to the right provider
    providers/
      base.py            # Provider interface
      anthropic.py       # Opus 4.5 ✅ | Claude 3.5 Sonnet 🟡 (AGE-12)
      google.py          # Gemini Pro models ✅ (AGE-11)
      mistral.py         # 🟡 in progress (AGE-9)
  connectors/
    slack/
      config.py          # OAuth credentials, endpoints, scopes
      oauth_client.py    # OAuth v2 flow: authorize URL, code exchange, health check
      token_store.py     # Token storage + refresh (rotation)
```

## Issue tracker (Linear — Merge Gateway project)

| Issue  | Status      | Summary                                            |
|--------|-------------|----------------------------------------------------|
| AGE-21 | Backlog 🔴  | [SECURITY][High] Slack Connector OAuth Auth Issue  |
| AGE-12 | In Progress | Add support for Anthropic Claude 3.5 Sonnet        |
| AGE-9  | In Progress | Add support for Mistral model                      |
| AGE-15 | Backlog     | Add support for Meta Llama 3.2 models              |
| AGE-14 | Backlog     | Add support for xAI Grok-2 model                   |
| AGE-13 | Backlog     | Add support for Cohere Command R+ model            |
| AGE-10 | Done ✅     | Add support for Opus 4.5                           |
| AGE-11 | Done ✅     | Add support for Google Gemini Pro models           |

## Local setup

```bash
export ANTHROPIC_API_KEY=...
export GOOGLE_API_KEY=...
export SLACK_CLIENT_ID=...
export SLACK_CLIENT_SECRET=...
export SLACK_REDIRECT_URI=https://gateway.merge-demo.dev/oauth/slack/callback
pip install requests
```

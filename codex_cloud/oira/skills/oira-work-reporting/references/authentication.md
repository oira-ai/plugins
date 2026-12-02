# Authentication in Codex Cloud

Use a dedicated Oira installation for this host and environment (https://oira-oira.com).
Never borrow another app's key or OAuth token. Authentication does not grant
project access or permission to report. Approve exact projects separately.
Report only the tests actually completed. No history import or automatic hooks
are qualified for this host.

## Browser OAuth required by this host

This published OpenAI cloud connection requires OAuth; it cannot present a custom installation key.
Install the remote Oira plugin in the account/workspace used by the cloud task, if that host exposes remote MCP plugins. Verify its tools inside that cloud task. Local config.toml and desktop installations do not establish cloud availability; if the host offers no MCP tools, this route is unavailable.
Do not upload a key adapter, hooks or Python to a remote-only marketplace package.
The OpenAI public directory connection does not accept a custom API key.

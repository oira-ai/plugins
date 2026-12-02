# Authentication in Grok Bot

Use a dedicated Oira installation for this host and environment (https://oira-oira.com).
Never borrow another app's key or OAuth token. Authentication does not grant
project access or permission to report. Approve exact projects separately.
Report only the tests actually completed. No history import or automatic hooks
are qualified for this host.

## Installation key (default for a private connector)

First verify this account offers a private bearer-token or Authorization
request-header field for a personal MCP connector. If that field is absent,
use OAuth below and report the limitation. A desktop config is not forwarded
to a cloud task.

Create a dedicated installation key in Oira Connections or account Installation
keys and approve its exact projects there. Enter it yourself only in the host's
private credential field. Server: `https://oira-oira.com/mcp`; header name: `Authorization`;
value: `Bearer` followed by a space and the key. Do not put a real key in this
package, a URL, source, an ordinary configuration file, a model prompt or chat.
In Claude custom connectors choose “No sign in” when this request header is the
sole credential; Oira still authenticates every request with the key.

Never put a member's key into a team-shared connector or shared plugin variable:
every teammate would act as that member. Use individual OAuth for that shared
configuration. Check actual tools and exact-target consent inside the chosen
cloud session; a saved setting is not a successful connection test.

## Browser OAuth (optional)

Add a remote Streamable HTTP MCP connector to the Bot, using browser OAuth with PKCE. Enable Oira for the selected Bot and verify its tools there; local computer configurations do not configure the Bot’s cloud computer.
Use `https://oira-oira.com/mcp` and this host's own browser sign-in. Do not borrow local tokens.

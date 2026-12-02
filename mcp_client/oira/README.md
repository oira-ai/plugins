# Oira for Any MCP client

Review candidate 0.13.0; real-host acceptance and marketplace approval pending.

Add the HTTPS URL as a Streamable HTTP server in your client. The client must support OAuth discovery, dynamic client registration and PKCE, or an explicitly registered OAuth client. Complete browser consent and load the supplied workflow instructions. An arbitrary client without those capabilities is not qualified.

Use `https://oira-oira.com/mcp` with this host's browser OAuth. Review and load the
complete `skills/oira-work-reporting` folder and its schema. Local/CLI packages include local preflight; remote packages use hosted preparation,
or attach its workflow instructions where the remote host supports them.
`plugin.json` is package metadata; only documented native loaders are claimed.
For web hosts, configure the remote server through the host's UI. A JSON file
on your computer is not automatically forwarded to a cloud conversation.

For Pi, run `pi install npm:@oira-oira/pi` for this package, or
download the repository and run `pi install ./pi/oira` from its root.
Pi 1.7.0 supports native MCP. Run `pi mcp add oira --url https://oira-oira.com/mcp`,
`pi mcp login oira`, then `pi mcp list`. The package installs the skill;
the separate MCP command configures the native connection. Python 3.11+ is
required for the bundled local preflight.
For Antigravity, run `agy plugin validate --strict ./antigravity/oira`,
`agy plugin install ./antigravity/oira`, then `agy plugin list`.
For jcode, merge `mcp.json` only where supported and check `jcode mcp --help`
first. Stable 0.95.0 lacks the development documentation's login/test commands;
this route remains unqualified. A handshake is not a report/receipt test.

Retain every other MCP entry and let the host own its OAuth tokens. No credentials
are bundled. No automatic hooks or history import are offered. Check actual tools,
exact-target consent, a real authorized report, receipt recovery and revocation
before marking this host ready. No marketplace registration is implied.

[Official host documentation](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)

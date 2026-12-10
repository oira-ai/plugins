# Oira for Pi

Package 0.15.0. Verified with an installation key in Pi 1.7.0 on macOS arm64. OAuth and other systems still need real-host testing. Vendor-directory publication is separate.

Read [authentication and setup](skills/oira-work-reporting/references/authentication.md).
Use the installation-key route by default where supported; browser OAuth remains
optional. OpenAI public cloud connections require OAuth.

Use `https://oira-oira.com/mcp` with this installation's chosen authentication. Review and load the
complete `skills/oira-work-reporting` folder and its schema. Local/CLI packages include local preflight; remote packages use hosted preparation,
or attach its workflow instructions where the remote host supports them.
`plugin.json` is package metadata; only documented native loaders are claimed.
For web hosts, configure the remote server through the host's UI. A JSON file
on your computer is not automatically forwarded to a cloud conversation.

For Pi, run `pi install npm:@oira-oira/pi` for this package, or
download the repository and run `pi install ./pi/oira` from its root.
Pi 1.7.0 supports native MCP. The default key route uses the bundled vault-backed
stdio adapter; follow the authentication guide. If you choose OAuth instead, run
`pi mcp add oira --url https://oira-oira.com/mcp`, `pi mcp login oira`, then `pi mcp list`.
The package installs the skill; authentication setup configures its connection.
Python 3.11+ is required for local preflight and the key adapter.

Retain every other MCP entry and let the host own its OAuth tokens. No credentials
are bundled. No automatic hooks or history import are offered. Check actual tools,
exact-target consent, a real authorized report, receipt recovery and revocation
before marking this host ready. No marketplace registration is implied.

[Official host documentation](https://docs.pi.dev/latest/mcp)

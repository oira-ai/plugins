# Oira for jcode

Package 0.14.0. Installed-host acceptance is pending. Vendor-directory publication is separate.

Read [authentication and setup](skills/oira-work-reporting/references/authentication.md).
Use the installation-key route by default where supported; browser OAuth remains
optional. OpenAI public cloud connections require OAuth.

Use `https://oira-oira.com/mcp` with this installation's chosen authentication. Review and load the
complete `skills/oira-work-reporting` folder and its schema. Local/CLI packages include local preflight; remote packages use hosted preparation,
or attach its workflow instructions where the remote host supports them.
`plugin.json` is package metadata; only documented native loaders are claimed.
For web hosts, configure the remote server through the host's UI. A JSON file
on your computer is not automatically forwarded to a cloud conversation.

For jcode, merge `mcp.json` only where supported and check `jcode mcp --help`
first. Stable 0.95.0 lacks the development documentation's login/test commands;
this route remains unqualified. A handshake is not a report/receipt test.

Retain every other MCP entry and let the host own its OAuth tokens. No credentials
are bundled. No automatic hooks or history import are offered. Check actual tools,
exact-target consent, a real authorized report, receipt recovery and revocation
before marking this host ready. No marketplace registration is implied.

[Official host documentation](https://github.com/1jehuang/jcode/blob/master/docs/MCP_REMOTE.md)

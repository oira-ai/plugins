# Authentication in jcode

Use a dedicated Oira installation for this host and environment (https://oira-oira.com).
Never borrow another app's key or OAuth token. Authentication does not grant
project access or permission to report. Approve exact projects separately.
Report only the tests actually completed. No history import or automatic hooks
are qualified for this host.

## Installation key (default)

1. Install the native package and its reporting skill once. For Pi use
   `pi install npm:@oira-oira/pi` (development: install the local package).
   Do not copy another skill into a native skill search root.
2. In Oira Connections choose this host and copy its installation-key setup
   prompt, or create a dedicated key in account Installation keys. It has no
   project grants yet. Never put its value in commands, source or ordinary config.
3. Keep a private transport directory outside package-manager caches, for
   example `~/.oira/key-transports/production/jcode/oira`.
   Copy only this skill's `scripts/oira_key_mcp.py` and `scripts/key-requirements.txt`
   into its `scripts/` directory. Preserve existing owned edits and its
   `references/key-installation.json`. The native package remains the sole skill.
4. Create a Python 3.11+ venv in the transport directory and use its Python to
   install `scripts/key-requirements.txt`. Run that Python with
   `scripts/oira_key_mcp.py login`, then enter the key at its masked prompt.
   Automation may use `login --stdin` with private process stdin. The helper
   authenticates against Oira and stores the key in macOS Keychain, Windows
   Credential Vault or Linux Secret Service. A locked/missing vault is a repair
   condition; there is no plaintext fallback. Never read the secret back.
5. Add a personal stdio MCP server named `oira-key` with `command` set to the absolute venv Python and `args` set to `["<absolute transport>/scripts/oira_key_mcp.py", "serve"]` using this host's documented config. Check native tool discovery. Configuration contains paths only. If an Oira OAuth entry already
   exists, obtain the explicit migration choice, verify the key route, then
   remove only that old Oira entry. Preserve unrelated servers and permissions.
6. In account Installation keys authorize this key for the exact company and
   project. Through `oira-key`, inspect `oira_connection_status`, freeze its
   exact target and run the non-work `oira_verify_setup` check. Do not invent a
   report. Follow the reporting skill for genuine authorized work and receipt
   recovery. Context reads require separate consent.

Package upgrades must preserve the private transport, its nonsecret metadata and
vault owner. Refresh transport code deliberately without replacing metadata or
copying a key to another app. `forget-local` removes the local credential only;
server rotation/revocation is managed in Oira Installation keys.

## Browser OAuth (optional)

Choose this route explicitly instead of the key transport. Merge the supplied mcp.json into ~/.jcode/mcp.json or the project .mcp.json, preserving other servers. Check jcode mcp --help before using the documented login/test commands: the tested stable 0.95.0 binary does not expose them, although development documentation does. Until a release provides the route and passes OAuth/tool checks, this host remains unqualified. Load the packaged reporting workflow only where supported.
Use `https://oira-oira.com/mcp`; keep tokens owned by the native host. Do not configure both
routes as active Oira owners. A key avoids OAuth refresh requirements; network
failures still require reconnection and stable-reference receipt recovery.

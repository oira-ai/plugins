# Oira integrations 0.14.0

The catalogue includes Claude Code, Codex, Claude Code Cloud, Claude web/desktop
(`claude_web`), Codex Cloud, ChatGPT, Grok, Grok Bot, Grok cloud agents,
Antigravity, Cursor and its cloud agents, Pi, jcode, Kiro, GitHub Copilot and
generic MCP clients. Each host has independent project consent and credentials.

Installation keys are the default where supported, with optional browser OAuth.
Pi uses native MCP and a vault-backed stdio adapter; its model-provider login is
separate. Personal remote connectors use private credential fields when the
account offers them. Do not put one member's key into a shared team connector;
use individual OAuth there. ChatGPT's published connection requires OAuth
because that host cannot present a custom key. Read the selected package's
README and authentication guide. A documented recipe is not real-host certification.

Remote hosts without local execution require hosted `oira_prepare_work_update`;
if unavailable, no report is sent. Additional cloud/local hosts have no history
import or automatic hooks. The native Codex and Claude Code hook packages are
separate from hook-free remote review packages. OpenAI's approved 0.13.0 package
is published; source and vendor directory versions can differ.

<p align="center"><img src="codex/oira/assets/logo.png" width="96" alt="Oira"></p>

# Oira for Claude Code, Codex, Kiro, GitHub Copilot and Cursor

[Oira](https://oira-oira.com) keeps your team's work current from the coding you
already do. This repository is the plugin marketplace for the Oira plugin in
Claude Code, Codex and GitHub Copilot, and the package source for Kiro and
Cursor.

Package version **0.12.9** exposes company-context tools in the manual host
recipes and gives agents concrete guidance for consulting company evidence,
resuming pending checks and recognizing incomplete answers. Context reads still
need their own permission. Existing installations may need normal browser
reauthorization to add the newly requested scopes.

Setup starts or resumes browser-approved history imports using the selected
period. Codex requires native hook trust; Claude Code loads hooks from the
enabled plugin automatically. Native host qualification and directory acceptance
remain pending. The standalone CLI 0.11.1 testing preview is versioned separately.
No credentials are embedded; users authorize projects through Oira.

Consent already suggests optional permissions and 30 days of history. Repeated
custom-period catch-up and queue/recovery improvements require the matching
application release. Publishing this package does not deploy the application.
Existing consent and additional coding-host permissions still apply.

Reporting needs **Python 3.11 or later** on the machine where the coding app
runs: before every update the plugin runs a small local check
(`scripts/prepare_work_update.py`, standard library only, no network) on the
exact update it is about to send.

This check reads only the candidate JSON on standard input (or the explicit
reference-generation arguments). It does not read environment variables,
credential files or authentication tokens. Secret names and URL patterns in
its source are used to reject sensitive update text, never to fetch or send
credentials. Normal installation uses the coding app's separate Oira MCP OAuth
connection. Authenticated Oira setup can instead prepare a prompt containing a
permanent Oira installation key, after account ownership proof. That key remains
in the coding agent's saved chat. The optional local MCP adapter stores it in
the OS credential vault and needs an isolated Python environment with the pinned
dependencies in `scripts/key-requirements.txt`. You still approve exact company
projects through Oira; creating a key alone grants none. The two authentication
routes are alternatives. For Codex and Claude Code, key setup installs the
complete native plugin, including its reporting hooks; the Python environment
stays outside the plugin cache. The choice to report automatically is part of setup. Codex also requires native
hook review; Claude Code hooks load with the enabled plugin. Company-context queries also need separate permission and an
available Oira context service. No Oira CLI download is required for either route.

When a current company-context answer includes citation hints, ask your agent
to save them with the operation's notes. A saved hint can select the same
record in a separate follow-up under current access. Keep broad work
continuation questions free of exact selectors so Oira can discover relevant
work.

## Install

In the [Oira setup guide](https://oira-oira.com/coding-agent-help), choose **Use a setup prompt** to let your local coding agent guide installation, or **Install yourself** for the normal instructions below. The prompt option needs no Oira CLI download. Native sign-in, project choice and any required new chat remain explicit.

### Claude Code

Use **Terminal on macOS/Linux** or **PowerShell on Windows**, outside the Claude
chat box. Run these commands on the same computer and user account as Claude
desktop; for Windows desktop, use native PowerShell, not WSL.

First check the prerequisites:

    git --version
    claude --version

Both must print a version. If Git is missing, [install Git](https://git-scm.com/downloads).
If `claude` is missing, use [Anthropic's official installer](https://code.claude.com/docs/en/setup):

- macOS/Linux: `curl -fsSL https://claude.ai/install.sh | bash`
- Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`

Follow the installer's PATH instructions, reopen the terminal and repeat the
checks. Installing Claude desktop alone may not put `claude` on your PATH.

Then run each command in order:

    claude plugin marketplace add https://github.com/oira-ai/plugins.git
    claude plugin install oira@oira --scope user
    claude plugin list --json

The source is public: no GitHub invitation is required. Wait for
`Successfully added marketplace: oira`, then `Successfully installed plugin:
oira@oira (scope: user)`. The final command must list `oira@oira`, user scope,
`enabled: true` and MCP URL `https://oira-oira.com/mcp`.

Quit and reopen Claude. In desktop, choose **Code**, open a **local** project
and check **+ → Plugins → Manage plugins**. In the terminal, start `claude`
from your project folder. Start a new chat for setup below. Cloud sessions do
not load the plugin installed on your machine. If pasting an install command
opens a plugin browser, return to your operating system's terminal.

For an existing installation, fetch the latest published version, then restart
Claude:

    claude plugin marketplace update oira
    claude plugin update oira@oira --scope user

If installed but disabled, run `claude plugin enable oira@oira --scope user`.

### Codex

**Codex.** Open Plugins, choose **+** and **Add a marketplace**, and enter
`oira-ai/plugins`. Then search for Oira and click **+**. From a
terminal, the same source is added with:

    codex plugin marketplace add oira-ai/plugins

If you have the macOS desktop app but no `codex` command, the
[Oira setup guide](https://oira-oira.com/coding-agent-help) includes a copyable
command that finds the app's bundled CLI. On Windows, use PowerShell and the
same user account as the desktop app. Install Git if cloning is unavailable.
Registration adds the source; install and enable **Oira** in Plugins, then
start a new chat. Existing sources can be refreshed with
`codex plugin marketplace upgrade oira`.

### Kiro

Kiro (CLI or IDE) installs Oira by hand: one skill folder and one MCP entry.
Follow [kiro/oira/README.md](kiro/oira/README.md): copy
`kiro/oira/skills/oira-work-reporting` into `~/.kiro/skills/` (or import that
folder's GitHub URL from the Kiro IDE), merge `kiro/oira/mcp.json` into
`~/.kiro/settings/mcp.json` (the OAuth scopes in it are required), give a
custom agent `@oira` and the skill resource if you use one, then sign in with
`/mcp auth oira`. The import of recent work is not available for Kiro yet.

### GitHub Copilot

In the Copilot CLI or any terminal:

    copilot plugin marketplace add oira-ai/plugins
    copilot plugin install oira@oira

VS Code discovers the plugin installed by the CLI. JetBrains IDEs and
Visual Studio 2026 18.5+ install the skill folder and one MCP entry by hand;
[copilot/oira/README.md](copilot/oira/README.md) has every route. Sign in
with `/mcp auth oira` (CLI) or the server's Authenticate action (IDE); your
GitHub login is not an Oira sign-in. The import of recent work is not
available for Copilot yet.

### Cursor

Copy `cursor/oira` into `~/.cursor/plugins/local/oira` and reload Cursor, or
install the skill folder and one `mcp.json` entry by hand for the CLI and
for Cursor inside JetBrains; [cursor/oira/README.md](cursor/oira/README.md)
has the steps. Sign in from Cursor Settings → MCP or with
`agent mcp login oira`. The import of recent work is not available for
Cursor yet.

## Set up with one prompt

Start a new chat in your project folder and send:

> Set up Oira for this project.

Your coding agent asks you to sign in to Oira once. In the browser, choose the
projects this app may update and, if you want, turn on the import of your
recent work. The agent then checks the connection and the local preflight,
tells you what Oira will receive, and runs the import if you turned it on.

Then ask it to "Keep Oira updated on this task", "Share a progress update with
Oira" or "Prepare and share a handoff with Oira". You can also ask to enable automatic reporting for this repository in local
Codex or Claude sessions on macOS/Linux. The plugin saves a personal repository
binding and uses bundled lifecycle hooks to remind the agent to report new
work facts at milestones and before finishing. Codex requires native hook
review (`/hooks`); start a new chat after a plugin update. Hooks never send
their input or read transcripts, and a reminder without new facts sends nothing.
The final check permits one continuation, then lets the coding session finish.
Other apps retain reporting through the skill and personal instructions.

When work tracking is disabled in Oira, received updates stay parked until it
is enabled. Disabling processing does not disable capture. A connection marked
active alone does not prove delivery; check the latest receipt.

Earlier versions of this plugin could forward your prompts and replies through
project hooks and send past conversations. Oira no longer accepts either. If
your project still has old Oira hooks, ask your agent to remove them; it
removes only the Oira entries after you agree.

## What Oira receives

Oira receives only work updates you authorize, including decisions, progress,
blockers and deferred work. If you turn on the history import, your coding
agent reads your recent sessions in that project on your computer and sends
the same kind of updates about them. Setup can also send a non-work connection check containing only its random check reference and the approved project target. It does not collect your session
transcripts, tool output or source files. Native OAuth needs no API key; a
dedicated CLI installation or the optional local key MCP adapter may use an Oira key, never a third-party
model key. The reporting workflow excludes credentials and filters recognized
secret patterns before sending an update.

Each update states facts about your work in an approved project: what you
decided, built, checked, are blocked on or put off for later, with the
repository, branch, commits and pull requests it involves. Updates from an
import are dated, and only work inside the period you chose is accepted. Oira checks
updates again before storing them. Pattern checks cannot prove that free text
never contains a secret, so keep secrets out of what you ask your agent to
report. Disconnect in Oira at any time to stop future updates.

Read the [privacy policy](https://oira-oira.com/privacy), the
[terms](https://oira-oira.com/terms) and the
[setup and troubleshooting guide](https://oira-oira.com/coding-agent-help).

## Support

Email nikita@oira-oira.com.

## License

[MIT](LICENSE)

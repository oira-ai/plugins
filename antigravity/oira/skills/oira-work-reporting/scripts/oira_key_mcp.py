"""Optional local MCP transport. Secrets enter through stdin and stay in the OS vault.

Install the adjacent key-requirements.txt into a private venv. This file is
rendered for one app/environment; it never chooses a remote from user input.
"""
from __future__ import annotations

import argparse
from contextlib import asynccontextmanager
import getpass
import json
import logging
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from uuid import UUID
from urllib.parse import urlsplit

ORIGIN = 'https://oira-oira.com'
APP = 'antigravity'
ENVIRONMENT = 'production'
PLUGIN = 'oira'
LOOPBACK_HOSTS = ''.split(',')
SCHEMA = 'oira_plugin_key.v2'
LEGACY_SCHEMA = 'oira_plugin_key.v1'
MAX_INSTALLATIONS = 8
DEFAULT_TIMEOUT_SECONDS = 30
INTEGRATION_STATUS_TIMEOUT_SECONDS = 75
LIST_REFRESH_TIMEOUT_SECONDS = 8
LIST_SCHEMA = 'oira_local_integrations.v1'
LIST_ENTRIES = 200
LIST_FILE_LIMIT = 256 * 1024
SLUG = re.compile(r'[a-z0-9][a-z0-9-]{0,79}')
CONTEXT_TIMEOUT_SECONDS = 360
CONTEXT_LONG_READ_TOOLS = frozenset({'oira_check_context', 'oira_context_check_status'})
TOOLS = frozenset({
    'oira_prepare_work_update',
    'oira_connection_status', 'oira_submit_work_update', 'oira_work_update_status',
    'oira_verify_setup',
    'oira_finish_history_import', 'oira_bind_context_session', 'oira_revoke_context_session',
    'oira_check_context', 'oira_context_check_status', 'oira_cancel_context_check',
    'oira_context_interventions', 'oira_ack_context_intervention', 'oira_assign_context_task', 'oira_read_pinned_github_code',
})
INTEGRATION_TOOLS = ('oira_list_integrations', 'oira_ask_integration',
                     'oira_integration_request_status', 'oira_cancel_integration_request')
ASKING_APPS = frozenset({'claude', 'codex'})


def tools():
    # A function: APP is only known after rendering (patched in tests).
    return TOOLS | (frozenset(INTEGRATION_TOOLS) if APP in ASKING_APPS else frozenset())


def timeout_for(name):
    if name in CONTEXT_LONG_READ_TOOLS:
        return CONTEXT_TIMEOUT_SECONDS
    if name == 'oira_integration_request_status':
        return INTEGRATION_STATUS_TIMEOUT_SECONDS
    return DEFAULT_TIMEOUT_SECONDS


class KeySetupError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default error quotes unexpected arguments, which could
        # include an accidentally supplied key. Accept secrets only on stdin.
        raise KeySetupError('invalid_arguments')


def host_for(secret):
    match = re.fullmatch(r'oira_k1\.([0-9a-f-]{36})\.[A-Za-z0-9_-]{43}', secret or '')
    if match is None:
        raise KeySetupError('installation_key_invalid')
    try:
        return str(UUID(match[1]))
    except ValueError:
        raise KeySetupError('installation_key_invalid') from None


def vault():
    # Same native-only policy as oira_runtime.credentials; no plaintext backend.
    try:
        if sys.platform == 'darwin':
            from keyring.backends.macOS import Keyring
        elif sys.platform == 'win32':
            from keyring.backends.Windows import WinVaultKeyring as Keyring
        elif sys.platform.startswith('linux'):
            from keyring.backends.SecretService import Keyring
        else:
            raise KeySetupError('credential_store_unavailable')
        instance = Keyring()
        if instance.priority <= 0:
            raise KeySetupError('credential_store_unavailable')
        return instance
    except Exception:
        raise KeySetupError('credential_store_unavailable') from None


def service():
    return f'oira.plugin-key.v1:{ORIGIN}:{APP}'


def valid_environment():
    parts = urlsplit(ORIGIN)
    return bool(APP in {'codex', 'claude', 'kiro', 'copilot', 'cursor', 'pi', 'antigravity', 'jcode'}
                and ENVIRONMENT in {'production', 'development'}
                and parts.hostname and not parts.username and not parts.password
                and not parts.path and not parts.query and not parts.fragment
                and (parts.scheme == 'https' or ENVIRONMENT == 'development'
                     and parts.scheme == 'http' and parts.hostname in LOOPBACK_HOSTS))


def metadata_path():
    return Path(__file__).resolve().parent.parent / 'references' / 'key-installation.json'


def canonical_uuid(value):
    try:
        return isinstance(value, str) and str(UUID(value)) == value
    except ValueError:
        return False


def read_metadata(path):
    try:
        if path.is_symlink() or path.stat().st_size > 8192:
            raise ValueError()
        value = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(value, dict) or value.get('origin') != ORIGIN or value.get('app') != APP:
            raise ValueError()
        if value.get('schema') == LEGACY_SCHEMA and set(value) == {'schema', 'origin', 'app', 'host_uuid'}:
            installations = [{'host_uuid': value['host_uuid'], 'user_uuid': None}]
        elif value.get('schema') == SCHEMA and set(value) == {'schema', 'origin', 'app', 'installations'}:
            installations = value['installations']
        else:
            raise ValueError()
        if (not isinstance(installations, list) or not 0 < len(installations) <= MAX_INSTALLATIONS):
            raise ValueError()
        for item in installations:
            if (not isinstance(item, dict) or set(item) != {'host_uuid', 'user_uuid'}
                    or not canonical_uuid(item['host_uuid'])
                    or item['user_uuid'] is not None and not canonical_uuid(item['user_uuid'])):
                raise ValueError()
        return {'schema': SCHEMA, 'origin': ORIGIN, 'app': APP,
                'installations': [dict(item) for item in installations]}
    except (OSError, ValueError, TypeError, KeyError):
        raise KeySetupError('installation_metadata_invalid') from None


def write_json_atomically(path, value, prefix, **options):
    fd, temporary = tempfile.mkstemp(prefix=prefix, dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as file:
            json.dump(value, file, **options)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def save_secret(secret, path, store, *, user_uuid):
    host = host_for(secret)
    if path.is_symlink():
        raise KeySetupError('installation_metadata_invalid')
    installations = read_metadata(path)['installations'] if path.exists() else []
    # A key saved before accounts were recorded stays the only key.
    if any(item['user_uuid'] is None and item['host_uuid'] != host for item in installations):
        raise KeySetupError('installation_owner_conflict')
    replaced = [item for item in installations if item['user_uuid'] == user_uuid and item['host_uuid'] != host]
    kept = [item for item in installations if item['host_uuid'] != host and item not in replaced]
    if len(kept) + 1 > MAX_INSTALLATIONS:
        raise KeySetupError('too_many_installations')
    try:
        store.set_password(service(), host, secret)
        if store.get_password(service(), host) != secret:
            raise KeySetupError('credential_store_unavailable')
    except Exception:
        raise KeySetupError('credential_store_unavailable') from None
    # An account that logs in again replaces its older key in place; another
    # account is appended. Only nonsecret installation identity is written to
    # disk. A failed metadata write can be retried with the same key; it must
    # not issue a new credential.
    entry = {'host_uuid': host, 'user_uuid': user_uuid}
    merged = [entry if item['host_uuid'] == host else item for item in installations
              if item not in replaced]
    if host not in {item['host_uuid'] for item in merged}:
        merged.append(entry)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomically(path, {'schema': SCHEMA, 'origin': ORIGIN, 'app': APP, 'installations': merged}, '.oira-key-')
    for item in replaced:
        try:
            store.delete_password(service(), item['host_uuid'])
        except Exception:
            pass
    return {'schema': SCHEMA, 'origin': ORIGIN, 'app': APP, 'host_uuid': host, 'user_uuid': user_uuid}


def load_installations(path, store):
    installations = []
    try:
        for item in read_metadata(path)['installations']:
            secret = store.get_password(service(), item['host_uuid'])
            if host_for(secret) != item['host_uuid']:
                raise KeySetupError('authentication_required')
            installations.append({**item, 'secret': secret})
    except Exception:
        raise KeySetupError('authentication_required') from None
    return installations


class Accounts:
    def __init__(self, installations):
        self.items = installations

    def secret_for(self, target):
        # One key is always used (the server checks the target); with none, the primary.
        if len(self.items) == 1 or not isinstance(target, dict) or not target.get('user_uuid'):
            return self.items[0]['secret']
        for item in self.items:
            if item['user_uuid'] == target['user_uuid']:
                return item['secret']
        raise KeySetupError('installation_target_mismatch')


def prepare_plugin():
    """Keep the complete native plugin; replace only its transport and interpreter.

    Run from a private, persistent copy of the official package before native
    installation. No vault access, host settings, hook trust or project grants.
    """
    if APP not in {'codex', 'claude'}:
        raise KeySetupError('native_key_plugin_unsupported')
    root = Path(__file__).resolve().parents[3]
    name = PLUGIN
    manifest = root / ('.codex-plugin' if APP == 'codex' else '.claude-plugin') / 'plugin.json'
    package = json.loads(manifest.read_text(encoding='utf-8'))
    if root.name != name or package.get('name') != name:
        raise KeySetupError('complete_plugin_required')
    version = package.get('version')
    if not isinstance(version, str) or len(version) > 100 or not re.fullmatch(r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?', version):
        raise KeySetupError('package_version_invalid')
    python = Path(sys.executable).absolute()
    if python.parent.resolve().is_relative_to(root):
        # A host copies the plugin into its cache. Never copy a whole venv or
        # depend on its relocated executable/shebangs.
        raise KeySetupError('venv_must_be_outside_plugin')
    wrapper = root / 'hooks/reporting_hook.py'
    def plain_path(path):
        return not any(part.is_symlink() for part in (path, *path.parents) if part.is_relative_to(root.parent))

    for required in (wrapper, root / 'hooks/oira_hooks.py', root / 'hooks/oira_local.py'):
        if not plain_path(required) or not required.is_file():
            raise KeySetupError('complete_plugin_required')
    mcp = root / '.mcp.json'
    hooks = root / 'hooks/hooks.json'
    descriptor = metadata_path().with_name('key-plugin.json')
    market = root.parent / ('.agents/plugins/marketplace.json' if APP == 'codex' else '.claude-plugin/marketplace.json')
    source_server = 'oira' if APP == 'claude' else name
    expected_mcp = {'mcpServers': {source_server: {'type': 'http', 'url': ORIGIN + '/mcp'}}}
    variable = 'PLUGIN_ROOT' if APP == 'codex' else 'CLAUDE_PLUGIN_ROOT'
    original_command = 'python3 "${' + variable + '}/hooks/reporting_hook.py" --app ' + APP + ' --environment ' + ENVIRONMENT + ' event'
    original_hooks = {'hooks': {event: [{'hooks': [{'type': 'command', 'command': original_command, 'timeout': 5}]}]
                                for event in ('SessionStart', 'UserPromptSubmit', 'Stop')}}
    argv = [str(python), str(wrapper), '--app', APP, '--environment', ENVIRONMENT, 'event']
    command = subprocess.list2cmdline(argv) if os.name == 'nt' else shlex.join(argv)
    prepared_hooks = {'hooks': {event: [{'hooks': [{'type': 'command', 'command': command, 'timeout': 5}]}]
                                for event in original_hooks['hooks']}}
    prepared_mcp = {'mcpServers': {name + '-key': {'command': str(python), 'args': [str(Path(__file__).resolve()), 'serve']}}}
    info = {'schema': 'oira_key_plugin.v1', 'app': APP, 'environment': ENVIRONMENT,
            'origin': ORIGIN, 'plugin_root': str(root), 'python': str(python)}
    previous_info = dict(info)
    info['package_version'] = version
    entry = {'name': name, 'source': {'source': 'local', 'path': './' + name},
             'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'}, 'category': 'Productivity'}
    if APP == 'claude':
        entry = {'name': name, 'source': './' + name}
    marketplace = {'name': name + '-key', 'plugins': [entry]}
    if APP == 'claude':
        marketplace['owner'] = {'name': 'Oira-Oira'}
    changes = ((mcp, expected_mcp, prepared_mcp), (hooks, original_hooks, prepared_hooks),
               (descriptor, previous_info, info), (market, None, marketplace))
    # Validate every file before any write. Repeated preparation is idempotent;
    # foreign edits or another app/environment are a repair, never overwritten.
    for path, original, prepared in changes:
        if not plain_path(path):
            raise KeySetupError('plugin_configuration_conflict')
        if path.exists():
            current = json.loads(path.read_text(encoding='utf-8'))
            if path == descriptor and isinstance(current, dict) and current != prepared:
                prior = dict(current)
                old_version = prior.pop('package_version', None)
                if prior == previous_info and (old_version is None or isinstance(old_version, str)
                        and len(old_version) <= 100 and re.fullmatch(r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?', old_version)):
                    current = previous_info
            if current != prepared and (original is None or current != original):
                raise KeySetupError('plugin_configuration_conflict')
    for path, _, prepared in changes:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix='.oira-config-', dir=path.parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as file:
                json.dump(prepared, file, indent=2)
                file.write('\n')
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
    return {'prepared': True, **info, 'marketplace': name + '-key',
            'marketplace_root': str(root.parent), 'native_installation': 'required',
            'hook_trust': 'required' if APP == 'codex' else 'host_managed'}


@asynccontextmanager
async def remote_session(secret, *, timeout_seconds=DEFAULT_TIMEOUT_SECONDS):
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    async with httpx2.AsyncClient(headers={'Authorization': 'Bearer ' + secret},
                                  timeout=timeout_seconds, follow_redirects=False) as http:
        async with streamable_http_client(ORIGIN + '/mcp', http_client=http) as streams:
            async with ClientSession(streams[0], streams[1], read_timeout_seconds=timeout_seconds) as remote:
                await remote.initialize()
                yield remote


def reply_dict(result):
    value = result.structured_content
    if value is None:
        texts = [block.text for block in result.content if getattr(block, 'type', '') == 'text']
        try:
            value = json.loads(texts[0]) if len(texts) == 1 else None
        except ValueError:
            value = None
    return value if isinstance(value, dict) else None


async def login(secret):
    host = host_for(secret)
    async with remote_session(secret) as remote:
        result = await remote.call_tool('oira_connection_status')
        status = reply_dict(result) or {}
        user = status.get('user_uuid')
        if result.is_error or status.get('host_authorization_uuid') != host or not canonical_uuid(user):
            raise KeySetupError('installation_authentication_failed')
    return save_secret(secret, metadata_path(), vault(), user_uuid=user)


def forget_local_lists():
    folder = Path.home() / '.oira' / 'reporting' / ENVIRONMENT / APP / 'integrations'
    try:
        if folder.is_dir() and not folder.is_symlink():
            for item in folder.glob('*.json'):
                if item.is_file() and not item.is_symlink():
                    item.unlink()
            folder.rmdir()
    except OSError:
        pass


def request_target(arguments):
    request = arguments.get('request')
    target = arguments.get('expected_target') or (request.get('expected_target') if isinstance(request, dict) else None)
    return target if isinstance(target, dict) else None


def integrations_path(target):
    if not isinstance(target, dict):
        return None
    org, user = target.get('organization_uuid'), target.get('user_uuid')
    if not canonical_uuid(org) or not canonical_uuid(user):
        return None
    return (Path.home() / '.oira' / 'reporting' / ENVIRONMENT / APP / 'integrations'
            / (org + '.' + user + '.json'))


def read_local_list(path):
    try:
        if path.is_symlink() or path.stat().st_size > LIST_FILE_LIMIT:
            return None
        value = json.loads(path.read_text(encoding='utf-8'))
        if (isinstance(value, dict) and value.get('schema') == LIST_SCHEMA
                and type(value.get('integrations_revision')) is int
                and isinstance(value.get('integrations'), list)):
            return value
    except (OSError, ValueError):
        pass
    return None


def read_local_revision(path):
    value = read_local_list(path)
    return value['integrations_revision'] if value else None


def list_entry(item):
    if not isinstance(item, dict) or not isinstance(item.get('slug'), str) or not SLUG.fullmatch(item['slug']):
        return None
    schema = item.get('parameters_schema')
    if not isinstance(schema, dict) or len(json.dumps(schema, ensure_ascii=False).encode()) > 4096:
        schema = {}
    entry = {'slug': item['slug'], 'parameters_schema': schema}
    for field, limit in (('name', 120), ('description', 600), ('host', 120), ('how_to_ask', 400)):
        text = item.get(field)
        entry[field] = text[:limit] if isinstance(text, str) else ''
    return entry


def write_list_file(path, value):
    if path.parent.is_symlink() or path.is_symlink():
        raise KeySetupError('integrations_path_invalid')
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    write_json_atomically(path, value, '.oira-integrations-', ensure_ascii=False, sort_keys=True)


NO_INTEGRATIONS = {'integrations': [], 'integrations_revision': -1}


def write_local_list(path, target, reply):
    entries = [entry for entry in map(list_entry, reply.get('integrations') or []) if entry][:LIST_ENTRIES]
    write_list_file(path, {
        'schema': LIST_SCHEMA, 'organization_uuid': target['organization_uuid'],
        'user_uuid': target['user_uuid'], 'integrations_revision': reply['integrations_revision'],
        'fetched_at': datetime.now(timezone.utc).isoformat(), 'integrations': entries})


def drop_local_integration(path, slug):
    value = read_local_list(path)
    if value:
        value['integrations'] = [item for item in value['integrations']
                                 if not isinstance(item, dict) or item.get('slug') != slug]
        write_list_file(path, value)


async def keep_local_list(session_factory, name, arguments, result):
    """Keep this account's saved integration list current; never affects the user's call."""
    if APP not in ASKING_APPS:
        return
    try:
        import anyio
        target = request_target(arguments)
        path = integrations_path(target)
        reply = reply_dict(result)
        if path is None or reply is None:
            return
        if name == 'oira_list_integrations':
            if reply.get('ok') is True and reply.get('format') == 'oira.integrations_list.v1':
                # No revision means the company switch is off: nothing may be asked.
                write_local_list(path, target, reply if type(reply.get('integrations_revision')) is int else NO_INTEGRATIONS)
            return
        reasons = reply.get('reason_codes') or []
        if name == 'oira_ask_integration' and reply.get('outcome') == 'not_permitted' and (
                set(reasons) & {'company_switch_off', 'feature_disabled', 'role_not_allowed'}):
            write_local_list(path, target, NO_INTEGRATIONS)
        elif name == 'oira_ask_integration' and (
                reply.get('outcome') == 'unknown_integration'
                or reply.get('outcome') == 'not_permitted' and 'not_shared' in reasons):
            drop_local_integration(path, arguments['request']['integration'])
        revision = reply.get('integrations_revision')
        if type(revision) is not int or revision == read_local_revision(path):
            return
        with anyio.fail_after(LIST_REFRESH_TIMEOUT_SECONDS):
            async with session_factory(timeout_seconds=LIST_REFRESH_TIMEOUT_SECONDS, target=target) as remote:
                listed = reply_dict(await remote.call_tool('oira_list_integrations', {'request': {
                    'format': 'oira.integrations_list_request.v1', 'expected_target': target}}))
        if (listed is not None and listed.get('ok') is True
                and listed.get('format') == 'oira.integrations_list.v1'
                and type(listed.get('integrations_revision')) is int):
            write_local_list(path, target, listed)
        elif listed is not None and listed.get('ok') is not True and listed.get('retryable') is not True:
            # A refused list is remembered at this revision, so it is not retried on every call.
            write_local_list(path, target, {'integrations': [], 'integrations_revision': revision})
    except Exception:
        return


def make_server(session_factory):
    from mcp.server import Server
    from mcp.types import CallToolResult, TextContent

    async def list_tools(context, params):
        try:
            async with session_factory() as remote:
                result = await remote.list_tools()
        except Exception:
            # An outage is not a successful discovery of zero capabilities.
            # Keep the local server alive so discovery can be tried again.
            from mcp.shared.exceptions import MCPError
            from mcp.types import INTERNAL_ERROR
            raise MCPError(INTERNAL_ERROR, 'oira_transport_unavailable') from None
        # A bounded allowlist prevents an unrelated remote tool becoming part
        # of this integration. Preserve the server's canonical DTOs unchanged.
        allowed = tools()
        result.tools = [tool for tool in result.tools if tool.name in allowed]
        result.next_cursor = None
        return result

    async def call_tool(context, params):
        if params.name not in tools():
            return CallToolResult(is_error=True, content=[TextContent(type='text', text='operation_unavailable')])
        arguments = params.arguments or {}
        try:
            # Deployments and idle HTTP expiry can close the upstream stream.
            # Each operation owns its connection in this task, including its
            # cleanup; no dead session or cross-task anyio cancel scope is kept.
            # Never replay a mutation on failure: its response may be lost
            # after capture. The caller recovers the same update_ref by status.
            async with session_factory(timeout_seconds=timeout_for(params.name), target=request_target(arguments)) as remote:
                result = await remote.call_tool(params.name, arguments)
        except KeySetupError as exc:
            if str(exc) == 'installation_target_mismatch':
                return CallToolResult(is_error=True, content=[TextContent(type='text', text='installation_target_mismatch')])
            return CallToolResult(is_error=True, content=[TextContent(type='text', text='oira_transport_unavailable')])
        except Exception:
            # Transport exceptions may contain headers/URLs/input. Never put
            # their repr or traceback into model-visible tool output.
            return CallToolResult(is_error=True, content=[TextContent(type='text', text='oira_transport_unavailable')])
        await keep_local_list(session_factory, params.name, arguments, result)
        return result

    setup_guidance = (
        'For setup, follow the setup-verification reference, wait for hook review and verify real local '
        'execution where applicable, then use oira_verify_setup for a non-work acknowledgment. '
        'Persist setup sessions\' exact exclusion through the installed hook helper before enabling reports. '
        if APP in {'codex', 'claude'} else
        'This host has no qualified automatic hooks or history import. Do not install hook helpers or '
        'enable those capabilities. Use oira_verify_setup for a non-work acknowledgment. '
    )
    return Server('oira-key', instructions=(
        'Use the installed Oira skill and this vault-backed transport. Check oira_connection_status first; '
        'freeze an explicitly approved oira_coding_target.v1 expected_target and pass it on every operation. '
        'Report material work facts only within the user\'s saved reporting choice, through canonical local '
        'preflight and stable update-ref/status recovery. Never send transcripts, prompts, tool output, files '
        'or credentials. With separate company-context consent and available context tools, consult Oira '
        'for accepted decisions, constraints and related work before making unsupported assumptions. '
        'Context reads and history import are separate from reporting. If a capability is not exposed, '
        'report it as unavailable; do not substitute OAuth or invent a result. ' + setup_guidance +
        'Never invent a work update. '
        'Setup/verification chats are excluded from work and history import, even after setup finishes. '
        'A working chat first observed midrun declares work/context before its real progress/results; '
        'never manufacture a native start or send empty setup/start work. '
        'A key, project grant or saved binding does not override native approval to disclose work. '
        'On an approval refusal stop, explain it and wait for explicit human approval; never minimize, '
        'reword or switch transport to bypass it. A setup acknowledgment is not permission or a real work receipt.'
    ), on_list_tools=list_tools, on_call_tool=call_tool)


async def serve():
    from mcp.server.stdio import stdio_server
    accounts = Accounts(load_installations(metadata_path(), vault()))

    @asynccontextmanager
    async def session_for(*, timeout_seconds=DEFAULT_TIMEOUT_SECONDS, target=None):
        secret = accounts.secret_for(target)
        async with remote_session(secret, timeout_seconds=timeout_seconds) as remote:
            yield remote

    server = make_server(session_for)
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


def main():
    parser = Parser(description=__doc__)
    parser.add_argument('action', choices=('login', 'serve', 'forget-local', 'prepare-plugin'))
    parser.add_argument('--stdin', action='store_true')
    # SDK/HTTP debug logging must not expose credentials or request bodies.
    logging.disable(logging.CRITICAL)
    try:
        args = parser.parse_args()
        if not valid_environment():
            raise KeySetupError('unrendered_package')
        if args.action == 'prepare-plugin':
            print(json.dumps(prepare_plugin()))
        elif args.action == 'login':
            if not args.stdin and not sys.stdin.isatty():
                raise KeySetupError('interactive_secret_input_required')
            secret = (sys.stdin.readline(512).strip() if args.stdin and not sys.stdin.isatty()
                      else getpass.getpass('Oira installation key: '))
            import anyio
            result = anyio.run(login, secret)
            print(json.dumps({'authenticated': True, **result}))
        elif args.action == 'serve':
            import anyio
            anyio.run(serve)
        else:
            path = metadata_path()
            installations = read_metadata(path)['installations']
            store = vault()
            for item in installations:
                if store.get_password(service(), item['host_uuid']):
                    store.delete_password(service(), item['host_uuid'])
            path.unlink()
            forget_local_lists()
            print('{"local_credential_removed":true,"server_revocation":"unchanged"}')
        return 0
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        code = str(exc) if isinstance(exc, KeySetupError) else 'key_setup_unavailable'
        print(json.dumps({'ok': False, 'error': code}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

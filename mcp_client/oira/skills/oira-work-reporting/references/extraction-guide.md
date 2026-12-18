# Writing an Oira work update

An update states facts about the user's authorized work: current work, or
the work of a past session during an approved history import. Oira
matches them to shared Work Items, tracks their state and dependencies, keeps
deferred work as upcoming work, and compares what was expected with what was
built. It keeps every fact as your report: nothing you send grants access,
ownership, formal plan acceptance or verified delivery.

The closed contract is `oira_work_update.v2`
(`references/oira_work_update.v2.schema.json`). The preflight script checks
every rule below that a machine can check; send only its accepted output.

## Checklist for every send

Go through each line. Either a fact covers it, or there is no known relevant
fact and it stays absent. Never add an empty or invented fact to fill a line,
and never claim the list of work is complete.

- [ ] Intended outcome and boundaries (scope, non-goals) of each work, as
      stated or changed.
- [ ] Decisions adopted, and decisions reversed (with a `supersedes` revision
      of the earlier fact).
- [ ] Alternatives considered and not adopted.
- [ ] Changes attempted, and changes implemented, at their actual stage.
- [ ] Checks run: what was checked, the actual result, and the revision or
      environment it applies to.
- [ ] Blockers and open questions.
- [ ] Next steps, as proposed or as expressly agreed.
- [ ] Work explicitly put off: each its own declared work.
- [ ] Limitations and unknowns that matter (for example: deployment unknown).
- [ ] Technical facts other work depends on (see lenses below).
- [ ] Code coordinates: remote, branch, commits created, pull requests.

## Human direction during permitted import and live work

Read the original human instruction together with the question it answers.
Split independently changeable clauses. Keep the reason, condition, scope,
exception, responsible speaker and stated end with each. A request to verify
something is a commitment. Report a verification only when it occurred.
Distinguish a lasting practice from a task-only stop or a single approval.
A correction replaces only what it addresses. Preserve other obligations.
Apply local task changes immediately, even when reporting is disabled.

Use only supported facts and revision references. Mark a human paraphrase
as such, distinguish an inference and a relayed report, and identify repeats
of an earlier observation when possible. A copied instruction or the agent's
own suggestion adds no independent support. Never elevate a private preference,
a quoted message or an inferred owner to a company decision. Exclude setup
sessions and unrelated personal details. Send no raw prompts or transcripts.

### Reporting a reusable direction

When the connected tool accepts `practice` and the user authorized that
specific report, attach it to a new accepted `decision` whose basis is
`user_statement_paraphrase`. Use the existing local choice `key` and
`value` when known, the exact approved `binding_ref` and the smallest
supported `scope`. For `task`, also include the exact current `operation_ref`.
Use `personal` or `project` only for explicit standing direction. Keep
conditions and exceptions in the statement. Include explicit effective
dates when known. A report preserves attribution and cannot certify a
human approval or widen the audience.

Use `action` of `assert` for the first observation. For `correct` and
`withdraw`, include the returned `root_fact_handle` and the last accepted
`predecessor_fact_handle`. Never manufacture these references. If the
binding, permission, scope or lineage is missing, keep the direct instruction
local and report only ordinary permitted facts. Preserve repeats as repeats
without a second practice vote.

### Personal defaults from approved history

Import a safe standing development preference only from the importing user's
original dated prompt, or their dated personal rule already captured with its
author and project in eligible history. Use the original author's timestamp
inside the approved window. Exclude setup chats, injected rules, quoted or
forwarded instructions, shared project or company rules, agent inferences and
unrelated personal details. Leave task-only restrictions, authorization,
permission changes and commitments out of this path.

Use the marked fact below only when the active history workflow supports it.
Attach it to a genuine work entry in the same eligible session. That work needs
its own reportable facts and structure. Keep the rule text only in this marked
fact, out of titles, outcomes, ordinary facts, details and summaries. Leave the
fact out of Work relations and local supporting references. A rule alone never
creates a Work item. Use an existing choice key and value when you know them.
Keep any qualification in the single paraphrased statement of up to 500
characters. Omit binding, operation, message, practice dates, conditions and
lineage fields.

```json
{
  "fact_ref": "checkout-testing-default",
  "kind": "decision",
  "status": "accepted",
  "statement": "For checkout changes in this project, run the checkout tests before finishing.",
  "basis": "user_statement_paraphrase",
  "confidence": "0.95",
  "occurred_at": "2026-10-02T09:40:00Z",
  "practice": {
    "key": "checkout-tests",
    "value": "run",
    "scope": "personal",
    "action": "assert",
    "local_history_default": true
  }
}
```

Oira can apply the imported default immediately for that account and project.
Current task directions and applicable managed rules take precedence. The
owner can confirm or dismiss it in Oira. Preserve its attributed origin and
keep it out of team guidance, decisions and approval claims.

## Facts

Write for a teammate deciding what to do next. Prefer one short, complete
sentence per fact: **specific action + consequence**, or **decision + reason**.
Aim for about 120–200 characters when sufficient; keep a needed condition or
limitation rather than cutting it to fit. Send only new material facts, usually
3–6 at a substantial milestone, not one fact per file/tool and not a long essay.
Missing information stays absent. The existing typed facts and implementation
details are the work brief; no transcript or extra conversation-summary field
is needed.

| Weak | Useful |
| --- | --- |
| Optimized permissions. | Batch delivery lookups per projection to remove repeated SQL while retaining a fresh permission check. |
| Decided on retries. | Retry reads on a fresh connection; check status before resending a write because its first response may be lost. |
| Tests passed. | Fourteen PostgreSQL freshness tests passed on the candidate revision, including revocation from another connection. |
| Deployment done. | Release abc123 reached all app services; public health checks passed. |
| Will finish later. | Next: compare warm projection timings before requesting release approval. |

A decision records the choice, reason and affected scope; use a `decision`
implementation detail for an additional consequence or assumption, citing its
`supporting_fact_refs`. A verification states the check, actual result and
environment/revision when known; use `version_refs` for exact coordinates.
Unknown deployment, unresolved alternatives and inferred explanations stay
explicit. “Accepted” means reported as adopted, not independently proved true.
Report the final shipped result or remaining condition after an earlier test
milestone. Do not substitute worktree setup, local checkpoints or Oira transport
diagnostics for the user's work. Delivery diagnostics belong in local receipt
state and a short user-facing status line.

| kind | allowed status | meaning |
| --- | --- | --- |
| `decision` | proposed, accepted | A choice about the work. `accepted` only when the user or the work actually settled it. |
| `alternative` | proposed, unresolved | An option considered and not adopted. Never promoted to accepted. |
| `attempted_change` | attempted | Tried; not known to be in place. |
| `implemented_change` | accepted, tested, committed, merged, released | In place, at the most specific stage supported. `accepted` means reported implemented, nothing more. |
| `commitment` | proposed, accepted | Work someone will do. The first fact of a declaration. |
| `assignment` | proposed, accepted | Who will do it, as said. A name is not an account or permission. |
| `explicit_deferral` | deferred | The user put this outcome off. |
| `verification` | tested, unresolved, unknown | A check and its result: `tested` passed, `unresolved` failed or inconclusive, `unknown` result not known. |
| `blocker` | unresolved | Something that prevents the work from proceeding. |
| `question` | unresolved | Information the work needs. |
| `next_step` | proposed, accepted | The next action; `accepted` only when expressly agreed. |
| `limitation` | unknown | What is not known or not covered. Never progress. |

- `basis`: `agent_report` for what you did or observed, `user_statement_paraphrase`
  for what the user said (never a quotation), `agent_inference` for your own
  conclusion, `relayed_report` for what another agent's handoff or report
  says and you did not observe yourself. An inference never claims tested,
  committed, merged or released.
- `repeats`: the returned fact handle of an earlier fact this one restates
  (a commitment declared again in a new stream, a result already reported).
  A repeated or relayed fact is never independent support; a fact you
  observed again yourself is a new `agent_report`, without `repeats`.
- `confidence` is your own estimate, a decimal string such as `"0.8"`.
- `occurred_at` only when you know when it happened; leave it out otherwise.
  In a history import every fact has it: the time of the turn it comes from.
- `uncertainty` says what is not known about that fact.
- Stages are distinct facts. A pull request is not a test; merged is not
  deployed; a review of one revision does not verify the next. Report the
  actual result of a check, never its log or output.

## Deferred work

- Before adding a deferred work, identify the human instruction that puts
  that outcome off or names it as later work. If you cannot identify one,
  keep the outstanding action under the current work. An agent saying
  "not run", "needs your OK", "waiting for permission" or "before deploy"
  does not supply that instruction. This rule also applies to a
  `relayed_report`: attributing a report does not make its proposed deferral
  valid.
- Only work the user actually put off, or named as later work, is a
  deferral. Unfinished work, a failing check or an optional idea is not: use
  a limitation, a question or a proposed next step.
- Each postponed outcome is its own `declare` with its own `work_ref`,
  `title` and `intended_outcome`, an `explicit_deferral` fact and a
  `deferral` object: `reason`, and only when stated `resume_condition`,
  `resume_after` (an RFC 3339 time), `origin_work_ref` for the work it was
  split from. No date means unscheduled; never invent a date, owner or
  estimate.
- The work it was split from keeps its own fact that this was split off
  (for example a `decision`), without treating the deferred part as done.
- Postponing the whole current task is an `update` of that same task with an
  `explicit_deferral` fact and a `deferral` object, never a second
  declaration.
- Send deferrals even when nothing was committed.

## Hard cases

- Conditional permission. "Open a PR and deploy it, as long as you work in
  a worktree" is one accepted `decision` stating the permission and its
  condition. It is not a restriction to committing, and deploying once the
  condition holds conflicts with nothing. "Merge it once CI is green" is an
  accepted `next_step` with its condition. Nothing is merged or deployed
  until it happened; a permission is never a stage.
- Past non-actions. "Nothing was pushed, deployed or installed" reports
  the stage reached. It is not a user prohibition on pushing, deploying or
  installing next. Record the missing stage as a limitation; record a
  restriction only when the human actually imposed it.
- Worktrees. Work done in a git worktree on `fix/retry` while the main
  checkout stays on `main` has `code.branch` `fix/retry`: the branch its
  commits are on, never the branch another checkout kept.
- Put off or unfinished. "Leave the 429 backoff for later" is its own
  deferred declaration. Tests still failing at the end are a `verification`
  with status `unresolved`; work you did not get to that the user never put
  off is a `limitation` or a proposed `next_step`, not a deferral.
  "The real-model tests need your permission to use the key" is a blocker
  or open question, never an explicit deferral: waiting for permission does
  not mean the user postponed the tests. Preserve the proposed next action.
- Attribution. A compact summary, system reminder, helper prompt or another
  agent's handoff is not a human instruction, even if the host displays it
  in a user-role message. Use `relayed_report` for work learned only from
  that material; never turn it into user approval or an accepted commitment.
  During history import, follow the host guide's exclusion of compact
  summaries and injected messages rather than importing their contents.
- Activity is exactly one of `planning`, `execution`, `validation` or `mixed`.
- Declarations. A `declare` needs `title`, `intended_outcome`, `activity` and
  a `commitment` (or, for postponed work, an `explicit_deferral`) fact. A
  work declared again in a new stream needs them again, with `continuity`
  naming its earlier handle and the commitment's `repeats`.

## Technical details

Add `details` only where the task supplied the fact, each citing the facts it
supports. Useful lenses: accepted decisions and non-goals; an interface and
its callers; data shapes and meanings (units, ranges, nullability, identity);
time, ordering, retries and partial failure; producer, transformation,
storage or API, and consumer paths; version and environment
(`version_refs` keep their kind); verification against an exact revision.
Routine work needs few or none. File and symbol names identify code; never
include file contents.

## Mentions, references and relations

- `mentions` name relevant people, functions, projects, repositories, files,
  symbols, tasks, discussions or artifacts by a short label. A person's name
  is not an account, owner or recipient.
- `references` point at a work of this stream (`work_ref`), a work handle
  Oira returned (`returned_handle`), or a task-related HTTPS link
  (`safe_url`, no credentials or tokens in it).
- `relation_hints` propose how this work relates to a reference
  (`depends_on`, `blocks`, `related`, `duplicate`...). Oira decides whether
  the relation holds.
- Preserve the reason as a short work fact, for example “The client parser
  depends on the API's UTC timestamp contract.” Cite that fact in the reference
  and hint. `depends_on` with `primary_to_target` means this work needs the
  target; `blocks` means this work prevents the target from proceeding. Do not
  send both as interchangeable labels. The complete `related-work.json` example
  shows an exact same-stream target; another chat requires an actual returned
  handle already known in the authorized task, never a guessed UUID or title.
- Shared code coordinates and recent work help Oira find candidates when no
  exact target is known. Leave the relation absent when the facts do not support
  it; a candidate match is not a dependency, identity or access grant.

## Continuity and corrections

- An `update` continues its own work. Use `continuity` only to say something
  more: returning to earlier work, reviewing or resuming completed work,
  correcting earlier work, or follow-up work, with the target's `work_ref`
  or returned handle. Matching titles, branches or files never make two
  works one.
- A correction names the exact earlier fact by its returned fact handle in
  `revisions` and states the new fact. Use `corrects` when the old fact was
  wrong, `supersedes` when it changed, `reaffirms` when it still holds.

## History import

An update about a past session has `origin: history_import` and its own
stream per session (see SKILL.md); the session's last update has
`session_complete: true`. Report the work as that session left it: a change
merged later is still `committed` if that session only committed it. Every
fact is dated inside the window Oira gave; Oira refuses the update otherwise
and names the facts. `references/examples/history-import.json` is a complete
example.

## Size

An update holds 1 to 8 works, at most 16 facts per work and at most 32 KB.
When it is too large, split it into updates with consecutive sequences of
the same stream: other works go in the next update, and a work with more
facts continues there as an `update` of the same `work_ref` with the
remaining facts. Never shorten or drop a fact to make it fit.

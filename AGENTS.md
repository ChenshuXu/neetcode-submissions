# NeetCode submissions

This repository contains synced submissions in `Data Structures & Algorithms/` and
local interview exercises in `custom_practice/`. It has no repository-wide build.

## LeetCode problems and notes

Newton's completed LeetCode problems and notes are in
[Notion](https://app.notion.com/p/6d07ce0d2a724cc0925de42d5df264cb?v=c1918e2d76134494b73fd3be7b916701&source=copy_link).

## Project memory

For important sessions, use
`/Users/Newton/Documents/Codex memory/projects/neetcode-submissions/MEMORY.md`.
Read only sections and linked notes relevant to the current task. Keep durable project
facts and tasks in that project directory; link to existing authoritative sources and
registers instead of duplicating them. Follow
`/Users/Newton/Documents/Codex memory/AGENTS.md` for memory write scope.

## Task scope

- Follow the requested mode: hints, explanation, review, or implementation. Hints and
  contract questions do not authorize revealing a full solution or editing an attempt.
- For requested edits, carry the change through relevant verification. Resolve routine
  implementation choices from local evidence; ask only when missing information changes
  the problem contract or authorized scope.
- Read the target exercise's docstring or existing README, candidate code, and relevant tests first. Follow
  imports and callers when changing shared behavior; load other exercises only as needed.
- Preserve the user's structure and unrelated edits. Keep intentional starter stubs unless
  asked to solve them. Do not rewrite synced submissions as incidental cleanup.

## Implementation and verification

- New custom practice uses one directly runnable Python file with the problem, explanation,
  implementation, and a few inline checks. Do not add separate READMEs, test files, runners,
  or frameworks. Existing multi-file exercises may retain their current workflow; see
  [practice workflow](custom_practice/README.md).
- Do not write conditional expressions (`a if cond else b`) in practice code, and never nest
  one inside a call, argument, return or comprehension. Write an `if`/`else` statement that
  assigns a named variable, then use that variable.
- Prefer the smallest readable change that satisfies the contract. Keep reported interview
  facts separate from local practice assumptions; do not alter expected values to hide a bug.
- For practice built from a prep document question, read its prep entry and every linked or
  archived source first, including uncounted site-authored question pages, before fixing the
  contract. Quote the original report for what is known, label reposts and site rewrites,
  and list each rule the sources leave open with the alternatives they suggest.
- Run the affected exercise's checks after code changes. For shared runner changes, check
  its callers and cover affected behavior, including failure reporting and input isolation.
  Expand verification only for a changed dependency, failure, or unresolved risk.
- For documentation-only changes, check paths, commands, and `git diff --check`.
  Intentional starters need not pass; report their status without filling them in.
- Summarize the change, checks and remaining limits concisely. A passing assisted solution
  does not establish timed, unaided interview readiness.

## Skills and context

- Reuse an available skill when its scope matches the request; read its relevant references
  on demand. Keep explicit user intent ahead of skill guidelines, subject to higher-priority
  instructions. If a skill blocks authorized work, identify the exact file and instruction.
- This file owns repository-specific guidance. Exercise docstrings or existing READMEs own problem contracts;
  the practice README owns the shared workflow. Link to these instead of copying rules
  into new skill or workflow files. Global memory guidance remains in the user's vault.

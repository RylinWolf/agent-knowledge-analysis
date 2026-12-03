# Knowledge Analysis

[简体中文](README.md) · [MIT](LICENSE)

An instruction-based Agent Skill that identifies learning opportunities in actual engineering artifacts and hands evidence to a persistent, dedicated analysis conversation. The user decides what to study next.

- Classify knowledge from L1 (tool usage) to L5 (cross-domain models).
- Automatically screen for useful L3–L5 candidates; include L1/L2 when explicitly requested.
- Preserve evidence, versions, uncertainty, and separate delivery from analysis status.
- Reuse an authorized analysis conversation or fall back to a private inbox.

The skill is primarily written in Chinese and follows another language when requested. It does not include a service, API integration, or cross-conversation transport.

## Install

The repository root is the skill folder. Keep `SKILL.md`, `references/`, and `agents/` together. For Codex local discovery, use `~/.agents/skills/` for user skills or `.agents/skills/` for project skills, as described in the [official documentation](https://learn.chatgpt.com/docs/build-skills).

From this repository on macOS/Linux:

```sh
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD" "$HOME/.agents/skills/knowledge-analysis"
```

Inspect an existing installation before replacing it. Alternatively, unpack the distribution archive and copy its `knowledge-analysis/` folder into the supported skill directory. Refresh or restart the client if needed.

## Use

Choose a private knowledge workspace outside this public repository. Open or create a persistent analysis conversation yourself and use the [setup prompt](references/setup.md). In a production conversation, request `$knowledge-analysis` to screen the completed task. In the analysis conversation, request processing of the pending inbox.

Installing the skill does not authorize creating conversations or sending project data. Cross-conversation capabilities depend on the client and permissions. Without transport, process the private inbox manually. Without an authorized writable workspace, report that nothing was saved.

Read the [classification rules](references/classification.md), [handoff contract](references/handoff.md), and [routing guidance](references/session-routing.md). Private reports, session identifiers, credentials, and proprietary artifacts do not belong in this repository or public issues.

## Maintain

Using the skill requires no Python runtime. Development tools require Python 3.9+:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/manage.py check
python -m unittest discover -s tests -v
python scripts/manage.py build
```

The build creates `dist/knowledge-analysis-<VERSION>.zip` from an explicit file list. Static checks and tooling tests do not validate model behavior or live conversation routing.

See [contribution guidelines](CONTRIBUTING.md), [maintenance and release steps](docs/maintenance.md), and the [changelog](CHANGELOG.md). Licensed under the [MIT License](LICENSE).

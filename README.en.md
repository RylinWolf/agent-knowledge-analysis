# Knowledge Analysis

[简体中文](README.md) · [MIT](LICENSE)

Find useful knowledge in AI-written code, design notes, and test results, then turn it into reports that help you choose what to explore further.

The chat where you write code identifies useful topics. A separate chat analyzes them, saves reports, and answers follow-up questions. You decide what to learn and when.

This project is an Agent Skill, a set of task instructions for an AI coding assistant, written primarily in Chinese. Using it requires no additional service or API key. Whether two chats can send material directly to each other depends on your client.

## Why this project exists

When AI can write large amounts of code, we also want its help finding what is worth learning from that work.

Reading all the generated code means first spending time looking for useful topics. Code is written to solve a particular problem. It mixes familiar patterns, repetitive business logic, details specific to the current project, and principles or design choices you have not yet understood. It is not arranged around your learning needs.

Suppose a task produces 2,000 lines of code. The parts worth studying closely might involve only a few underlying principles and design choices. This number is an illustration, not a measured result. You still need to understand the important ideas, but AI can help find them, collect the relevant code and test results, and assess what is worth studying.

### Separate finding, choosing, and understanding

Learning from a development task involves at least three kinds of work:

| Work | What AI can do | What you need to do |
| --- | --- | --- |
| Find useful topics | Identify ideas in code, design choices, failures, and tests, and point to the relevant places | Check their relevance to the actual problem when needed |
| Assess their value | Explain how something works, when it applies, other uses, and common misunderstandings | Choose what matters based on your knowledge, interests, and goals |
| Understand and master the knowledge | Offer explanations, counterexamples, comparisons, and further questions | Think, verify, and apply the ideas to develop your own understanding |

Knowledge Analysis aims to let the agent do most of the organizing in the first two steps, so you can spend your time choosing and understanding. Reports can help you find worthwhile questions. Mastering the subject still takes your own thought and practice.

### Keep development and learning on separate schedules

A development task can deliver a working feature and also reveal ideas worth exploring later.

| Activity | Main steps | Goal |
| --- | --- | --- |
| Development | Implement the feature → Review and test → Accept and deliver | Make the feature correct and reliable |
| Learning | Find useful topics → Check the code and test results, assess their value → Study selected topics | Build your understanding |

Further study can wait. Once the necessary reviews and acceptance checks are complete, the agent can save the topics and related material as files, then have the dedicated knowledge analysis chat prepare reports. Read them when you have time or interest. You do not need to finish studying every topic before continuing development.

Anything that affects correctness or security and cannot be reliably assessed still needs enough understanding and verification before delivery. Further study can happen later; the reviews and tests needed to establish correctness remain part of development.

## What the reports should explain

A useful report explains the knowledge and decisions behind the code. Listing new files, components, or API calls alone does not help you choose what to study.

For example, “Added TaskService using TransactionTemplate, Redis, and CompletableFuture” says what was used. Further analysis should ask: Which operations does the transaction actually cover? What assumptions change with asynchronous execution? Why was this approach chosen? When might it fail?

| Aspect | What the report should help you understand |
| --- | --- |
| Key concepts | Which ideas in this code and design are worth understanding |
| How it works | Why the technology behaves this way |
| Implementation choices | Why this approach was chosen and what problem it solves |
| Alternatives | The benefits, costs, and suitable uses of other approaches |
| Required conditions | What the approach depends on and whether those conditions have been verified |
| Possible failures | Which failures, concurrent operations, or environmental changes could break the approach |
| Common misunderstandings | What is easy to overlook or get wrong |
| Other uses | Which other problems this knowledge can help solve |

Reports should point to the relevant code, file versions, test results, or observations, and clearly state what could not be verified. This lets you understand the ideas alongside the code and use them again when similar problems arise.

### Example: asynchronous tasks and task status

Suppose an agent builds an asynchronous task module using Spring, MySQL, Redis, and RabbitMQ. A report could identify the following topics. This is an example; a real report should also identify the relevant code, test results, and unresolved questions.

| Topic | Questions worth exploring | Suggested study |
| --- | --- | --- |
| Database transactions and message sending | How should the system recover when a database commit or message send fails? Which operations does the transaction cover? | First understand which changes can be rolled back together, then study how to recover from message sending failures |
| Task status and concurrent changes | How can multiple workers avoid changing a completed task back to running? | Understand a state machine: the rules for changing a task's status, and how to prevent errors when changes happen at the same time |
| Repeated message processing | If processing succeeds but acknowledgment fails, what happens when the message is processed again? | Understand idempotency: processing the same message repeatedly should have the same business result as processing it once, avoiding duplicate charges or tasks |
| Specific CompletableFuture APIs | Which methods does this task need, and how are they used? | Look them up when needed; there is no need to memorize every method |

You could spend a few minutes reviewing these topics, then choose “How can a task eventually run if the database commit succeeds but the message send fails?” as a separate question to study. Explore how task records stay consistent across systems and how to recover from failures. These ideas may also apply to distributed tasks, workflows, or agent collaboration.

A development experience can help you discover the next question you want to study. The report helps you find the related code and material.

## Choosing how deeply to learn

The project groups knowledge into L1–L5 to help you decide how deeply to explore it:

| Level | Focus | Typical approach |
| --- | --- | --- |
| L1 · Tool usage | APIs, configuration, syntax, commands | Look up as needed |
| L2 · Implementation details | How frameworks, components, and specific algorithms are implemented | Study selectively based on practical needs |
| L3 · Technical mechanisms | How database transactions work, how programs access memory, how tasks run concurrently, and how data is stored | Understand why it works, what it requires, and when it can fail |
| L4 · General engineering principles | Design problems shared by different projects, such as keeping state consistent or deciding when to create and release resources | Build understanding across multiple examples |
| L5 · General mental models | Ways of thinking, such as feedback and causality, that help explain problems in different fields | Use concrete examples to assess whether a model applies elsewhere |

These levels distinguish specific usage, underlying behavior, and ideas shared across situations. They do not rank the value of knowledge. Familiar L4 material may teach you nothing new, while an L1 detail you need today may be important. Explanations need concrete principles and examples, rather than abstract terms or forced analogies.

By default, the skill prioritizes L3–L5 topics that may offer new understanding. You can also request L1/L2 analysis or revisit previously skipped topics. See the [classification guide](references/classification.md) for details.

## What it can do

- Find useful topics in code, design notes, and test results, and classify them as L1–L5.
- Focus by default on L3–L5 topics that may offer new understanding, while analyzing other material when you ask.
- Identify the relevant files, code versions, and test results, separating confirmed facts, possible explanations, and unverified claims.
- Keep using the selected knowledge analysis chat. If material cannot be sent directly, save it as files for later analysis.
- Report separately whether material was sent successfully and whether the report is complete. Receiving material is not the same as finishing analysis, and finishing a report does not mean you have learned the subject.

By default, only tasks with actual results, such as code or design notes, are analyzed. Routine progress updates and casual chat are not analyzed automatically.

## Installation

### Quick installation (recommended)

Most agent clients now support installing Skills through a chat. Send the installation package to your agent and ask it to install the Skill:

1. Download this project's ZIP installation package, named something like `knowledge-analysis-0.1.0.zip`.
2. Attach the ZIP file to a chat in your usual agent client. You do not need to extract it first.
3. Send the message below and follow the agent's instructions:

> Please install the knowledge-analysis Skill from the attached package.

### Manual installation

If your client cannot install an attachment directly, copy the files yourself:

1. Extract the ZIP package to get the `knowledge-analysis/` folder.
2. Copy the entire folder to the location where your client stores Skills, keeping `SKILL.md`, `references/`, `agents/`, and the other files together.
3. Refresh the skill list or restart the client, then find `knowledge-analysis`.

For Codex, choose one of these locations:

- Available in all projects: `~/.agents/skills/knowledge-analysis/`.
- Available in one project only: `.agents/skills/knowledge-analysis/` inside that project.

For other clients, check their documentation for the installation location. If a Skill with the same name already exists, decide whether to replace it first. See the [official Codex documentation](https://learn.chatgpt.com/docs/build-skills) for more installation options.

After installation, follow “Getting started” below to choose a folder for your records and a knowledge analysis chat.

## Getting started

You need a folder for knowledge records and a separate chat for reading reports and discussing what you learn. You can reopen this knowledge analysis chat and keep using it for later tasks.

Keep the records in a separate private folder, such as `~/.local/share/knowledge-analysis/`. Both your coding chat and your knowledge analysis chat need permission to read and write that folder.

### Codex: two ways to start

Codex desktop can create and find chats, and send messages to existing chats. You can start from the chat where you are already developing, or create the knowledge analysis chat yourself first.

#### Option 1: start from your current coding chat (recommended)

Send this in the chat where you are writing code:

```text
Use $knowledge-analysis.
Create or choose a knowledge analysis chat that I can keep using. Reuse a suitable existing chat, or create one if needed.
Save knowledge records in ~/.local/share/knowledge-analysis/.
For future tasks in this chat, send useful topics, relevant code, and test results to that chat for analysis.
```

Codex will select or create the knowledge analysis chat and tell you which one it is. You can open it later to read reports or ask further questions.

#### Option 2: create the knowledge analysis chat yourself

Create a new chat in Codex, give it a recognizable name such as “Knowledge Analysis,” and send:

```text
This is my ongoing knowledge analysis chat. Use $knowledge-analysis.
Save knowledge records in ~/.local/share/knowledge-analysis/.
Prepare the files needed in this folder, then use this chat to analyze knowledge and save reports.
```

Return to your original coding chat, select or reference the “Knowledge Analysis” chat you just created, and send:

```text
Use $knowledge-analysis.
Use the existing “Knowledge Analysis” chat I have selected.
Knowledge records are stored in ~/.local/share/knowledge-analysis/.
For future tasks in this chat, send useful topics, relevant code, and test results to that chat for analysis.
```

Specify the chat through its link, ID, or your client's chat reference feature. If several chats have the same name, select one first so material goes to the right place. For more detailed instructions, see the [setup guide](references/setup.md).

### Other clients

The following was checked against official documentation on **2026-12-03**.

| Client | Confirmed capabilities | Suggested use |
| --- | --- | --- |
| Claude Code | The [command-line tool](https://code.claude.com/docs/en/headless) can create chats and continue them by chat ID. [Cloud chats](https://code.claude.com/docs/en/claude-code-on-the-web) can receive follow-up messages from the command-line tool | Ask the agent to create or choose a knowledge analysis chat. Otherwise, create one yourself, save the material as files, and have that chat read them. Cloud chats also need access to the relevant material |
| OpenCode | Provides [chat management functions](https://opencode.ai/docs/api) that programs can use to find or create chats and send messages to a selected chat | Use the same approach as Codex |
| Gemini CLI | [Saves chats automatically](https://geminicli.com/docs/cli/session-management/) and can continue them by ID. Starting from different project folders shows different chat histories | Start the client from the folder containing your knowledge records and create the analysis chat there. Reopen it from the same folder later to continue analyzing saved records |
| Cursor | It has not yet been confirmed whether an agent in one chat can create another chat and send messages to it. The [original documentation link](https://cursor.com/docs/cli/overview) now redirects elsewhere | Use the Skill in your coding chat to save the material as files, then read them in your knowledge analysis chat |

This table is based on official documentation and available functions. The complete process of sending material and analyzing it has not yet been tested in the other clients. See the [client guide](references/session-routing.md) for commands and further details.

If the agent cannot send material directly to another chat, it saves the task description, relevant file locations, and test results in `inbox/` under the folder you specified. This is an ordinary folder for records waiting to be analyzed.

Open your knowledge analysis chat and send:

```text
Read the records waiting for analysis in ~/.local/share/knowledge-analysis/inbox/ and prepare analysis reports.
```

### Everyday use

- After a development task, say in your coding chat: “Use $knowledge-analysis to find knowledge worth learning from this task.”
- To read reports, analyze saved records, or explore a topic further, reopen the selected knowledge analysis chat and continue the conversation.

If you want the skill to look for useful topics automatically after each task that produces code or a design, follow the [setup guide](references/setup.md) to add the appropriate rule. See the [task records guide](references/handoff.md) for what material to save.

## Project files and personal records

This repository contains only the Skill instructions and maintenance tools. Your own knowledge records belong in a separate private folder:

| File or folder | Contents |
| --- | --- |
| `session.json` | Basic information about the selected knowledge analysis chat |
| `inbox/` | Task descriptions, relevant file locations, and test records waiting for analysis |
| `reports/` | Completed analysis reports |
| `index.md` | A list of topics and reports to help you find them later |

Keep these personal records separate from the public project repository. When reporting a problem or suggesting a change, do not attach actual task material, credentials, company code, user data, or personal learning records.

## Maintenance and checks

You do not need Python to use this Skill. To maintain the project or build an installation package, use Python 3.9 or later. The commands below install the required tools, check the files, run tests, and build the package:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/manage.py check
python -m unittest discover -s tests -v
python scripts/manage.py build
```

The package is created at `dist/knowledge-analysis-<VERSION>.zip`, where `<VERSION>` is the version number. It contains only the predefined Skill files, reference guides, files for the name and description displayed in the client, the license, and the version file.

GitHub Actions, GitHub's automated checking service, runs the same file checks, tests, and packaging steps. These checks cover the files and packaging tools. They do not prove that AI will follow every step correctly or replace testing the actual exchange of material between two chats.

Before contributing, read the [contribution guide](CONTRIBUTING.md). See the [maintenance guide](docs/maintenance.md) for versioning and release steps, and the [changelog](CHANGELOG.md) for previous changes.

## License

This project is licensed under the [MIT License](LICENSE).

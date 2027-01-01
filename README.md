<div align="center">

<img src="docs/assets/logo.svg" alt="SE Team" width="88">

# SE Team

### Plan it. Prove it. Then ship it.

A Claude Code plugin with **ten specialist agents** that take software from idea to release.<br>
One writes the requirements, one writes the tests, one writes the code, and a different one checks it.

[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-ce4a1c?logo=anthropic&logoColor=white)](#-install)
[![Agents](https://img.shields.io/badge/agents-10-0b4347)](#-the-team)
[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fsyed-imadulla%2FSE-Team%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&color=0b4347)](CHANGELOG.md)
[![Checks](https://github.com/syed-imadulla/SE-Team/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/SE-Team/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-0b4347)](LICENSE)

[Website](https://syed-imadulla.github.io/SE-Team/) · [Install](#-install) · [Prompts](docs/PROMPTS.md) · [Worked example](examples/README.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

</div>

---

## 🎯 What you get

| You get | Instead of |
|---|---|
| ✅ **Requirements you can test**: "95% of searches return within 2 seconds" | "It should be fast" |
| ✅ **Tests written before the code**, by an agent that doesn't write the code | Tests shaped to fit whatever was built |
| ✅ **Locked tests**: the coding agent can't edit them, and any change is found | A failing test quietly "fixed" |
| ✅ A **reviewer who didn't write it** and isn't told the author's reasons | One AI approving its own work |
| ✅ A **go or no-go** with proof for every requirement | "Everything works!" |
| ✅ **Every step saved as a file** in `docs/se/` | Decisions lost in a long chat |
| ✅ **Process that fits the job**: a small fix stays small | Ten agents for a typo |
| ✅ **You decide** scope, costly design choices and release | Finding out afterwards |

> 🛡️ Agents must show the command and its output for every claim. What they couldn't check is listed as **not verified**.

| ✅ What it is | ❌ What it isn't |
|---|---|
| A careful process for work where mistakes cost something | The fastest way to write a small script |
| A way to see software engineering happen, step by step | A way to skip understanding your own project |
| A second, third and fourth pair of eyes | A replacement for a qualified person on medical, financial or safety software |

---

## 👥 The team

Each agent has one question to answer and one kind of failure to hunt.

| Agent | Its question | Can write |
|---|---|---|
| 📋 **requirements-engineer** | Are we building the right product, and can every sentence be tested? | reports |
| 🗓️ **project-manager** | Is it worth doing, and what is the smallest useful piece? | reports |
| 📐 **architect** | What is hard to undo later, and what is the simplest structure? | reports |
| 🧪 **test-author** | What would prove this is missing or wrong? | tests, reports |
| 💻 **developer** | What is the simplest correct change? | code, **not tests** |
| 🔍 **code-reviewer** | Would I be happy to maintain this? | reports |
| 🔐 **security-engineer** | Who would abuse this, and how? | reports |
| 🐞 **qa-engineer** | What breaks when real parts and real people meet? | tests, reports |
| ✅ **release-tester** | Is every promise proven? | reports |
| ⚙️ **operations-engineer** | How will we know it broke, and how do we get back? | build and release files, **not tests** |

Your main Claude session is the lead. It picks who works, passes files between them, and reruns the important checks itself. You are the customer.

---

## ⚡ Install

In Claude Code:

```text
/plugin marketplace add syed-imadulla/SE-Team
/plugin install se-team@se-team-marketplace
```

Start a **new** session in your project folder, and you're ready. You need Python 3.8+ (as `python3`), and Git is recommended.

Terminal commands, updating, removing and troubleshooting: [`docs/INSTALL.md`](docs/INSTALL.md).

---

## 💬 Usage

| You type | You get |
|---|---|
| `/se-team:build` + what you want | A feature or a whole project, from requirements to release |
| `/se-team:fix` + what goes wrong | The bug reproduced, its cause found, a test that keeps it fixed |
| `/se-team:review` | Independent code and security reviews in one ranked list. Nothing is changed |
| `/se-team:release` + version | A go or no-go before a demo, submission or release |

A good first try:

```text
/se-team:build a to-do list app in Python. Use the Standard route and explain each step to me.
```

Say who will use it, what it must do and what it must never do, and the result gets much better. There are ready-made prompts in [`docs/PROMPTS.md`](docs/PROMPTS.md).

### Ask one specialist

```text
Use the se-team security-engineer to check the login code in this project.
```

### How much process?

| Route | For | Who works |
|---|---|---|
| **Small** | One obvious, safe change | The lead alone, with a test |
| **Standard** | One clear feature | Requirements, tests, code, review |
| **Full** | A new project, several parts, or anything risky | The rest of the team, where there is work for them |

Login, payments, personal data, database changes and deployment always bring in the right specialist, however small the change. You can also just name the route you want.

> [!IMPORTANT]
> **Full uses a lot of tokens.** On a smaller plan, start with Standard, and begin big jobs just after your limit resets. If you run out, progress is saved: open the folder later and say *"continue the unfinished se-team build"*.

---

## 🗺️ How it works

```mermaid
flowchart LR
    A["💡 Your idea"] --> B["📋 Requirements<br/>and plan"]
    B --> G1{"You approve<br/>the scope"}
    G1 --> C["📐 Design"]
    C --> D["🧪 Failing tests"]
    D --> E["🔒 Tests locked"]
    E --> F["💻 Code"]
    F --> H["🔍 Review<br/>+ security"]
    H -->|problems| F
    H --> I["🐞 System test"]
    I --> J["✅ Release test"]
    J --> G2{"You accept<br/>or reject"}
```

| Step | What happens |
|---|---|
| **Requirements** | Your idea becomes numbered statements, each with a check that passes or fails. Open questions come back to you |
| **Plan and design** | Small useful pieces first. If a decision is hard to undo, you see the options before it's made |
| **Failing tests** | Written from the requirements. Each must fail because the feature is missing, not because of a typo |
| **Lock** | The tests are fingerprinted |
| **Code** | The developer makes them pass. If a test is wrong, it must stop and say so |
| **Review** | A fresh agent reads the requirements and the diff, and runs the tests itself |
| **System test** | The running system meets four kinds of story: all goes well, a mistake, a failure, an interruption |
| **Release test** | Another agent checks each requirement from the outside, in a clean copy |
| **Your decision** | You get the evidence, the known problems and a short test to do by hand |

If the same problem survives two repair rounds, it stops and asks you.

---

## 👀 See a real run

### Small: a fine calculator, with the Standard route

We asked for a library fine calculator: *students pay Rs 2 a day for a week, then Rs 5, up to Rs 100, and staff pay half.*

- The requirements engineer spotted what the request left open: **is the cap applied before or after halving?** That decides whether staff pay at most Rs 50 or Rs 100.
- The test author wrote **37 tests** before any code existed.
- The reviewer planted **nine bugs** in a copy of the code. The tests caught all nine.
- The release tester said **go with conditions**, because nobody had chosen a licence and some handover steps hadn't been run.

### Bigger: an expense splitter, with the whole team

We asked for a command-line tool for flatmates, where *money must never be lost to rounding*.

- The architect stored money as **whole paise**, never as decimals.
- The test author's tests all passed, and then the system tester **still found five small defects** by using the program like a real person.
- The release tester started from a clean copy, killed the program mid-save to check that no data was lost, and **rehearsed the rollback**.
- It took **28 minutes** and about **$4**, and it is still a small program. That is the price of the full process.

The requirements, designs, tests, code and reports are all in [`examples/`](examples/README.md).

---

## 📏 Evidence

What has been tried so far, and what hasn't:

| Claim | Evidence | Status |
|---|---|---|
| The developer agent can't edit tests with the editing tools | Tried in a live session: the test edit was refused, the code edit went through | ✅ confirmed |
| A changed, added or deleted test is found | Automated tests, including an agent re-locking the tests to hide a change | ✅ tested on every push |
| **Standard** works from start to finish | Two small Python functions. One was stopped at Gate 1 and finished by a new session | ✅ 2 runs |
| **Full** works from start to finish | An expense-splitting tool with all ten agents: 57 tests pass, and system testing found five small defects that the earlier tests had missed | ✅ 1 run |
| `fix` finds the cause, not just the symptom | One wrong grade was reported. It also found and fixed the three other places with the same mistake | ✅ 1 run |
| `review` finds real bugs | We planted four: SQL injection, deleting other people's notes, an unsaved delete, a wrong page count. It found all four | ✅ 1 run |
| `release` gives an honest answer | Said *go with conditions* and listed what it couldn't check | ✅ 1 run |
| It works on a large or existing codebase, or outside Python | | ⏳ not tried |
| It beats one Claude session without the plugin | Not compared. Published studies of other multi-agent setups often find **no gain** in coding ([sources](docs/SOURCES.md)) | ❓ unknown |

That last row is why small jobs skip the team. What does have support is planning first, tests the coder can't change, and a separate reviewer, so that is where the effort goes.

---

## 🧰 The tools

Small scripts ship with the plugin. Standard library only, Python 3.8+, offline. The lead runs them for you.

| Script | What it does |
|---|---|
| `path_guard.py` | Runs before every edit and keeps each agent to its own files. Ignores everything that isn't an SE Team agent |
| `test_lock.py` | Fingerprints the tests before coding, then lists any that were changed, added or deleted |
| `trace.py` | Lists each requirement check and the test that names it. Fails if one is missing |
| `doctor.py` | Checks that the plugin is complete and the guard works |

```text
$ python3 scripts/test_lock.py verify docs/se/fine-calculator --digest b423f32a1bf1138c
FAIL: tests changed after locking
modified: tests/test_fines.py
```

The guard covers Claude's editing tools, not shell commands. Agents are told not to write files through the shell, and the lock catches it if a test changes anyway. `trace.py` proves that a test *mentions* a requirement, not that the test is good. That part is the reviewer's job.

---

## ❓ FAQ

<details>
<summary><b>Aren't ten agents too many?</b></summary>
<br>
For most jobs, yes. Standard uses four, and a small fix uses none. All ten are there so the right one is ready when you need it.
</details>

<details>
<summary><b>Will it write bug-free code?</b></summary>
<br>
No. It makes mistakes easier to find, and it tells you what wasn't checked. Read the diff and do the short acceptance test yourself.
</details>

<details>
<summary><b>Can it deploy or push my code?</b></summary>
<br>
Not without a clear yes from you for that exact action. This is an instruction to the agents, so keep Claude Code's permission prompts on as well.
</details>

<details>
<summary><b>Does it work with my language?</b></summary>
<br>
The agents use your project's own test tools. The guard recognises common test names in Python, JavaScript, TypeScript, Java, Kotlin, C#, Go, Ruby and Swift, and anything in a <code>tests</code> or <code>spec</code> folder. Only Python has been tried live. Rust tests written inside source files aren't recognised as tests.
</details>

<details>
<summary><b>Can I use it in ChatGPT or another app?</b></summary>
<br>
Not as a plugin. There is <a href="docs/PROMPTS.md#without-the-plugin">one long prompt</a> you can paste anywhere, without the guard and the lock.
</details>

<details>
<summary><b>I'm a student. Can I use it for my project?</b></summary>
<br>
It was built by following a software engineering course, and it names the topic at each step: see the <a href="docs/COURSE_MAP.md">course map</a>. Check your college's rules on AI help, and make sure you can explain every part yourself.
</details>

---

## 📚 Sources

The engineering comes from Sommerville's *Software Engineering*, Hughes and Cotterell's *Software Project Management*, and current standards from ISO, OWASP, W3C and Google's SRE and code review guides. The team design comes from published studies, including ones that argue *against* using many agents.

Each source, what it showed, its limits, and which rules are only our own judgment: [`docs/SOURCES.md`](docs/SOURCES.md).

## 🔒 Security

Markdown instructions, a few small Python scripts and one hook that checks file edits. No telemetry and no servers, and the scripts never use the network. Details and known limits: [SECURITY.md](SECURITY.md).

## 🤝 Contributing

Reports of an agent doing the wrong thing are the most useful help right now. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📄 License

Open source under the **[MIT License](LICENSE)**. Use, copy, modify and share it, as long as you keep the copyright notice.

<sub>© 2027 Syed Imadulla · Made for people who want to know it works, not hope it does.</sub>

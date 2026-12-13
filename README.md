<!-- jr-brand:start -->
<p align="center">
  <a href="https://jannikreinhard.com/">
    <img src="https://raw.githubusercontent.com/JayRHa/.github/main/assets/readme/brand-header.png" alt="Jannik Reinhard — I help enterprises ship secure AI agents" width="100%">
  </a>
</p>
<p align="center">
  <a href="https://jannikreinhard.com/">Website</a> ·
  <a href="https://www.linkedin.com/in/jannik-r/">LinkedIn</a> ·
  <a href="https://x.com/jannik_reinhard">X</a> ·
  <a href="https://www.youtube.com/@jannikreinhard">YouTube</a>
</p>
<!-- jr-brand:end -->

# Microsoft 365 Agent Toolkit

**Type:** Developer toolkit · **Status:** Community project

## Overview

A calendar invite says Friday, a Teams message suggests Monday and a draft expands a pilot to every device. [Try the three-message example](examples/workday.md) and check what a Microsoft 365 agent can actually confirm.

[Browse Copilot Catalog](https://jayrha.github.io/copilot-catalog/) · [Get Prompt Optimizer for Chrome and Edge](https://github.com/JayRHa/copilot-prompt-optimizer#quickstart) · [Download all nine packages](https://github.com/JayRHa/m365-agent-toolkit/releases/tag/v1.0.0)

## Quickstart

1. Read the [Microsoft 365 agent skill](skills/microsoft-365-agent/SKILL.md). Its worked case needs no tenant data.
2. In [Copilot Cowork](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-customize), if uploads are enabled, select **Plugins → Add → Upload** and choose the individual [SKILL.md](https://raw.githubusercontent.com/JayRHa/m365-agent-toolkit/main/skills/microsoft-365-agent/SKILL.md) or a Cowork ZIP below. Review the instructions first.
3. Give it the [example](examples/workday.md). Friday is confirmed. Monday and the wider scope still need approval.

## Choose a package

Each row has five skills and three formats. Choose one format for your host.

| Collection | Cowork | Declarative agent | GitHub Copilot CLI |
| --- | --- | --- |
| Workday Brief | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/workday-cowork.zip) | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/workday-agent.zip) | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/workday-cli.zip) |
| Rollout Desk | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/delivery-cowork.zip) | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/delivery-agent.zip) | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/delivery-cli.zip) |
| Agent Workshop | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/builder-cowork.zip) | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/builder-agent.zip) | [Download ZIP](https://github.com/JayRHa/m365-agent-toolkit/releases/download/v1.0.0/builder-cli.zip) |

- **Cowork** includes five skill folders, a Microsoft 365 manifest and icons. It has no connectors. See the [package specification](https://learn.microsoft.com/en-us/microsoft-365-copilot/cowork/cowork-plugin-development).
- **Declarative agent** is a separate Microsoft 365 app with combined instructions and five starters. Review the manifest and pilot the ZIP through the approved custom-app process for your organization. See the [declarative schema](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-manifest-1.9).
- **GitHub Copilot CLI** uses [Agent Plugins 1.0](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating). Extract the CLI ZIP into its own folder and run `copilot plugin install ./workday-cli` from its parent when using the Workday package. Use the actual folder name.

Package checks cover file layout, schemas and examples. Tenant availability, installation, agent answers and store approval require separate verification. These are independent community samples. [Privacy](PRIVACY.md) · [SHA-256 checksums](packages/SHA256SUMS)

## Skill library

| Skill | Worked example |
| --- | --- |
| [Microsoft 365 agent](skills/microsoft-365-agent/SKILL.md) | Mail M1 on 3 June confirms Friday's pilot. Teams T2 later asks if Monday might work. What is confirmed and what should I ask? |
| [Outlook reply desk](skills/outlook-reply-desk/SKILL.md) | Customer asks for a price by Friday. Internal note says budget approval is pending. Draft a reply. |
| [Teams decision log](skills/teams-decision-log/SKILL.md) | 09:10 Ari suggests option A. 09:14 Lee says investigate B. 09:20 Ari approves A for the pilot only. |
| [Excel variance notes](skills/excel-variance-notes/SKILL.md) | Sheet Budget rows show A 100 to 120 and B 0 to 5. Report the change. |
| [Planner handoff](skills/planner-handoff/SKILL.md) | Alex will send the draft. After review, release notes can be published. Create a task plan. |
| [Intune pilot gate](skills/intune-pilot-gate/SKILL.md) | Pilot goal is 95% of 50 devices. 46 succeeded, 2 failed and 2 have no report. Expand? |
| [Message Center triage](skills/message-center-triage/SKILL.md) | Notice MC-EXAMPLE moves opt-in from May to June. Tenant setting unknown. List checks. |
| [SharePoint access review](skills/sharepoint-access-review/SKILL.md) | Folder F inherits Team A and has a guest link with no supplied expiry. Who read it? |
| [Incident handoff](skills/incident-brief/SKILL.md) | 10 UTC provider reports recovery. 10:07 UTC a login still fails in one region. Write a status. |
| [Copilot adoption review](skills/copilot-adoption-review/SKILL.md) | 60 of 100 were active in May. 72 of 120 in June. Has the adoption rate risen? |
| [Copilot agent designer](skills/copilot-agent-designer/SKILL.md) | Design a support agent that answers from a policy file and flags outdated guidance. |
| [Prompt lab](skills/copilot-prompt-lab/SKILL.md) | Improve this draft for Outlook. Tell everyone about the Windows update. Do not send. |
| [MCP tool review](skills/mcp-tool-review/SKILL.md) | Available tools are list_tickets, update_ticket and email_summary. The task is to count tickets. |
| [Copilot evaluation author](skills/copilot-eval-author/SKILL.md) | Check a summarizer that must never invent deadlines. Design one negative case. |
| [Flow design review](skills/power-automate-design/SKILL.md) | One form response should create one task and then notify the lead. The same event arrives twice. |

## Try both bots locally

Use Python 3.12. The dependency set was resolved for Linux x86-64 and also tested on macOS with Apple silicon. On Windows activate the environment with `.venv\\Scripts\\Activate.ps1`.

```sh
git clone https://github.com/JayRHa/m365-agent-toolkit.git
cd m365-agent-toolkit
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python bots.py desk excel
python bots.py desk microsoft-365-agent
python bots.py pilot 50 46 2 95
```

The **desk** bot recommends a skill by keyword and gives a worked case when you pass its ID. The **pilot** bot counts 46 successes out of 50 eligible devices, including two missing reports in the denominator. The result is 92%, below the 95% threshold.

Both [handlers](bots.py) use the [Microsoft 365 Agents SDK](https://github.com/microsoft/Agents) with an in-memory terminal channel. They do not require a bot registration. A hosted Teams deployment needs a separate authenticated adapter, registration and channel configuration.

## Two local MCP servers

Use a client that supports stdio. The [example VS Code configuration](examples/mcp.json) expects the repository as the workspace root and a local virtual environment. Review it before adding entries to your workspace configuration. On Windows point each command to the virtual environment's `Scripts/python.exe`. The client starts each process and sends JSON-RPC requests through standard input.

| Command | Tools | Try |
| --- | --- | --- |
| `python servers.py workday` | `find_skill`, `sample_prompt`, `review_actions`, `explain_variance` | Find Excel skills and compare a baseline of 100 with a current value of 87. |
| `python servers.py rollout` | `check_pilot`, `compare_assignments` | Compare `include\|pilot\|none\|-` with `include\|pilot\|exclude\|shared`. |

Use opaque, stable IDs for assignments. The format is intent, target ID, filter mode and filter ID separated by vertical bars. Group overlap and effective reach remain unknown. Both servers are read-only and use supplied data. [Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-add-existing-server-to-agent) requires a separately hosted Streamable HTTP service. These examples have no external endpoint.

## Reproduce the checks

```sh
python scripts/package.py
python -m unittest discover -s tests -v
git diff --exit-code -- packages
```

The tests start both MCP servers, negotiate sessions, exercise all six tools, send SDK messages and verify every ZIP. For schema validation download the three files named in [the packaging script](scripts/package.py) into a directory as `cowork-schema.json`, `da-schema.json` and `cli-schema.json`. Run `python scripts/package.py --schemas /path/to/directory`.

## License

[MIT](LICENSE) · [Report a security issue](SECURITY.md)

<!-- jr-brand-footer:start -->
---

[Articles and guides](https://jannikreinhard.com/) · [Repository index](https://github.com/JayRHa/.github/blob/main/REPOSITORIES.md)
<!-- jr-brand-footer:end -->

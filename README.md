<!-- ha-marketplace:exclude-start -->

# Shift Schedule

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)

![Project Maintenance][maintenance-shield]
[![Checks][checks-shield]][checks]

<!--
Uncomment and customize these badges if you want to use them:

[![Discord][discord-shield]][discord]
-->

**✨ Develop in the cloud:** Want to contribute or customize this integration? Open it directly in GitHub Codespaces - no local setup required!

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Waschdel/shift-schedule?quickstart=1)

<!-- ha-marketplace:exclude-end -->

<!-- blueprint-origin:start -->
<!-- Optional: move or delete this block. If you keep the seals, leave them unchanged; the sentence is yours.
     The release notes get them from .github/release-notes/footer.md. -->
<a href="https://github.com/jpawlowski/ha-integration-blueprint/blob/main/docs/blueprint/BUILT_ON.md#cared-for">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/cared-for-dark.svg">
    <img src="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/cared-for-light.svg" alt="Cared for by a person" width="120" height="120" align="right">
  </picture>
</a>
<a href="https://github.com/jpawlowski/ha-integration-blueprint/blob/main/docs/blueprint/BUILT_ON.md#built-to-last">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/built-to-last-dark.svg">
    <img src="https://raw.githubusercontent.com/jpawlowski/ha-integration-blueprint/main/docs/blueprint/assets/built-to-last-light.svg" alt="Built to last, HA Blueprint" width="120" height="120" align="right">
  </picture>
</a>

AI tools help build this. Deciding what goes in and keeping it working still takes a person's time.
<!-- blueprint-origin:end -->

## ✨ Features

- **Enter shifts as times**: `06:00-14:00, 06:00-14:00, 22:00-06:00, -` plans four days at once
- **Editable calendar**: See, add, change, and delete shifts in the Home Assistant calendar
- **Sensors for automations**: Today's and tomorrow's shift, the start of the next shift, and whether a shift is running
- **Optional shift types**: Give recurring times a short code like `F`
- **One schedule per person**: Add the integration once for each person
- **Local**: Shifts are stored in Home Assistant, nothing leaves it

<!-- ha-marketplace:exclude-start -->

## 🚀 Quick Start

### Step 1: Install the Integration

**Prerequisites:** Home Assistant 2026.12 or newer, which has the Marketplace built in (**Settings** → **Marketplace**).

In the Marketplace, open this repository and select **Download**. It loads right away, without a restart.

Click the button below to open this repository in the Marketplace:

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Waschdel&repository=shift-schedule&category=integration)

An installation made through HACS earlier carries over to the Marketplace on its own.

> [!NOTE]
> The My Home Assistant redirect will first take you to a landing page. Click the button there to open your Home Assistant instance.

<details>
<summary><strong>Manual Installation (Advanced)</strong></summary>

If you prefer not to use the Marketplace:

1. Download `shift_schedule.zip` from the [latest release][releases]
2. Unpack it into a new folder `custom_components/shift_schedule/` in your Home Assistant configuration directory; its files are at the root of the archive
3. Restart Home Assistant

</details>

### Step 2: Add and Configure the Integration

**Important:** Install the integration first (see Step 1).

#### Option 1: One-Click Setup (Quick)

Click the button below to open the configuration dialog:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=shift_schedule)

Enter a name, for example the name of the person, and select **Submit**.

#### Option 2: Manual Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **"+ Add Integration"**
3. Search for "Shift Schedule"
4. Follow the same setup steps as Option 1

### Step 3: Enter your shifts

Open the calendar, or use the **Set shifts** action under **Settings** → **Tools** → **Actions**. Both are described
in [Entering shifts](#entering-shifts).

<!-- ha-marketplace:exclude-end -->

## Entering shifts

### Several days at once

The `shift_schedule.set_shifts` action takes one entry per day, starting on `start_date`, or today if you leave it out:

```yaml
action: shift_schedule.set_shifts
data:
  config_entry_id: 01JG3T2Q6Z9K4V8P0N5R7X2M1A # the action editor lets you pick it
  start_date: "2027-01-04"
  shifts: 06:00-14:00, 06:00-14:00, 22:00-06:00, -
```

- An entry is a time range (`06:00-14:00` or `6-14`), the code or name of a shift type, or `-` for a day without a shift.
- Separate entries with commas, spaces, or line breaks. A day left empty between two commas is refused; use `-`.
- An end that is not after the start is on the next day.
- The action replaces the shifts that start on the entered days. Other days stay as they are.

### On a dashboard

Two cards ship with the integration, described in [`docs/user/EXAMPLES.md`](docs/user/EXAMPLES.md#dashboard):

- **Shift week**: enter a start and an end for each day of a week, or mark the day as free.
- **Shift list**: see the next days in a compact table, and tap a day to edit its week.

### In the calendar

- **With times**: Create an event from the start to the end of the shift. The title becomes the name of the shift.
- **All day**: Use the times or a shift type as the title, for example `06:00-14:00`. An event over several days
  becomes one shift per day.

Repeating events are not supported yet.

### Shift types (optional)

Under **Configure**, you can give recurring times a code and a name, for example `F`, `Früh`, 06:00 to 14:00. You can
then type `F F -` instead of the times. Changing a shift type does not change shifts you already entered.

## Entities

| Entity                           | State                                                                                       |
| -------------------------------- | ------------------------------------------------------------------------------------------- |
| `calendar.<name>`                | On during a shift; holds all shifts                                                         |
| `sensor.<name>_shift_today`      | Name or times of the shift that starts today, or `no_shift`                                 |
| `sensor.<name>_shift_tomorrow`   | The same for tomorrow                                                                       |
| `sensor.<name>_next_shift_start` | Date and time the next shift starts                                                         |
| `sensor.<name>_upcoming_shifts`  | Number of shifts in the next days; the `days` attribute lists every day, free ones included |
| `binary_sensor.<name>_working`   | On while a shift is running                                                                 |

A night shift belongs to the day it starts on. The sensors carry the start and end of the shift as attributes.

## Actions

| Action                         | What it does                                                        |
| ------------------------------ | ------------------------------------------------------------------- |
| `shift_schedule.set_shifts`    | Enters one shift per day and replaces those days                    |
| `shift_schedule.delete_shifts` | Deletes the shifts from `start_date` to `end_date`                  |
| `shift_schedule.get_shifts`    | Returns the shifts of the next `days` days (7 by default) as a list |

Automation and dashboard examples: [`docs/user/EXAMPLES.md`](docs/user/EXAMPLES.md).

## Troubleshooting

### Enable Debug Logging

To enable debug logging for this integration, add a `logger` entry to your `configuration.yaml`:

<details>
<summary><strong>Debug logging configuration</strong></summary>

```yaml
logger:
  default: info
  logs:
    custom_components.shift_schedule: debug
```

</details>

<details>
<summary><strong>Download diagnostics</strong></summary>

1. Go to **Settings** → **Devices & Services** → **Shift Schedule**
2. Open the **3 dots menu** and select **Download diagnostics**

</details>

<!-- ha-marketplace:exclude-start -->

## 🤝 Contributing

Contributions are welcome! Please open an issue or pull request if you have suggestions or improvements.

You have three options to set up a development environment — expand below for full details.

<details>
<summary><strong>Development Setup</strong></summary>

Options 1 and 2 provide the same fully-configured dev container with Home Assistant, Python 3.14, Node.js LTS, and all necessary tools; they differ only in where it runs. Option 3 sets up the checkout without a container.

### Option 1: GitHub Codespaces (Recommended) ☁️

Develop directly in your browser without installing anything locally!

1. Click the green **"Code"** button in this repository
2. Switch to the **"Codespaces"** tab
3. Click **"Create codespace on main"**
4. **Wait for setup** (2-3 minutes first time) — everything installs automatically
5. **Create a branch** before you change anything, because the codespace starts on `main`: `git switch -c fix/short-description`

> [!TIP]
> Codespaces gives you **60 hours/month free** for personal accounts. When you start Home Assistant (`script/develop`), port 8123 forwards automatically.

### Option 2: Local Development with VS Code 💻

#### Prerequisites

You'll need these installed locally:

- **A Docker-compatible container engine** — see options by platform:

  | Option                                                                                                                   | 🍎 macOS | 🐧 Linux | 🪟 Windows | Notes                                                                                                                                                                                                                                     |
  | ------------------------------------------------------------------------------------------------------------------------ | :------: | :------: | :--------: | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | [Docker Desktop](https://www.docker.com/products/docker-desktop/)                                                        |    ✅    |    ✅    |     ✅     | **Easiest starting point for all platforms.** GUI-based, well-documented, one installer. Uses WSL2 as default backend on Windows (Hyper-V also available). Installation requires admin rights; daily use does not. Free for personal use. |
  | [OrbStack](https://orbstack.dev/) ⭐                                                                                     |    ✅    |    —     |     —      | **Recommended for macOS** once Docker Desktop feels slow. Starts in ~2s, much lighter on RAM/CPU, full Docker API compatibility. Free for personal use.                                                                                   |
  | [Docker CE](https://docs.docker.com/engine/install/) (native) ⭐                                                         |    —     |    ✅    |     —      | **Recommended for Linux.** Install directly via your package manager — no VM, no GUI, no overhead. Free.                                                                                                                                  |
  | [WSL2](https://learn.microsoft.com/windows/wsl/install) + [Docker CE](https://docs.docker.com/engine/install/ubuntu/) ⭐ |    —     |    —     |     ✅     | **Recommended for Windows** once you're comfortable with WSL2. Docker runs natively inside WSL2 — no GUI overhead. Requires one-time WSL2 setup. Free.                                                                                    |
  | [Rancher Desktop](https://rancherdesktop.io/)                                                                            |    ✅    |    ✅    |     ✅     | Open source by SUSE. GUI-based, uses WSL2 on Windows. Good alternative to Docker Desktop. Free.                                                                                                                                           |
  | [Colima](https://github.com/abiosoft/colima)                                                                             |    ✅    |    ✅    |     —      | CLI-only, very lightweight. Good for terminal-focused workflows. Free.                                                                                                                                                                    |

- **VS Code** with the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
- **Git** — macOS and Linux usually have it already; see below if not, or to get a newer version:
  - **🍎 macOS:** The system Git (`xcode-select --install`) works fine. Recommended: `brew install git` ([Homebrew](https://brew.sh/)) for a current version.
  - **🐧 Linux:** Usually pre-installed. If not: `sudo apt install git` (or your distro's equivalent).
  - **🪟 Windows + WSL2 ⭐:** Install Git _inside WSL2_ with `sudo apt install git`. Git on Windows itself is not needed — VS Code clones and operates entirely within WSL2.
  - **🪟 Windows + Docker Desktop:** Install via `winget install Git.Git` or download [Git for Windows](https://git-scm.com/download/win).
- **Hardware** — the devcontainer runs a full Home Assistant instance including Python tooling:

  |          | Minimum    | Recommended                           |
  | -------- | ---------- | ------------------------------------- |
  | **RAM**  | 8 GB       | 16 GB or more                         |
  | **CPU**  | 4 cores    | 8 cores or more                       |
  | **Disk** | 10 GB free | 20 GB free (SSD strongly recommended) |

> [!TIP]
> **Not sure which Docker option to pick?** Start with [Docker Desktop](https://www.docker.com/products/docker-desktop/) — it works on all platforms, has a GUI, and needs no extra setup. The ⭐ options are faster alternatives once you're comfortable. macOS and Linux offer the best devcontainer experience — containers run with no extra VM layer and file I/O is fast. Windows works well too; this integration uses named container volumes (files live inside WSL2, not on the Windows drive) to keep performance acceptable.

> [!NOTE]
> **New to Dev Containers?** See the [VS Code Dev Containers documentation](https://code.visualstudio.com/docs/devcontainers/containers#_system-requirements) for system requirements and how to install the extension. **Once the extension is installed, you're done** — this repository already ships a complete devcontainer configuration. You don't need to follow the rest of the VS Code guide; the setup steps below are all that's needed.

#### Setup Steps

1. **Clone in a Dev Container:**

   **🍎 macOS / 🐧 Linux:** Clone the repository and open the folder in VS Code → click **"Reopen in Container"** when prompted (or `F1` → **"Dev Containers: Reopen in Container"**).

   **🪟 Windows:** In VS Code, press `F1` → **"Dev Containers: Clone Repository in Named Container Volume..."** and enter the repository URL. This keeps files inside WSL2 for best I/O performance.

2. Wait for the container to build (2-3 minutes first time)

3. **Create a branch** for your change: `git switch -c fix/short-description`

4. **Start developing**:

   ```bash
   script/develop  # Home Assistant runs at http://localhost:8123
   ```

### Option 3: Without a Dev Container 🧑‍💻

Claude Code, Codex, OpenCode or GitHub Copilot can work on the repository directly — on your machine or in their
cloud environments. When a session starts, the agent's hook prepares the checkout: in a Claude Code cloud session it
installs everything by itself, and Codex cloud picks up the install command from `AGENTS.md`. Nothing has to be
configured in the cloud environment.

On your own machine, the scripts need bash 4.4 or newer (on macOS: `brew install bash`). Install
[mise](https://mise.jdx.dev/getting-started.html), which provides [uv](https://docs.astral.sh/uv/) and the other tools in
their pinned versions; without mise you have to install them yourself, and the setup stops when uv is missing. Then run:

```bash
script/setup/bootstrap  # Python, the tools from mise.toml, Home Assistant and the test dependencies
script/develop          # Home Assistant runs at http://localhost:8123
```

</details>
<!-- ha-marketplace:exclude-end -->

---

## 🤖 AI-Assisted Development

> [!NOTE]
> **Transparency Notice:** This integration was developed with assistance from AI coding agents (GitHub Copilot,
> Claude, and others). AI assistance by itself neither guarantees nor rules out software quality. To make an informed
> installation decision, review the project's stated maturity, known limitations, automated test coverage, real-device
> testing, and the extent of human review. The maintainer should replace the fields below with accurate project-specific
> details rather than implying checks that were not performed. See the blueprint's [`AI_POLICY.md`](AI_POLICY.md) for
> guidance.
>
> - **AI assistance:** limited / substantial / predominant
> - **Human review:** complete / partial / spot-checked / not performed
> - **Automated tests:** [describe or state "not performed"]
> - **Real-device or service testing:** [describe or state "not performed"]
> - **Work behind it:** [devices or accounts tested, how long it has been maintained, or state "not stated"]
> - **Maturity and known limitations:** [describe]
>
> If you encounter unexpected behavior, please [open an issue](../../issues) on GitHub.
>
> _This section can be removed or modified if AI assistance was not used in your integration's development._

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

<!-- ha-marketplace:exclude-start -->

---

**Made with ❤️ by [@Waschdel][user_profile]**

<!-- ha-marketplace:exclude-end -->

---

[checks]: https://github.com/Waschdel/shift-schedule/actions/workflows/lint.yml
[checks-shield]: https://img.shields.io/github/actions/workflow/status/Waschdel/shift-schedule/lint.yml?branch=main&label=checks&style=for-the-badge
[commits-shield]: https://img.shields.io/github/commit-activity/y/Waschdel/shift-schedule.svg?style=for-the-badge
[commits]: https://github.com/Waschdel/shift-schedule/commits/main
[license-shield]: https://img.shields.io/github/license/Waschdel/shift-schedule.svg?style=for-the-badge
[maintenance-shield]: https://img.shields.io/badge/maintainer-%40Waschdel-blue.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/Waschdel/shift-schedule.svg?style=for-the-badge
[releases]: https://github.com/Waschdel/shift-schedule/releases
[user_profile]: https://github.com/Waschdel

<!-- Optional badge definitions - uncomment if needed:
[discord]: https://discord.gg/Qa5fW2R
[discord-shield]: https://img.shields.io/discord/330944238910963714.svg?style=for-the-badge
-->

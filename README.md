<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ffd6e7,50:d9d4ff,100:bfe9ff&height=210&section=header&text=destiny&fontSize=76&fontColor=51445f&animation=fadeIn&fontAlignY=36&desc=your%20tiny%20offline%20desktop%20companion&descAlignY=58&descSize=18" width="100%" alt="Destiny banner" />

<a href="https://github.com/im-aswajith">
  <img src="https://readme-typing-svg.demolab.com?font=Quicksand&weight=600&size=21&pause=1200&color=B78BCB&center=true&vCenter=true&width=650&lines=Hello%2C+I'm+Aswajith+%F0%9F%8C%B7;Meet+Destiny+%E2%80%94+your+offline+desktop+agent;A+little+AI+magic%2C+right+on+your+Windows+PC+%E2%9C%A8" alt="Typing introduction" />
</a>

<br/>

[![Python](https://img.shields.io/badge/Python-3.x-9B8AC4?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Powered%20by-Ollama-8C79B8?style=for-the-badge)](https://ollama.com/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-A6A0D8?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![License](https://img.shields.io/badge/License-Add%20your%20license-F2A7C3?style=for-the-badge)](#license)

**A small, local-first AI desktop assistant that turns natural-language requests into mouse, keyboard, and window actions.**

[About](#-about) · [Features](#-features) · [Setup](#-getting-started) · [Commands](#-commands) · [Safety](#-safety-first)

<br/>

<img src="https://raw.githubusercontent.com/andreasbm/readme/master/assets/lines/rainbow.png" alt="" width="100%"/>

</div>

## 🌷 About

**Destiny** is an offline terminal-based desktop agent for Windows 10 and Windows 11. It uses a locally hosted language model through [Ollama](https://ollama.com/) to understand what you ask, produce a structured action plan, and carry out that plan on your desktop.

Instead of navigating every little thing yourself, you can type a request in everyday language. Destiny asks the local model for actions, then uses Python desktop-automation libraries to perform them.

> 💗 Built to keep the experience simple, local, and a little magical.

### ✨ What happens behind the scenes?

```text
       Your request
            │
            ▼
   Destiny terminal interface
            │
            ▼
      Local Ollama model
            │
            ▼
    Structured JSON action plan
            │
            ▼
    Python action executor
            │
      ┌─────┼─────────┐
      ▼     ▼         ▼
    Mouse Keyboard  Windows
```

## 🪄 Features

- **Natural-language control** — describe what you want in plain language.
- **Local model inference** — sends prompts to an Ollama model running on your machine.
- **Mouse automation** — click, right-click, double-click, move, and scroll.
- **Keyboard automation** — type text and send keyboard shortcuts.
- **Window management** — focus, minimize, maximize, restore, and close windows by title.
- **Application launching** — supports common Windows apps, UWP app URI shortcuts, executable names, and a `Win + R` fallback.
- **Optional reasoning mode** — toggle the model's thinking support while the program is running.
- **PyAutoGUI failsafe** — moving the mouse to the top-left corner can trigger PyAutoGUI's emergency stop.

## 🧰 Tech stack

| Technology | Purpose |
|---|---|
| Python | Main application and action orchestration |
| Ollama | Runs the language model locally |
| `lfm3:1.7b` | Model configured in the project |
| PyAutoGUI | Mouse, keyboard, and scrolling automation |
| PyGetWindow | Finds and manages desktop windows |
| pynput | Keyboard and mouse controller setup |

## 🚀 Getting started

### 1. Requirements

- Windows 10 or Windows 11
- Python 3.x
- [Ollama for Windows](https://ollama.com/download)
- Enough available memory and storage to run the selected local model

### 2. Clone the repository

```bash
git clone https://github.com/im-aswajith/destiny.git
cd destiny
```

### 3. Install Python dependencies

```bash
python -m pip install ollama pyautogui pygetwindow pynput
```

### 4. Download the model

Install and start Ollama, then pull the model used by the project:

```bash
ollama pull lfm3:1.7b
```

Make sure the Ollama service is running before starting Destiny.

### 5. Run Destiny

If your Python file is named `v2.py`, run:

```bash
python v2.py
```

You should see the Destiny terminal prompt:

```text
============================================================
  Offline Desktop Agent  |  model: lfm3:1.7b
  Thinking: OFF   (toggle with :think on / :think off)
  Type natural language or commands (exit / quit to stop)
============================================================

agent>
```

Now enter a desktop task in natural language. Keep requests clear and specific, especially when asking Destiny to interact with windows or screen coordinates.

## 💬 Commands

### Everyday requests

Examples of requests you can type at the `agent>` prompt:

```text
Open Notepad
Open calculator
Launch Chrome
Type hello world
Minimize Chrome
Restore Notepad
Scroll down
```

These are examples of natural-language prompts, not guaranteed command aliases. The local model decides which supported actions to return.

### Built-in runtime commands

| Command | What it does |
|---|---|
| `:think` | Shows whether thinking mode is enabled |
| `:think on` | Enables thinking mode |
| `:think off` | Disables thinking mode |
| `exit`, `quit`, or `q` | Exits Destiny |

### Supported action types

The model is instructed to return JSON containing an `actions` list. The executor supports:

| Action | Required fields / purpose |
|---|---|
| `launch` / `open` | `app` — launch an application |
| `click` | `x`, `y` — left-click a screen coordinate |
| `right_click` | `x`, `y` — right-click a screen coordinate |
| `double_click` | `x`, `y` — double-click a screen coordinate |
| `move` | `x`, `y` — move the pointer |
| `type` | `text` — type text |
| `hotkey` | `keys` — press a keyboard shortcut |
| `minimize` | `title` — minimize a matching window |
| `maximize` | `title` — maximize a matching window |
| `restore` | `title` — restore a matching window |
| `close` | `title` — close a matching window |
| `focus` | `title` — activate a matching window |
| `scroll` | `clicks` — scroll; negative values scroll down |
| `wait` | `seconds` — pause before the next action |
| `speak` | `text` — print a message in the terminal |

## ⚙️ Configuration

The main settings are near the top of the Python file:

```python
MODEL = "lfm3:1.7b"
THINKING_ENABLED = False
```

- Change `MODEL` to the name of a model available in your Ollama installation.
- `THINKING_ENABLED` controls whether the app requests and prints the model's optional reasoning field.
- You can also switch thinking mode during a session with `:think on` and `:think off`.

The program uses a low temperature (`0.1`) to encourage more consistent structured action output.

## 🪟 Application launching

Destiny attempts to launch applications in this order:

1. **Known Windows URI protocols** — for apps such as Settings, Microsoft Store, Camera, Photos, Clock, Calendar, and Mail.
2. **Direct executable launch** — tries known executable aliases or the supplied application name.
3. **Run dialog fallback** — opens the Windows Run dialog with `Win + R` and enters the requested app name.

The exact result depends on your Windows installation, installed applications, PATH configuration, and permissions.

## 🛡️ Safety first

Desktop automation can affect real files, windows, and applications. Please use Destiny thoughtfully.

- **Stay nearby.** Watch what the agent does, especially when testing a new prompt.
- **Avoid sensitive tasks.** Do not use it for banking, purchases, password entry, account changes, or other high-impact actions.
- **Be careful with `close`.** Closing a window may discard unsaved work.
- **Understand coordinate clicks.** A click is sent to a screen position; the wrong position can trigger an unintended action.
- **Keep the failsafe enabled.** PyAutoGUI's failsafe is enabled in the project. Moving the pointer to the top-left corner is its emergency-stop gesture.
- **Use a trusted local model.** Model output is parsed and executed as actions, so unexpected or malformed output can cause errors or unintended behavior.
- **Test in a safe environment.** Start with harmless actions and unsaved test documents.

**Important:** Destiny currently executes the actions returned by the model without asking for per-action confirmation. The PyAutoGUI failsafe is useful, but it is not a complete safety system.

## 🧩 Project structure

```text
destiny/
├── v2.py          # Main offline desktop agent
└── README.md      # Project documentation
```

Your repository may contain additional files as the project grows.

## 🐛 Troubleshooting

<details>
<summary>Ollama connection or model errors</summary>

- Confirm Ollama is installed and running.
- Run `ollama list` and check that `lfm3:1.7b` is available.
- Pull the model again with `ollama pull lfm3:1.7b` if needed.
- Check that the `MODEL` value in the Python file matches the installed model name.

</details>

<details>
<summary>Python says a module is missing</summary>

Install the dependencies again:

```bash
python -m pip install --upgrade ollama pyautogui pygetwindow pynput
```

If you use a virtual environment, activate it before installing packages and running Destiny.

</details>

<details>
<summary>An application does not launch</summary>

- Check that the application is installed.
- Try its executable name or a name Windows Search recognizes.
- Check whether the app has a different executable or URI on your system.

</details>

<details>
<summary>A window cannot be found</summary>

Window actions search visible windows for a title containing the supplied text. Try a shorter, distinctive part of the window title and make sure the window is visible.

</details>

<details>
<summary>The model returns invalid JSON</summary>

Destiny expects the model to return a JSON object with an `actions` array. Try a shorter, more direct request, verify the model is available, or switch to a model that follows structured-output instructions reliably.

</details>

## 🗺️ Roadmap

Ideas for future improvements:

- [ ] Add a confirmation step before executing potentially destructive actions.
- [ ] Add action-plan previews and an execution history.
- [ ] Add configurable keyboard shortcuts and app aliases.
- [ ] Add stronger JSON schema validation.
- [ ] Add a dedicated configuration file.
- [ ] Add automated tests for action parsing and execution.
- [ ] Add clearer status messages and recovery options.

## 🤝 Contributing

Suggestions, bug reports, and pull requests are welcome!

1. Fork the repository.
2. Create a branch for your change.
3. Make your changes and test them on Windows.
4. Open a pull request with a clear description of what changed.

Please keep changes focused and document any new dependencies or supported actions.

## 📄 License

This project is licensed under the **MIT License**. You are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, subject to the conditions in the [LICENSE](LICENSE) file.

---

<div align="center">

### Made with Python, curiosity, and a little bit of magic 🌙

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ffd6e7,50:d9d4ff,100:bfe9ff&height=110&section=footer" width="100%" alt="Pastel footer" />

**[im-aswajith](https://github.com/im-aswajith) · [destiny](https://github.com/im-aswajith/destiny)**

<sub>thanks for stopping by — have a lovely day! ✿</sub>

</div>

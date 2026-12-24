<div align="center">

# ⚡ Destiny

### Offline Windows Desktop Agent — Powered by Local LLMs

**Natural language → real mouse, keyboard, windows & files.**  
No cloud. No telemetry. Full control on your machine.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Ollama](https://img.shields.io/badge/LLM-Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Experimental-orange?style=for-the-badge)](https://github.com/im-aswajith/Destiny)

[![GitHub](https://img.shields.io/badge/GitHub-im--aswajith%2FDestiny-181717?style=for-the-badge&logo=github)](https://github.com/im-aswajith/Destiny.git)

<br>

```text
  ██████╗ ███████╗███████╗████████╗██╗███╗   ██╗██╗   ██╗
  ██╔══██╗██╔════╝██╔════╝╚══██╔══╝██║████╗  ██║╚██╗ ██╔╝
  ██║  ██║█████╗  ███████╗   ██║   ██║██╔██╗ ██║ ╚████╔╝ 
  ██║  ██║██╔══╝  ╚════██║   ██║   ██║██║╚██╗██║  ╚██╔╝  
  ██████╔╝███████╗███████║   ██║   ██║██║ ╚████║   ██║   
  ╚═════╝ ╚══════╝╚══════╝   ╚═╝   ╚═╝╚═╝  ╚═══╝   ╚═╝   
```

**Speak. Plan. Execute.**

</div>

---

## ✨ What is Destiny?

**Destiny** is an **offline-first Windows desktop agent**. You type ordinary English (or Chinese) instructions; a local language model plans a sequence of actions; the agent drives the real desktop — launching apps, focusing windows, typing text, saving files, opening Settings pages, fixing grammar in the current document, taking screenshots, and more.

Everything runs on **your PC**. No API keys. No cloud inference required for the control loop (only a local Ollama model).

---

## 🏗 Architecture

<p align="center">
  <img src="Extra/architecture.png" alt="Destiny Architecture" width="85%" />
</p>

<p align="center"><em>High-level flow: User → Planner (Ollama) → Action Executor → Windows Desktop</em></p>

| Layer | Responsibility |
|--------|----------------|
| **main.py** | Interactive loop, runtime commands (`:think`, `:state`, `:help`) |
| **config.py** | Model name, URIs, app aliases, safety flags — **the only file you should edit** |
| **ai/** | System prompt, JSON extraction, plan corrections (settings / screenshots / ai_fix) |
| **automation/** | Mouse, keyboard, windows, launches, files, clipboard, action runner |
| **features/** | AI text/code editor for the active window, screenshot capture |

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| 🗣 **Natural language** | “Open Notepad and write a short note on quantum computing” |
| 🪟 **Window control** | Launch, focus, minimize, maximize, move, resize, close |
| ⌨️ **Keyboard & mouse** | Type, hotkeys, click, drag, scroll |
| 📁 **Files** | Search, create, write, Save-As with conflict prompt |
| ⚙️ **Windows Settings** | Direct `ms-settings:` URIs (Privacy, Bluetooth, Update, …) — no fragile Ctrl+F |
| 📸 **Screenshots** | Full-screen capture to Desktop / Documents / custom path |
| ✍️ **AI fix** | Grammar, code, professional tone, concise/expand on the **current window** |
| 📋 **Clipboard** | Reliable Unicode get/set via PowerShell |
| 🛡️ **Safe shell** | Dangerous PowerShell patterns blocked by default |
| 🧠 **Local LLM** | Ollama only — works offline once the model is pulled |

---

## ⚠️ Disclaimer & Warning

> **READ THIS BEFORE USING DESTINY**

- Destiny **controls your real mouse, keyboard, and applications**. It can type, click, open programs, and modify files on your machine.
- The authors and contributors are **not responsible** for any data loss, system damage, unintended actions, security incidents, or any other consequences arising from the use of this software.
- Use it **at your own risk**. Prefer a test account or a VM while learning.
- Never run untrusted natural-language commands that could delete data, change system settings you do not understand, or expose credentials.
- This project is **experimental**. Behavior depends on the local model quality, window titles, and your Windows configuration.
- By using Destiny you agree that you alone are responsible for the outcomes of the actions it performs.

**Permission policy for contributors / users**

- ✅ You **may** edit **`config.py`** (model name, paths, aliases, safety flags).
- ❌ Do **not** modify core modules (`main.py`, `ai/`, `automation/`, `features/`) unless you are intentionally forking and maintaining your own version. Changing those files can break planning, safety checks, and execution.

---

## 📋 Requirements

| Item | Notes |
|------|--------|
| **OS** | Windows 10 / 11 |
| **Python** | 3.10 or newer |
| **Ollama** | Local LLM runtime |
| **Model** | Default: `lfm3:1.7b` (change in `config.py`) |
| **Packages** | See `requirements.txt` |

---

## 🛠 Installation (Windows) — Step by step

### 1. Install Python

1. Download the latest **Windows installer** from [python.org](https://www.python.org/downloads/).
2. Run the installer.
3. **Check** “Add python.exe to PATH”.
4. Finish installation, then open a new **Command Prompt** or **PowerShell** and verify:

```powershell
python --version
pip --version
```

### 2. Install Ollama

1. Go to [https://ollama.com/download](https://ollama.com/download) and download **Ollama for Windows**.
2. Install and start Ollama (it runs in the system tray).
3. Open a terminal and pull the model used by Destiny (default):

```powershell
ollama pull lfm3:1.7b
```

> If you prefer another model, pull it and set `MODEL = "your-model:tag"` in **`config.py` only**.

Verify:

```powershell
ollama list
ollama run lfm3:1.7b "Say hello in one sentence."
```

### 3. Get Destiny

```powershell
git clone https://github.com/im-aswajith/Destiny.git
cd Destiny
```

Or download the ZIP from GitHub and extract it, then open a terminal in the project folder.

### 4. Create a virtual environment (recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks scripts:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 5. Install Python dependencies

```powershell
pip install -r requirements.txt
```

Dependencies include: `ollama`, `pyautogui`, `pygetwindow`, `pynput`, `Pillow`.

### 6. (Optional) Tune settings — **config.py only**

Open **`config.py`** and adjust if needed:

- `MODEL` — Ollama model name  
- `THINKING_ENABLED` — default thinking toggle  
- `SAFE_SHELL` — keep `True` unless you know what you are doing  
- App aliases / UWP URI map only if you need custom apps or Settings pages  

Do **not** edit `main.py` or other package files for normal use.

### 7. Run Destiny

```powershell
python main.py
```

You should see a banner and the prompt:

```text
agent>
```

Type natural language commands. Use `exit` or `quit` to stop.  
Runtime helpers: `:help`, `:state`, `:think on`, `:think off`.

---

## 🧪 Quick test examples

Try these one by one after `python main.py`. Watch the console for the planned actions.

### Basic app + typing

```text
open notepad and write a short note on what is quantum computing
```

### Settings (direct page, not generic “settings”)

```text
open settings and go to privacy
```

```text
open the bluetooth page in settings
```

```text
open settings and go to windows update
```

### Screenshot

```text
take a screenshot and save it to Desktop
```

### File search

```text
find if there is any file called teslajordan.png in my system
```

### Save-As flow

```text
open notepad, write a short explanation of quantum computing, save as quantum.txt on Desktop
```

### AI fix (have a text window open first)

1. Open Notepad, paste some text with typos.  
2. Then:

```text
fix the grammar mistake in the notepad
```

Or for code in VS Code:

```text
fix the code error in vscode
```

### Read current content

```text
read what is in the notepad
```

### Runtime commands

```text
:state
:think on
:help
```

If actions run and windows/files behave as expected, Destiny is working on your machine.

---

## 📁 Project layout

```text
Destiny/
├── main.py                 # Entry point & conversation loop
├── config.py               # ★ Edit this for model & settings
├── requirements.txt
├── LICENSE
├── README.md
├── Extra/
│   └── architecture.png    # Architecture diagram
├── ai/
│   ├── planner.py          # Ollama planning
│   ├── prompts.py          # System prompt & few-shots
│   ├── json_parser.py
│   └── corrections.py      # Plan post-processing
├── automation/
│   ├── mouse_keyboard.py
│   ├── windows.py
│   ├── applications.py
│   ├── files.py
│   ├── clipboard.py
│   └── executor.py
└── features/
    ├── ai_editor.py
    └── screenshots.py
```

---

## 🔒 Safety notes

- `SAFE_SHELL = True` blocks known destructive PowerShell patterns.  
- `ai_fix` refuses to paste into windows that look like terminals.  
- Always review the printed action list when learning.  
- Keep important work closed or saved before experimental commands.

---

## 🤝 Contributing

Issues and PRs are welcome on [GitHub](https://github.com/im-aswajith/Destiny).

- Prefer changes limited to **`config.py`** or documentation unless you are improving core reliability with tests.  
- Do not commit API keys or personal paths.

---

## 📄 License

This project is released under the **MIT License**. See the [LICENSE](LICENSE) file for the full text.

---

## 👤 Author

**im-aswajith**  
Repository: [https://github.com/im-aswajith/Destiny.git](https://github.com/im-aswajith/Destiny.git)

---

<div align="center">

**Use wisely. Stay offline. Own your desktop.**

<br>

Made for local-first automation on Windows.

</div>

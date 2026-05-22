# ✦ ORACLE — AI Intelligence Terminal

> **A luxury AI chatbot desktop application**  


---

## Preview

```
╔══════════════════════════════════════════════════════╗
║          ORACLE — AI Intelligence Terminal           ║
║       Obsidian Gold Theme  ·  4 Luxury Tabs          ║
╚══════════════════════════════════════════════════════╝
```

---

## Features

- **Luxury GUI** — Obsidian & Gold dark theme with animated title, live clock, and status bar
- **4 Tabs** — Chat, History, Settings, About
- **Hebrew / English bilingual** — RTL support for Hebrew with auto-detection and manual toggle
- **Markdown stripper** — Clean plain-text responses with no `#`, `**`, or backtick clutter
- **Session history** — View and export full conversation history as JSON
- **Configurable** — Temperature slider, max tokens, system prompt, model selector

---


---

## Installation

### Option 1 — Quick (Kali / Debian)

```bash
pip install anthropic python-bidi --break-system-packages
python luxury_chatbot.py
```

### Option 2 — Virtual Environment (recommended)

```bash
python3 -m venv oracle_env
source oracle_env/bin/activate
pip install anthropic python-bidi
python luxury_chatbot.py
```

### Option 3 — Environment Variable

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
python luxury_chatbot.py
```

---

## Usage

1. Launch the app with `python luxury_chatbot.py`
2. Go to the **Settings** tab
3. Paste your Anthropic API key
4. Select a model and click **Save Settings**
5. Return to **Chat** and start asking

---

## Tabs Overview

| Tab | Description |
|-----|-------------|
| 💬 Chat | Main conversation interface with Oracle |
| 📜 History | Full session log with JSON export |
| ⚙ Settings | API key, model, temperature, system prompt |
| ✦ About | App info |

---

## Language Support

Use the buttons at the bottom of the Chat tab:

| Button | Behavior |
|--------|----------|
| `AUTO` | Auto-detects Hebrew or English |
| `EN` | Forces English responses |
| `עב` | Forces Hebrew responses with RTL display |

For best Hebrew rendering, install `python-bidi`:

```bash
pip install python-bidi --break-system-packages
```

---

## Models

| Model | Use Case |
|-------|----------|
| `claude-sonnet-4-6` | Default — fast and smart |
| `claude-opus-4-6` | Most capable, best for complex analysis |
| `claude-haiku-4-5` | Fastest and cheapest |

---

## Cybersecurity System Prompt

Oracle comes pre-loaded with a cybersecurity-focused system prompt covering:

- SOC operations & alert triage
- Malware static/dynamic analysis
- Network forensics & PCAP analysis
- Penetration testing methodology
- MITRE ATT&CK framework mapping
- CTF challenge solving

You can edit or replace the system prompt in the **Settings** tab at any time.

---

## Project Structure

```
oracle/
├── luxury_chatbot.py    # Main application
└── README.md            # This file
```

---

## Example Questions

```
what is a SOC analyst?
explain MITRE ATT&CK T1059
how do I analyze a PE file for malware?
write a Python script to extract IOCs from a PCAP
what is lateral movement in pentesting?
explain the kill chain model
```

---

## Built By

**Itay Bechor**  

---

## License

MIT License — free to use, modify, and distribute.

---


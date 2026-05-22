"""
╔══════════════════════════════════════════════════════╗
║          ORACLE — Luxury AI Chatbot GUI              ║
║       Powered by Claude (Anthropic API)              ║
╚══════════════════════════════════════════════════════╝

Requirements:
    pip install anthropic tkinter

Usage:
    python luxury_chatbot.py
    Enter your Anthropic API key in Settings tab.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, font as tkfont
import threading
import datetime
import json
import os
import sys

try:
    import anthropic
except ImportError:
    print("Please install the anthropic package: pip install anthropic")
    sys.exit(1)

try:
    from bidi.algorithm import get_display
    BIDI_AVAILABLE = True
except ImportError:
    BIDI_AVAILABLE = False

def fix_rtl(text):
    """Fix Hebrew/Arabic RTL text for tkinter display."""
    if not BIDI_AVAILABLE:
        # fallback: reverse each line
        lines = text.split("\n")
        result = []
        for line in lines:
            hebrew_chars = sum(1 for c in line if "\u0590" <= c <= "\u05FF" or "\uFB1D" <= c <= "\uFB4F")
            if hebrew_chars > len(line) * 0.3:
                result.append(line[::-1])
            else:
                result.append(line)
        return "\n".join(result)
    return get_display(text)

def is_hebrew(text):
    """Check if text contains significant Hebrew content."""
    hebrew = sum(1 for c in text if "\u0590" <= c <= "\u05FF" or "\uFB1D" <= c <= "\uFB4F")
    return hebrew > len(text) * 0.2


# ─────────────────────────────────────────────
#  THEME CONSTANTS  —  Obsidian Gold Luxury
# ─────────────────────────────────────────────
BG_DEEP        = "#0A0A0F"      # near-black background
BG_PANEL       = "#10101A"      # panel backgrounds
BG_CARD        = "#14141F"      # card / message bubbles
BG_SURFACE     = "#1A1A2A"      # input / elevated surfaces
GOLD           = "#C9A84C"      # primary gold accent
GOLD_BRIGHT    = "#F0C040"      # bright gold highlight
GOLD_DIM       = "#6B5420"      # dimmed gold
SILVER         = "#A0A0B8"      # secondary text
WHITE          = "#EEEEF8"      # primary text
WHITE_DIM      = "#6A6A80"      # placeholder / muted
USER_BG        = "#1A2035"      # user message bg
AI_BG          = "#12120F"      # AI message bg
DIVIDER        = "#222232"      # separator lines
RED_SOFT       = "#C04060"      # error color
GREEN_SOFT     = "#40C08A"      # success/status

FONT_TITLE     = ("Georgia", 18, "bold")
FONT_SUBTITLE  = ("Georgia", 11, "italic")
FONT_TAB       = ("Georgia", 10, "bold")
FONT_BODY      = ("Consolas", 11)
FONT_BODY_SM   = ("Consolas", 10)
FONT_LABEL     = ("Georgia", 10)
FONT_BUTTON    = ("Georgia", 10, "bold")
FONT_MONO      = ("Consolas", 10)
FONT_SMALL     = ("Consolas", 9)


class OracleApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ORACLE  ✦  AI Intelligence Terminal")
        self.geometry("1000x720")
        self.minsize(780, 560)
        self.configure(bg=BG_DEEP)

        self.lang_var   = tk.StringVar(value="auto")
        self.api_key     = tk.StringVar(value=os.environ.get("ANTHROPIC_API_KEY", ""))
        self.model_var   = tk.StringVar(value="claude-sonnet-4-6")
        self.temp_var    = tk.DoubleVar(value=0.7)
        self.max_tok_var = tk.IntVar(value=2048)
        self.system_var  = tk.StringVar(
            value=(
                "You are Oracle, an elite cybersecurity AI assistant with deep expertise "
                "in offensive and defensive security, SOC operations, malware analysis, "
                "network forensics, penetration testing, MITRE ATT&CK, and CTF challenges.\n\n"
                "FORMATTING RULES - follow strictly:\n"
                "- Never use markdown: no #, ##, **, __, *, or backtick fences.\n"
                "- Write clean plain text only.\n"
                "- Use numbered lists (1. 2. 3.) for steps or multiple points.\n"
                "- Use plain ASCII tables with dashes and pipes when comparing data.\n"
                "- Separate sections with a blank line.\n"
                "- Be thorough, detailed, and technically precise.\n"
                "- Always explain the WHY behind concepts, not just the WHAT."
            )
        )
        self.conversation_history = []
        self.session_start = datetime.datetime.now()
        self.message_count = 0
        self._is_typing = False

        self._build_ui()
        self._animate_title(0)

    # ── UI BUILD ──────────────────────────────
    def _build_ui(self):
        # ── Header bar ──
        header = tk.Frame(self, bg=BG_DEEP, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Canvas(header, width=2, height=40, bg=GOLD, highlightthickness=0,
                  bd=0).place(x=28, y=12)

        self.title_lbl = tk.Label(
            header, text="  ORACLE", font=("Georgia", 20, "bold"),
            fg=GOLD, bg=BG_DEEP
        )
        self.title_lbl.place(x=36, y=12)

        tk.Label(
            header, text="AI Intelligence Terminal",
            font=("Georgia", 9, "italic"), fg=WHITE_DIM, bg=BG_DEEP
        ).place(x=42, y=40)

        # live clock
        self.clock_lbl = tk.Label(header, text="", font=FONT_MONO,
                                   fg=GOLD_DIM, bg=BG_DEEP)
        self.clock_lbl.place(relx=1.0, x=-18, y=22, anchor="ne")
        self._tick_clock()

        # status dot
        self.status_canvas = tk.Canvas(header, width=10, height=10,
                                        bg=BG_DEEP, highlightthickness=0)
        self.status_canvas.place(relx=1.0, x=-18, y=44, anchor="ne")
        self.status_dot = self.status_canvas.create_oval(1, 1, 9, 9, fill=GREEN_SOFT, outline="")

        # thin gold separator
        sep = tk.Frame(self, bg=GOLD, height=1)
        sep.pack(fill="x")

        # ── Custom tab bar ──
        self.tab_frame = tk.Frame(self, bg=BG_PANEL, height=44)
        self.tab_frame.pack(fill="x")
        self.tab_frame.pack_propagate(False)

        # Content area
        self.content_frame = tk.Frame(self, bg=BG_DEEP)
        self.content_frame.pack(fill="both", expand=True)

        # Build pages
        self.pages = {}
        self._build_chat_page()
        self._build_history_page()
        self._build_settings_page()
        self._build_about_page()

        # Build tabs after pages exist
        self.tab_buttons = {}
        tabs = [
            ("💬  Chat",     "chat"),
            ("📜  History",  "history"),
            ("⚙  Settings", "settings"),
            ("✦  About",    "about"),
        ]
        for label, key in tabs:
            btn = tk.Label(
                self.tab_frame, text=label, font=FONT_TAB,
                fg=WHITE_DIM, bg=BG_PANEL,
                padx=22, pady=12, cursor="hand2"
            )
            btn.pack(side="left")
            btn.bind("<Button-1>", lambda e, k=key: self._switch_tab(k))
            btn.bind("<Enter>",    lambda e, b=btn: b.configure(fg=GOLD))
            btn.bind("<Leave>",    lambda e, b=btn, k=key: b.configure(
                fg=GOLD if self._active_tab == k else WHITE_DIM))
            self.tab_buttons[key] = btn

        # bottom status bar
        status_bar = tk.Frame(self, bg=BG_PANEL, height=26)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        tk.Frame(status_bar, bg=GOLD, width=1).pack(side="left")
        self.status_lbl = tk.Label(
            status_bar, text="  Ready — awaiting your query",
            font=FONT_SMALL, fg=WHITE_DIM, bg=BG_PANEL, anchor="w"
        )
        self.status_lbl.pack(side="left", fill="x")
        self.token_lbl = tk.Label(
            status_bar, text="Messages: 0  ", font=FONT_SMALL,
            fg=GOLD_DIM, bg=BG_PANEL
        )
        self.token_lbl.pack(side="right")

        self._active_tab = None
        self._switch_tab("chat")

    # ── PAGES ─────────────────────────────────
    def _build_chat_page(self):
        page = tk.Frame(self.content_frame, bg=BG_DEEP)
        self.pages["chat"] = page

        # ── Pack bottom widgets FIRST so they anchor correctly ──
        # Bottom bar: clear + language toggle
        bottom_bar = tk.Frame(page, bg=BG_DEEP)
        bottom_bar.pack(side="bottom", fill="x", padx=18, pady=(0, 4))

        clear_btn = tk.Label(
            bottom_bar, text="✦ Clear Conversation", font=FONT_SMALL,
            fg=GOLD_DIM, bg=BG_DEEP, cursor="hand2"
        )
        clear_btn.pack(side="left")
        clear_btn.bind("<Button-1>", self._clear_chat)
        clear_btn.bind("<Enter>", lambda e: clear_btn.configure(fg=GOLD))
        clear_btn.bind("<Leave>", lambda e: clear_btn.configure(fg=GOLD_DIM))

        # Language buttons
        lang_frame = tk.Frame(bottom_bar, bg=BG_DEEP)
        lang_frame.pack(side="right")
        tk.Label(lang_frame, text="שפה:", font=FONT_SMALL, fg=WHITE_DIM, bg=BG_DEEP).pack(side="left", padx=(0,6))
        for code_l, label in [("auto","AUTO"),("en","EN"),("he","עב")]:
            btn = tk.Label(lang_frame, text=label, font=FONT_SMALL,
                           fg=GOLD if code_l=="auto" else WHITE_DIM,
                           bg=BG_SURFACE, padx=8, pady=2, cursor="hand2")
            btn.pack(side="left", padx=2)
            btn.bind("<Button-1>", lambda e, c=code_l, b=btn: self._set_lang(c, lang_frame))
            btn.bind("<Enter>", lambda e, b=btn: b.configure(fg=GOLD_BRIGHT))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(fg=GOLD if self.lang_var.get()==b.cget("text") else WHITE_DIM))

        # input area
        input_row = tk.Frame(page, bg=BG_DEEP)
        input_row.pack(side="bottom", fill="x", padx=18, pady=(0, 6))

        input_border = tk.Frame(input_row, bg=GOLD, bd=0)
        input_border.pack(side="left", fill="both", expand=True, padx=(0, 8))

        input_inner = tk.Frame(input_border, bg=BG_SURFACE, bd=0)
        input_inner.pack(fill="both", expand=True, padx=1, pady=1)

        self.input_box = tk.Text(
            input_inner, height=3,
            bg=BG_SURFACE, fg=WHITE,
            font=FONT_BODY,
            relief="flat", bd=0,
            insertbackground=GOLD,
            selectbackground=GOLD_DIM,
            wrap="word",
            padx=12, pady=8
        )
        self.input_box.pack(fill="both", expand=True)
        self.input_box.bind("<Return>",      self._on_enter)
        self.input_box.bind("<Shift-Return>", lambda e: None)
        self.input_box.bind("<KeyPress>",    self._on_keypress)
        self.input_box.bind("<KeyRelease>",  self._detect_input_lang)
        self._set_placeholder()

        # Send button
        send_btn = tk.Frame(input_row, bg=GOLD, cursor="hand2")
        send_btn.pack(side="left")
        self.send_inner = tk.Label(
            send_btn, text="  SEND\n   ▶",
            font=("Georgia", 10, "bold"),
            fg=BG_DEEP, bg=GOLD,
            padx=14, pady=6, cursor="hand2"
        )
        self.send_inner.pack(padx=1, pady=1)
        send_btn.bind("<Button-1>",        self._send_message)
        self.send_inner.bind("<Button-1>", self._send_message)
        send_btn.bind("<Enter>",  lambda e: self.send_inner.configure(bg=GOLD_BRIGHT))
        send_btn.bind("<Leave>",  lambda e: self.send_inner.configure(bg=GOLD))

        # ── chat display fills the rest ──
        chat_outer = tk.Frame(page, bg=DIVIDER, bd=0)
        chat_outer.pack(fill="both", expand=True, padx=18, pady=(14, 6))

        self.chat_display = scrolledtext.ScrolledText(
            chat_outer,
            bg=BG_CARD, fg=WHITE,
            font=FONT_BODY,
            relief="flat", bd=0,
            wrap="word",
            state="disabled",
            selectbackground=GOLD_DIM,
            insertbackground=GOLD,
            padx=16, pady=12,
            spacing1=4, spacing3=4
        )
        self.chat_display.pack(fill="both", expand=True, padx=1, pady=1)

        # Style tags
        self.chat_display.tag_configure(
            "user_label", foreground=GOLD, font=("Georgia", 9, "bold"))
        self.chat_display.tag_configure(
            "user_msg", foreground=WHITE, font=FONT_BODY,
            lmargin1=24, lmargin2=24)
        self.chat_display.tag_configure(
            "ai_label", foreground=GREEN_SOFT, font=("Georgia", 9, "bold"))
        self.chat_display.tag_configure(
            "ai_msg", foreground="#FFFFFF", font=("Consolas", 11, "bold"),
            lmargin1=24, lmargin2=24)
        self.chat_display.tag_configure(
            "ai_msg_rtl", foreground="#FFFFFF", font=("Consolas", 11, "bold"),
            lmargin1=24, lmargin2=24, justify="right")
        self.chat_display.tag_configure(
            "time_tag", foreground=WHITE_DIM, font=("Consolas", 8))
        self.chat_display.tag_configure(
            "separator", foreground=DIVIDER)
        self.chat_display.tag_configure(
            "typing", foreground=GOLD_DIM, font=("Georgia", 10, "italic"))
        self.chat_display.tag_configure(
            "error_msg", foreground=RED_SOFT, font=FONT_BODY_SM,
            lmargin1=24, lmargin2=24)
        self.chat_display.tag_configure(
            "welcome", foreground=GOLD, font=("Georgia", 12, "italic"),
            justify="center")

        # welcome
        self._append_chat("welcome",
            "\n✦  Welcome to Oracle  ✦\n"
            "Your question is my purpose.\n\n")



    def _build_history_page(self):
        page = tk.Frame(self.content_frame, bg=BG_DEEP)
        self.pages["history"] = page

        tk.Label(page, text="Session History",
                 font=("Georgia", 15, "bold"), fg=GOLD, bg=BG_DEEP
                 ).pack(pady=(18, 4))
        tk.Label(page,
                 text="A record of your session's inquiries",
                 font=("Georgia", 10, "italic"), fg=WHITE_DIM, bg=BG_DEEP
                 ).pack(pady=(0, 12))

        frame = tk.Frame(page, bg=DIVIDER)
        frame.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        self.history_box = scrolledtext.ScrolledText(
            frame, bg=BG_CARD, fg=WHITE,
            font=FONT_BODY_SM, relief="flat", bd=0,
            state="disabled", wrap="word",
            padx=14, pady=10, spacing1=3
        )
        self.history_box.pack(fill="both", expand=True, padx=1, pady=1)
        self.history_box.tag_configure("role_user", foreground=GOLD,
                                        font=("Georgia", 9, "bold"))
        self.history_box.tag_configure("role_ai",   foreground=GREEN_SOFT,
                                        font=("Georgia", 9, "bold"))
        self.history_box.tag_configure("content",   foreground=SILVER,
                                        font=FONT_BODY_SM,
                                        lmargin1=18, lmargin2=18)
        self.history_box.tag_configure("sep",       foreground=DIVIDER)

        btn_row = tk.Frame(page, bg=BG_DEEP)
        btn_row.pack(pady=(0, 14))
        self._gold_btn(btn_row, "↻  Refresh",  self._refresh_history).pack(side="left", padx=6)
        self._gold_btn(btn_row, "⬇  Export JSON", self._export_history).pack(side="left", padx=6)

    def _build_settings_page(self):
        page = tk.Frame(self.content_frame, bg=BG_DEEP)
        self.pages["settings"] = page

        tk.Label(page, text="Configuration",
                 font=("Georgia", 15, "bold"), fg=GOLD, bg=BG_DEEP
                 ).pack(pady=(18, 2))
        tk.Label(page, text="Tune Oracle to your preferences",
                 font=("Georgia", 10, "italic"), fg=WHITE_DIM, bg=BG_DEEP
                 ).pack(pady=(0, 16))

        card = tk.Frame(page, bg=BG_CARD, bd=0)
        card.pack(fill="both", expand=True, padx=40, pady=(0, 20))
        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=24, pady=20)

        def row(label):
            f = tk.Frame(inner, bg=BG_CARD)
            f.pack(fill="x", pady=8)
            tk.Label(f, text=label, font=FONT_LABEL,
                     fg=SILVER, bg=BG_CARD, width=18, anchor="w"
                     ).pack(side="left")
            return f

        # API key
        r1 = row("API Key")
        self._styled_entry(r1, textvariable=self.api_key, show="•", width=42).pack(side="left")
        self._small_link(r1, "Show", lambda: None).pack(side="left", padx=8)

        # Model
        r2 = row("Model")
        models = [
            "claude-sonnet-4-6",
            "claude-opus-4-6",
            "claude-haiku-4-5",
        ]
        combo = ttk.Combobox(r2, textvariable=self.model_var,
                             values=models, width=36, state="readonly",
                             font=FONT_MONO)
        combo.pack(side="left")
        self._style_combobox(combo)

        # Temperature
        r3 = row("Temperature")
        temp_lbl = tk.Label(r3, text=f"{self.temp_var.get():.1f}",
                            font=FONT_MONO, fg=GOLD, bg=BG_CARD, width=4)
        temp_lbl.pack(side="right", padx=8)

        def on_temp(v):
            temp_lbl.configure(text=f"{float(v):.1f}")

        scale = tk.Scale(r3, from_=0.0, to=1.0, resolution=0.1,
                         orient="horizontal", variable=self.temp_var,
                         command=on_temp,
                         bg=BG_CARD, fg=GOLD, troughcolor=BG_SURFACE,
                         highlightthickness=0, bd=0,
                         sliderrelief="flat", sliderlength=18, length=300)
        scale.pack(side="left")

        # Max tokens
        r4 = row("Max Tokens")
        self._styled_entry(r4, textvariable=self.max_tok_var, width=10).pack(side="left")

        # System prompt
        r5 = row("System Prompt")
        r5.configure(height=80)
        sys_text = tk.Text(inner, height=4, bg=BG_SURFACE, fg=WHITE,
                            font=FONT_BODY_SM, relief="flat", bd=0,
                            insertbackground=GOLD, wrap="word", padx=10, pady=6)
        sys_text.insert("1.0", self.system_var.get())
        sys_text.pack(fill="x", pady=(0, 8))

        def save_sys(_=None):
            self.system_var.set(sys_text.get("1.0", "end").strip())
        sys_text.bind("<FocusOut>", save_sys)

        tk.Frame(inner, bg=DIVIDER, height=1).pack(fill="x", pady=12)

        btn_row = tk.Frame(inner, bg=BG_CARD)
        btn_row.pack(fill="x")
        self._gold_btn(btn_row, "✓  Save Settings", self._save_settings).pack(side="left")
        self._gold_btn(btn_row, "↺  Reset Defaults", self._reset_settings,
                       outline=True).pack(side="left", padx=12)

    def _build_about_page(self):
        page = tk.Frame(self.content_frame, bg=BG_DEEP)
        self.pages["about"] = page

        canvas = tk.Canvas(page, bg=BG_DEEP, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        def draw(event=None):
            canvas.delete("all")
            w, h = canvas.winfo_width(), canvas.winfo_height()
            cx = w // 2

            # decorative arcs
            canvas.create_arc(cx-180, 60, cx+180, 420, start=0, extent=359,
                               outline=GOLD_DIM, width=1, style="arc")
            canvas.create_arc(cx-120, 100, cx+120, 380, start=0, extent=359,
                               outline=DIVIDER, width=1, style="arc")

            canvas.create_text(cx, 170, text="✦", font=("Georgia", 36),
                                fill=GOLD)
            canvas.create_text(cx, 218, text="ORACLE",
                                font=("Georgia", 28, "bold"), fill=GOLD)
            canvas.create_text(cx, 250, text="AI Intelligence Terminal",
                                font=("Georgia", 11, "italic"), fill=WHITE_DIM)

            canvas.create_line(cx-80, 272, cx+80, 272, fill=GOLD_DIM, width=1)

            lines = [
                ("Powered by",     SILVER,    12, "normal"),
                ("Itay Bechor",    GOLD,      14, "bold"),
                ("",               SILVER,    6,  "normal"),
                ("Crafted with Python & Tkinter", WHITE_DIM, 10, "normal"),
                ("",               SILVER,    4,  "normal"),
                ("Version  1.0.0", WHITE_DIM, 9,  "normal"),
            ]
            y = 295
            for text, color, size, style in lines:
                if not text:
                    y += size
                    continue
                canvas.create_text(cx, y, text=text,
                                   font=("Georgia", size, style),
                                   fill=color)
                y += size + 14

            canvas.create_line(cx-80, y+6, cx+80, y+6, fill=GOLD_DIM, width=1)

        canvas.bind("<Configure>", draw)
        page.after(50, draw)

    # ── HELPERS ───────────────────────────────
    def _styled_entry(self, parent, **kw):
        frame = tk.Frame(parent, bg=GOLD, bd=0)
        entry = tk.Entry(frame, bg=BG_SURFACE, fg=WHITE,
                         insertbackground=GOLD, relief="flat", bd=0,
                         font=FONT_MONO, **kw)
        entry.pack(padx=1, pady=1)
        return frame

    def _small_link(self, parent, text, cmd):
        lbl = tk.Label(parent, text=text, font=FONT_SMALL,
                       fg=GOLD_DIM, bg=BG_CARD, cursor="hand2")
        lbl.bind("<Button-1>", lambda e: cmd())
        lbl.bind("<Enter>", lambda e: lbl.configure(fg=GOLD))
        lbl.bind("<Leave>", lambda e: lbl.configure(fg=GOLD_DIM))
        return lbl

    def _gold_btn(self, parent, text, cmd, outline=False):
        if outline:
            outer = tk.Frame(parent, bg=GOLD_DIM, bd=0)
            inner = tk.Label(outer, text=text, font=FONT_BUTTON,
                             fg=GOLD_DIM, bg=BG_CARD, padx=14, pady=5,
                             cursor="hand2")
        else:
            outer = tk.Frame(parent, bg=GOLD, bd=0)
            inner = tk.Label(outer, text=text, font=FONT_BUTTON,
                             fg=BG_DEEP, bg=GOLD, padx=14, pady=5,
                             cursor="hand2")
        inner.pack(padx=1, pady=1)
        outer.bind("<Button-1>", lambda e: cmd())
        inner.bind("<Button-1>", lambda e: cmd())
        bg_on  = GOLD_BRIGHT if not outline else GOLD_DIM
        bg_off = GOLD        if not outline else BG_CARD
        outer.bind("<Enter>", lambda e: inner.configure(bg=bg_on))
        outer.bind("<Leave>", lambda e: inner.configure(bg=bg_off))
        return outer

    def _style_combobox(self, combo):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TCombobox",
                         fieldbackground=BG_SURFACE, background=BG_SURFACE,
                         foreground=WHITE, selectbackground=GOLD_DIM,
                         arrowcolor=GOLD, borderwidth=0)

    def _switch_tab(self, key):
        for k, page in self.pages.items():
            page.pack_forget()
        self.pages[key].pack(fill="both", expand=True)
        self._active_tab = key
        for k, btn in self.tab_buttons.items():
            if k == key:
                btn.configure(fg=GOLD, bg=BG_DEEP)
                # gold underline indicator
                btn.configure(relief="flat")
            else:
                btn.configure(fg=WHITE_DIM, bg=BG_PANEL, relief="flat")
        if key == "history":
            self._refresh_history()

    def _append_chat(self, tag, text):
        self.chat_display.configure(state="normal")
        self.chat_display.insert("end", text, tag)
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")

    def _set_placeholder(self):
        self.input_box.insert("1.0", "Ask Oracle anything…")
        self.input_box.configure(fg=WHITE_DIM)
        self.input_box.bind("<FocusIn>",  self._clear_placeholder)
        self.input_box.bind("<FocusOut>", self._restore_placeholder)
        self._has_placeholder = True

    def _clear_placeholder(self, _=None):
        if self._has_placeholder:
            self.input_box.delete("1.0", "end")
            self.input_box.configure(fg=WHITE)
            self._has_placeholder = False

    def _restore_placeholder(self, _=None):
        if not self.input_box.get("1.0", "end").strip():
            self.input_box.insert("1.0", "Ask Oracle anything…")
            self.input_box.configure(fg=WHITE_DIM)
            self._has_placeholder = True

    def _on_keypress(self, _=None):
        if self._has_placeholder:
            self._clear_placeholder()

    def _on_enter(self, event):
        if not (event.state & 0x1):   # Shift not held
            self._send_message()
            return "break"

    def _tick_clock(self):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.clock_lbl.configure(text=now)
        self.after(1000, self._tick_clock)

    def _animate_title(self, phase):
        colors = [GOLD, GOLD_BRIGHT, GOLD, GOLD_DIM, GOLD]
        self.title_lbl.configure(fg=colors[phase % len(colors)])
        self.after(900, self._animate_title, phase + 1)

    def _set_status(self, text, color=WHITE_DIM):
        self.status_lbl.configure(text=f"  {text}", fg=color)

    # ── SEND MESSAGE ──────────────────────────
    def _set_lang(self, lang_code, frame):
        self.lang_var.set(lang_code)
        labels = {"auto": "AUTO", "en": "EN", "he": "\u05E2\u05D1"}
        for widget in frame.winfo_children():
            if isinstance(widget, tk.Label) and widget.cget("text") in labels.values():
                widget.configure(fg=GOLD if widget.cget("text") == labels.get(lang_code) else WHITE_DIM)
        lang_names = {"auto": "Auto-detect", "en": "English", "he": "\u05E2\u05D1\u05E8\u05D9\u05EA"}
        self._set_status(f"Language: {lang_names.get(lang_code, lang_code)}", GOLD_DIM)
        if lang_code == "he":
            self.input_box.configure(justify="right")
        else:
            self.input_box.configure(justify="left")

    def _detect_input_lang(self, event=None):
        """Auto-detect Hebrew in input and flip justify."""
        if self.lang_var.get() != "auto":
            return
        content = self.input_box.get("1.0", "end")
        hebrew_count = sum(1 for c in content if "\u0590" <= c <= "\u05FF" or "\uFB1D" <= c <= "\uFB4F")
        if hebrew_count > 0:
            self.input_box.configure(justify="right")
        else:
            self.input_box.configure(justify="left")

    def _send_message(self, _=None):
        if self._is_typing:
            return
        text = self.input_box.get("1.0", "end").strip()
        if not text or text == "Ask Oracle anything…":
            return

        key = self.api_key.get().strip()
        if not key:
            self._append_chat("error_msg",
                "\n⚠  No API key set — please configure one in Settings.\n\n")
            self._set_status("API key required", RED_SOFT)
            return

        # clear input
        self.input_box.delete("1.0", "end")
        self._has_placeholder = False

        # show user message
        ts = datetime.datetime.now().strftime("%H:%M")
        self._append_chat("user_label",  f"\n  You  ")
        self._append_chat("time_tag",    f"[{ts}]\n")
        self._append_chat("user_msg",    f"{text}\n")
        self._append_chat("separator",   "─" * 60 + "\n")

        # show typing indicator
        self._append_chat("typing",      "\n  Oracle is thinking")
        self._typing_pos = self.chat_display.index("end-1c")
        self._is_typing = True
        self._animate_dots(0)
        self._set_status("Oracle is thinking…", GOLD_DIM)

        lang = self.lang_var.get()
        if lang == "he":
            msg = text + "\n\n[IMPORTANT: Reply entirely in Hebrew, right-to-left.]"
        elif lang == "en":
            msg = text + "\n\n[IMPORTANT: Reply entirely in English.]"
        else:
            msg = text
        self.conversation_history.append({"role": "user", "content": msg})
        threading.Thread(target=self._call_api, daemon=True).start()

    def _animate_dots(self, count):
        if not self._is_typing:
            return
        dots = "." * (count % 4)
        self.chat_display.configure(state="normal")
        # replace last line
        end = self.chat_display.index("end-1c lineend")
        start = self.chat_display.index("end-1c linestart")
        self.chat_display.delete(start, end)
        self.chat_display.insert(start, f"  Oracle is thinking{dots}", "typing")
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")
        if self._is_typing:
            self.after(400, self._animate_dots, count + 1)

    def _strip_markdown(self, text):
        import re
        # Remove heading markers: ### ## #
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        # Remove bold/italic: **text** or __text__ or *text* or _text_
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'__(.+?)__',     r'\1', text)
        text = re.sub(r'\*(.+?)\*',     r'\1', text)
        text = re.sub(r'_(.+?)_',       r'\1', text)
        # Remove inline code backticks but keep content
        text = re.sub(r'`{3}[\w]*\n?', '', text)
        text = re.sub(r'`(.+?)`',       r'\1', text)
        # Remove horizontal rules
        text = re.sub(r'^[-*_]{3,}\s*$', '─' * 40, text, flags=re.MULTILINE)
        return text.strip()

    def _call_api(self):
        try:
            client = anthropic.Anthropic(api_key=self.api_key.get().strip())
            response = client.messages.create(
                model=self.model_var.get(),
                max_tokens=self.max_tok_var.get(),
                system=self.system_var.get(),
                messages=self.conversation_history,
                temperature=self.temp_var.get(),
            )
            reply = self._strip_markdown(response.content[0].text)
            self.conversation_history.append({"role": "assistant", "content": reply})
            self.after(0, self._display_reply, reply)
        except Exception as exc:
            self.after(0, self._display_error, str(exc))

    def _display_reply(self, reply):
        self._is_typing = False
        self.message_count += 1
        self.token_lbl.configure(text=f"Messages: {self.message_count}  ")

        # remove typing line
        self.chat_display.configure(state="normal")
        end = self.chat_display.index("end")
        # find and delete typing line
        content = self.chat_display.get("1.0", "end")
        idx = content.rfind("\n  Oracle is thinking")
        if idx != -1:
            line_start = f"1.0 + {idx} chars"
            line_end   = f"1.0 + {idx + 100} chars"
            try:
                self.chat_display.delete(line_start, "end")
            except Exception:
                pass
        self.chat_display.configure(state="disabled")

        ts = datetime.datetime.now().strftime("%H:%M")
        self._append_chat("ai_label",  f"\n  ✦ Oracle  ")
        self._append_chat("time_tag",  f"[{ts}]\n")
        if is_hebrew(reply):
            display_reply = fix_rtl(reply)
            self._append_chat("ai_msg_rtl", f"{display_reply}\n")
        else:
            self._append_chat("ai_msg",    f"{reply}\n")
        self._append_chat("separator", "─" * 60 + "\n\n")

        self._set_status(f"Response received  ·  {len(reply)} chars", GREEN_SOFT)

    def _display_error(self, error):
        self._is_typing = False
        self.chat_display.configure(state="normal")
        # remove typing line
        content = self.chat_display.get("1.0", "end")
        idx = content.rfind("\n  Oracle is thinking")
        if idx != -1:
            try:
                self.chat_display.delete(f"1.0 + {idx} chars", "end")
            except Exception:
                pass
        self.chat_display.configure(state="disabled")

        self._append_chat("ai_label",   "\n  ⚠ Error\n")
        self._append_chat("error_msg",  f"{error}\n\n")
        self._set_status(f"Error: {error[:60]}", RED_SOFT)

    def _clear_chat(self, _=None):
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        self.chat_display.configure(state="disabled")
        self.conversation_history.clear()
        self.message_count = 0
        self.token_lbl.configure(text="Messages: 0  ")
        self._append_chat("welcome",
            "\n✦  Conversation cleared  ✦\n"
            "Begin a new inquiry.\n\n")
        self._set_status("Conversation cleared")

    # ── HISTORY ───────────────────────────────
    def _refresh_history(self, _=None):
        self.history_box.configure(state="normal")
        self.history_box.delete("1.0", "end")
        if not self.conversation_history:
            self.history_box.insert("end", "\nNo messages yet.\n", "content")
        else:
            for i, msg in enumerate(self.conversation_history, 1):
                role  = msg["role"]
                label = "You" if role == "user" else "✦ Oracle"
                tag   = "role_user" if role == "user" else "role_ai"
                self.history_box.insert("end", f"\n[{i}]  {label}\n", tag)
                self.history_box.insert("end", f"{msg['content']}\n\n", "content")
                self.history_box.insert("end", "─" * 60 + "\n", "sep")
        self.history_box.configure(state="disabled")

    def _export_history(self, _=None):
        path = os.path.join(os.path.expanduser("~"),
                            f"oracle_history_{datetime.datetime.now():%Y%m%d_%H%M%S}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"session_start": str(self.session_start),
                       "messages": self.conversation_history}, f, indent=2)
        self._set_status(f"History exported → {path}", GREEN_SOFT)

    # ── SETTINGS ──────────────────────────────
    def _save_settings(self, _=None):
        self._set_status("Settings saved ✓", GREEN_SOFT)

    def _reset_settings(self, _=None):
        self.temp_var.set(0.7)
        self.max_tok_var.set(1024)
        self.system_var.set(
            "You are Oracle, a highly intelligent and eloquent AI assistant. "
            "Answer with precision, depth, and elegance.")
        self._set_status("Settings reset to defaults", GOLD_DIM)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = OracleApp()
    app.mainloop()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""국내 주식 모니터"""

import tkinter as tk
import threading
import time
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

try:
    import requests
    import urllib3
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "-q",
                           "--disable-pip-version-check"])
    import requests
    import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}

# ── 주요 종목 DB (이름 검색 자동완성용) ─────────────────────────────────────
STOCKS_DB: list[tuple[str, str, str]] = [
    # (종목명, 코드, 시장)
    # KOSPI 대형주
    ("삼성전자",       "005930", "KOSPI"), ("SK하이닉스",     "000660", "KOSPI"),
    ("삼성바이오로직스","207940", "KOSPI"), ("현대차",         "005380", "KOSPI"),
    ("기아",           "000270", "KOSPI"), ("LG에너지솔루션", "373220", "KOSPI"),
    ("NAVER",          "035420", "KOSPI"), ("카카오",         "035720", "KOSPI"),
    ("LG화학",         "051910", "KOSPI"), ("셀트리온",       "068270", "KOSPI"),
    ("삼성물산",       "028260", "KOSPI"), ("KB금융",         "105560", "KOSPI"),
    ("신한지주",       "055550", "KOSPI"), ("하나금융지주",   "086790", "KOSPI"),
    ("삼성생명",       "032830", "KOSPI"), ("SK",             "034730", "KOSPI"),
    ("SK텔레콤",       "017670", "KOSPI"), ("LG전자",         "066570", "KOSPI"),
    ("LG",             "003550", "KOSPI"), ("KT&G",           "033780", "KOSPI"),
    ("KT",             "030200", "KOSPI"), ("SK이노베이션",   "096770", "KOSPI"),
    ("S-Oil",          "010950", "KOSPI"), ("삼성에스디에스", "018260", "KOSPI"),
    ("HMM",            "011200", "KOSPI"), ("삼성전기",       "009150", "KOSPI"),
    ("삼성SDI",        "006400", "KOSPI"), ("현대모비스",     "012330", "KOSPI"),
    ("삼성화재",       "000810", "KOSPI"), ("LG유플러스",     "032640", "KOSPI"),
    ("하이브",         "352820", "KOSPI"), ("고려아연",       "010130", "KOSPI"),
    ("현대제철",       "004020", "KOSPI"), ("CJ대한통운",     "000120", "KOSPI"),
    ("삼성증권",       "016360", "KOSPI"), ("기업은행",       "024110", "KOSPI"),
    ("대한항공",       "003490", "KOSPI"), ("한화솔루션",     "009830", "KOSPI"),
    ("SKC",            "011790", "KOSPI"), ("두산에너빌리티", "034020", "KOSPI"),
    ("현대글로비스",   "267250", "KOSPI"), ("오리온",         "271560", "KOSPI"),
    ("한화",           "000880", "KOSPI"), ("CJ",             "001040", "KOSPI"),
    ("한진칼",         "180640", "KOSPI"), ("메리츠금융지주", "138040", "KOSPI"),
    ("POSCO홀딩스",    "005490", "KOSPI"), ("아모레퍼시픽",   "090430", "KOSPI"),
    ("한국전력",       "015760", "KOSPI"), ("효성",           "004800", "KOSPI"),
    ("두산밥캣",       "241560", "KOSPI"), ("HD한국조선해양", "009540", "KOSPI"),
    ("현대중공업",     "329180", "KOSPI"), ("한화에어로스페이스","012450","KOSPI"),
    ("KCC",            "002380", "KOSPI"), ("롯데지주",       "004990", "KOSPI"),
    ("LG이노텍",       "011070", "KOSPI"), ("코스모화학",     "005420", "KOSPI"),
    ("OCI홀딩스",      "010060", "KOSPI"), ("삼성중공업",     "010140", "KOSPI"),
    ("현대건설",       "000720", "KOSPI"), ("GS건설",         "006360", "KOSPI"),
    ("대우건설",       "047040", "KOSPI"), ("롯데쇼핑",       "023530", "KOSPI"),
    ("이마트",         "139480", "KOSPI"), ("BGF리테일",      "282330", "KOSPI"),
    ("한국가스공사",   "036460", "KOSPI"), ("한국항공우주",   "047810", "KOSPI"),
    ("한미약품",       "128940", "KOSPI"), ("유한양행",       "000100", "KOSPI"),
    ("동아에스티",     "170900", "KOSPI"), ("종근당",         "185750", "KOSPI"),
    ("GS",             "078930", "KOSPI"), ("SK바이오팜",     "326030", "KOSPI"),
    ("KG케미칼",       "001390", "KOSPI"), ("NH투자증권",     "005940", "KOSPI"),
    ("미래에셋증권",   "006800", "KOSPI"), ("키움증권",       "039490", "KOSPI"),
    ("크래프톤",       "259960", "KOSPI"), ("카카오뱅크",     "323410", "KOSPI"),
    ("카카오페이",     "377300", "KOSPI"), ("HD현대",         "267270", "KOSPI"),
    # KOSDAQ 주요종목
    ("에코프로비엠",   "247540", "KOSDAQ"), ("에코프로",      "086520", "KOSDAQ"),
    ("알테오젠",       "196170", "KOSDAQ"), ("솔브레인",      "357780", "KOSDAQ"),
    ("HPSP",           "403870", "KOSDAQ"), ("이오테크닉스",  "054140", "KOSDAQ"),
    ("에스엠",         "041510", "KOSDAQ"), ("JYP엔터테인먼트","035900","KOSDAQ"),
    ("와이지엔터테인먼트","122870","KOSDAQ"),("펄어비스",     "263750", "KOSDAQ"),
    ("카카오게임즈",   "293490", "KOSDAQ"), ("엔씨소프트",    "036570", "KOSDAQ"),
    ("넷마블",         "251270", "KOSDAQ"), ("위메이드",      "112040", "KOSDAQ"),
    ("휴젤",           "145020", "KOSDAQ"), ("셀트리온헬스케어","091990","KOSDAQ"),
    ("셀트리온제약",   "068760", "KOSDAQ"), ("엘앤에프",      "066970", "KOSDAQ"),
    ("원익IPS",        "240810", "KOSDAQ"), ("리노공업",      "058470", "KOSDAQ"),
    ("HLB",            "028300", "KOSDAQ"), ("HLB생명과학",   "067630", "KOSDAQ"),
    ("레인보우로보틱스","277810","KOSDAQ"), ("두산로보틱스",  "454910", "KOSDAQ"),
    ("클래시스",       "214150", "KOSDAQ"), ("코스닥150",     "N/A",    "INDEX"),
    ("더존비즈온",     "012510", "KOSDAQ"), ("솔리드에오",    "403870", "KOSDAQ"),
    ("에스티팜",       "237690", "KOSDAQ"), ("보로노이",      "310210", "KOSDAQ"),
    ("삼천당제약",     "000250", "KOSDAQ"), ("오스코텍",      "039200", "KOSDAQ"),
    ("파마리서치",     "214450", "KOSDAQ"), ("메디톡스",      "086900", "KOSDAQ"),
    ("코미팜",         "041560", "KOSDAQ"), ("큐리언트",      "115180", "KOSDAQ"),
    ("나노신소재",     "121600", "KOSDAQ"), ("테스나",        "131970", "KOSDAQ"),
    ("RFHIC",          "218410", "KOSDAQ"), ("ISC",           "095340", "KOSDAQ"),
    ("심텍",           "222800", "KOSDAQ"), ("실리콘투",      "257720", "KOSDAQ"),
    ("에이피알",       "388790", "KOSDAQ"), ("제이엘케이",    "322510", "KOSDAQ"),
]


# ── 테마 정의 ────────────────────────────────────────────────────────────────
THEMES: dict[str, dict] = {
    "dark": {
        "bg_title":  "#07070f", "bg_dark":   "#0d0d1e",
        "bg_header": "#141428", "bg_row0":   "#101022",
        "bg_row1":   "#0d0d1e", "bg_foot":   "#07070f",
        "bg_entry":  "#1c1c38", "bg_rows":   "#0d0d1e",
        "fg_white":  "#dde0f0", "fg_dim":    "#44445a",
        "fg_med":    "#7777a0", "fg_accent": "#e94560",
        "fg_up":     "#ff4040", "fg_down":   "#3399ff",
        "fg_header": "#9090c0", "fg_title":  "#e94560",
    },
    "white": {
        "bg_title":  "#e0e8f0", "bg_dark":   "#f5f7fa",
        "bg_header": "#c8d4e0", "bg_row0":   "#ffffff",
        "bg_row1":   "#eef2f6", "bg_foot":   "#e0e8f0",
        "bg_entry":  "#ffffff", "bg_rows":   "#c8d4e0",
        "fg_white":  "#1e2a38", "fg_dim":    "#99aabb",
        "fg_med":    "#4a6070", "fg_accent": "#c0392b",
        "fg_up":     "#c0392b", "fg_down":   "#1a6bb5",
        "fg_header": "#3a5060", "fg_title":  "#1a3a5a",
    },
    "excel": {
        "bg_title":  "#1e7145", "bg_dark":   "#ffffff",
        "bg_header": "#217346", "bg_row0":   "#ffffff",
        "bg_row1":   "#f2f9f5", "bg_foot":   "#e8f5ed",
        "bg_entry":  "#ffffff", "bg_rows":   "#b8d4c4",
        "fg_white":  "#0d0d0d", "fg_dim":    "#999999",
        "fg_med":    "#333333", "fg_accent": "#107C41",
        "fg_up":     "#C00000", "fg_down":   "#0070C0",
        "fg_header": "#ffffff", "fg_title":  "#ffffff",
    },
    "transparent": {
        "bg_title":  "#00ff00", "bg_dark":   "#00ff00",
        "bg_header": "#00ff00", "bg_row0":   "#00ff00",
        "bg_row1":   "#00ff00", "bg_foot":   "#00ff00",
        "bg_entry":  "#00ff00", "bg_rows":   "#00ff00",
        "fg_white":  "#f5f7ff", "fg_dim":    "#aeb8c8",
        "fg_med":    "#d4dceb", "fg_accent": "#7dc8ff",
        "fg_up":     "#ff6b6b", "fg_down":   "#6bb6ff",
        "fg_header": "#dbe7ff", "fg_title":  "#ffffff",
    },
}

THEME_DEFAULT_ALPHA = {
    "dark": 0.9,
    "white": 0.9,
    "excel": 0.95,
    "transparent": 1.0,
}

TRANSPARENT_KEY = "#00ff00"

C = dict(THEMES["white"])

DEFAULTS = [
    ("SK하이닉스",  "000660"),
    ("삼성전자",    "005930"),
    ("현대차",      "005380"),
]


# ── API 함수 ─────────────────────────────────────────────────────────────────

def fetch_stock(code: str):
    try:
        url = f"https://m.stock.naver.com/api/stock/{code.strip()}/basic"
        r = requests.get(url, headers=_HEADERS, verify=False, timeout=5)
        if r.status_code != 200:
            return None, None
        d = r.json()
        price_str = d.get("closePrice", "")
        ratio_str = d.get("fluctuationsRatio", "")
        if not price_str:
            return None, None
        return price_str, float(ratio_str) if ratio_str else None
    except Exception:
        return None, None


def fetch_stock_name(code: str) -> str:
    """코드로 종목명 조회."""
    try:
        url = f"https://m.stock.naver.com/api/stock/{code.strip()}/basic"
        r = requests.get(url, headers=_HEADERS, verify=False, timeout=5)
        if r.status_code == 200:
            return r.json().get("stockName", "")
    except Exception:
        pass
    return ""


def search_local(query: str) -> list[tuple[str, str, str]]:
    """로컬 DB에서 종목명 검색 (부분 일치)."""
    q = query.strip().upper()
    if not q:
        return []
    results = [
        (name, code, mkt)
        for name, code, mkt in STOCKS_DB
        if q in name.upper() or q in code
    ]
    return results[:10]


# ── 자동완성 팝업 ────────────────────────────────────────────────────────────

class AutocompletePopup:
    def __init__(self, entry: tk.Entry, name_var: tk.StringVar, tick_var: tk.StringVar):
        self.entry    = entry
        self.name_var = name_var
        self.tick_var = tick_var
        self.popup: tk.Toplevel | None = None
        self._after   = None
        self._results: list[tuple[str, str, str]] = []
        self._filling = False  # 선택으로 값 채울 때 검색 억제

        name_var.trace_add("write", self._on_change)

    def _on_change(self, *_):
        if self._filling:
            return
        if self._after:
            self.entry.after_cancel(self._after)
        self._after = self.entry.after(250, self._trigger)

    def _trigger(self):
        q = self.name_var.get().strip()
        if len(q) < 1:
            self._close()
            return
        results = search_local(q)
        self._show(results)

    def _show(self, results: list):
        self._results = results
        if not results:
            self._close()
            return

        self._close()
        self.popup = tk.Toplevel()
        self.popup.overrideredirect(True)
        self.popup.attributes("-topmost", True)
        self.popup.configure(bg=C["bg_header"])

        lb = tk.Listbox(
            self.popup,
            bg=C["bg_entry"], fg=C["fg_white"],
            selectbackground=C["fg_accent"], selectforeground="#ffffff",
            font=("맑은 고딕", 9),
            relief="flat", bd=0,
            highlightthickness=1,
            highlightbackground=C["fg_accent"],
            activestyle="none",
            width=32, height=min(len(results), 8),
        )
        lb.pack(padx=1, pady=1)
        self._lb = lb

        for name, code, mkt in results:
            lb.insert(tk.END, f"  {name}  ({code}) {mkt}")

        self.entry.update_idletasks()
        x = self.entry.winfo_rootx()
        y = self.entry.winfo_rooty() + self.entry.winfo_height() + 1
        self.popup.geometry(f"+{x}+{y}")

        lb.bind("<ButtonRelease-1>", self._on_select)
        lb.bind("<Return>",          self._on_select)
        lb.bind("<Escape>",          lambda _: self._close())
        self.popup.bind("<FocusOut>", self._on_focus_out)
        lb.focus_set()

    def _on_select(self, _=None):
        sel = self._lb.curselection()
        if not sel:
            return
        name, code, _ = self._results[sel[0]]
        self._filling = True
        self.name_var.set(name)
        self.tick_var.set(code)
        self._filling = False
        self._close()

    def _on_focus_out(self, _):
        self.entry.after(120, self._check_focus)

    def _check_focus(self):
        try:
            if self.popup and self.popup.winfo_exists():
                if self.entry.focus_get() not in (self._lb, self.popup):
                    self._close()
        except Exception:
            pass

    def _close(self):
        if self.popup:
            try:
                self.popup.destroy()
            except Exception:
                pass
            self.popup = None


# ── 메인 앱 ──────────────────────────────────────────────────────────────────

class App:
    def __init__(self, root: tk.Tk):
        self.root       = root
        self.interval   = 1
        self.running    = True
        self._cur_theme = "white"
        self._dx = self._dy = 0
        self._ui_scale = 1.0
        self._resize_state = None

        self.rows: list[dict] = []
        self._updaters: list[callable] = []

        root.overrideredirect(True)
        root.configure(bg=C["bg_dark"])
        root.attributes("-alpha", 0.9)
        root.attributes("-topmost", True)
        self._base_tk_scaling = float(root.tk.call("tk", "scaling"))
        self._sync_window_transparency()

        self._build_titlebar()
        self._build_colheader()
        self.root.bind_all("<Button-1>", self._clear_text_focus, add="+")

        self._rows_frame = tk.Frame(self.root, bg=C["bg_rows"])
        self._rows_frame.pack(fill="x")
        self._u(self._rows_frame, bg="bg_rows")

        self._add_btn_frame = self._make_add_btn()

        for name, code in DEFAULTS:
            self._add_row(name, code)

        self._build_footer()
        self._build_resize_handles()
        self._resize()
        self._center()
        threading.Thread(target=self._bg_loop, daemon=True).start()

    # ── 테마 유틸 ────────────────────────────────────────────────────────────

    def _u(self, widget, **kv):
        """위젯을 테마 갱신 대상으로 등록. attr=C_key 형식."""
        def fn():
            try:
                widget.configure(**{a: C[k] for a, k in kv.items()})
            except tk.TclError:
                pass
        self._updaters.append(fn)
        return widget

    def _apply_theme(self, key: str):
        C.update(THEMES[key])
        self._cur_theme = key
        self.root.configure(bg=C["bg_dark"])
        self._sync_window_transparency()
        for fn in self._updaters:
            fn()
        if hasattr(self, "_alpha_var"):
            self._set_alpha(THEME_DEFAULT_ALPHA.get(key, self._alpha_var.get()))투명 모드는 글자만 보이고 모든 부분이 투명해야 되.. 지금은 화이트 모드와 크게 다르지 않아
            오후 12:35
            
            
            
            
        # 엑셀 모드 ↔ 일반 모드 row/header padding 전환
        px = 0 if key == "excel" else 6
        if hasattr(self, "_col_hdr"):
            self._col_hdr.pack_configure(padx=px)
        for row in self.rows:
            row["frame"].pack_configure(padx=px)
        if hasattr(self, "_add_btn_frame"):
            self._add_btn_frame.pack_configure(padx=px)
        self._restripe()
        self._update_action_buttons()
        self._update_theme_btns()

    def _update_theme_btns(self):
        if not hasattr(self, "_theme_btns"):
            return
        for k, btn in self._theme_btns.items():
            active = k == self._cur_theme
            if self._cur_theme == "transparent":
                btn.config(
                    fg=C["fg_accent"] if active else C["fg_dim"],
                    bg=C["bg_foot"],
                    relief="flat",
                    bd=0,
                    highlightthickness=0,
                )
                continue
            btn.config(
                fg=C["fg_accent"] if active else C["fg_dim"],
                bg=C["bg_foot"],
                relief="solid" if active else "flat",
                bd=1 if active else 0,
                highlightbackground=C["fg_accent"] if active else C["bg_foot"],
                highlightthickness=1 if active else 0,
            )

    def _update_action_buttons(self):
        if hasattr(self, "_apply_btn"):
            self._apply_btn.config(
                bg=C["bg_foot"] if self._cur_theme == "transparent" else C["fg_accent"],
                fg=C["fg_accent"] if self._cur_theme == "transparent" else "#ffffff",
                activebackground=C["bg_foot"] if self._cur_theme == "transparent" else C["fg_accent"],
                activeforeground=C["fg_accent"] if self._cur_theme == "transparent" else "#ffffff",
                highlightthickness=0,
                bd=0,
                relief="flat",
            )
        if hasattr(self, "_refresh_btn"):
            self._refresh_btn.config(
                bg=C["bg_header"],
                fg=C["fg_white"],
                activebackground=C["bg_header"],
                activeforeground=C["fg_white"],
                highlightthickness=0,
                bd=0,
                relief="flat",
            )

    def _sync_window_transparency(self):
        try:
            if self._cur_theme == "transparent":
                self.root.wm_attributes("-transparentcolor", TRANSPARENT_KEY)
            else:
                self.root.wm_attributes("-transparentcolor", "")
        except tk.TclError:
            pass

    # ── 레이아웃 ─────────────────────────────────────────────────────────────

    def _build_titlebar(self):
        f = tk.Frame(self.root, bg=C["bg_title"])
        f.pack(fill="x")
        f.bind("<Button-1>",  self._drag_start)
        f.bind("<B1-Motion>", self._drag_move)
        self._u(f, bg="bg_title")

        title_lbl = tk.Label(f, text=" ◆ 모니터",
                             bg=C["bg_title"], fg=C["fg_title"],
                             font=("맑은 고딕", 10, "bold"))
        title_lbl.pack(side="left", padx=8, pady=6)
        self._u(title_lbl, bg="bg_title", fg="fg_title")

        self._time_lbl = tk.Label(f, text="", bg=C["bg_title"], fg=C["fg_dim"],
                                   font=("맑은 고딕", 8))
        self._time_lbl.pack(side="right", padx=8)
        self._u(self._time_lbl, bg="bg_title", fg="fg_dim")

        for txt, cmd in [("✕", self._quit), ("─", self._minimize)]:
            lb = tk.Label(f, text=txt, bg=C["bg_title"], fg=C["fg_dim"],
                          font=("맑은 고딕", 11), cursor="hand2", padx=5)
            lb.pack(side="right", pady=4)
            lb.bind("<Button-1>", lambda _, c=cmd: c())
            lb.bind("<Enter>",    lambda _, l=lb: l.config(fg=C["fg_accent"]))
            lb.bind("<Leave>",    lambda _, l=lb: l.config(fg=C["fg_dim"]))
            self._u(lb, bg="bg_title", fg="fg_dim")

    def _build_colheader(self):
        f = tk.Frame(self.root, bg=C["bg_header"], pady=3)
        f.pack(fill="x", padx=6, pady=(4, 0))
        self._u(f, bg="bg_header")
        self._col_hdr = f
        for txt, w, anc in [("회사명",    14, "w"), ("종목코드",  9, "w"),
                             ("현재가(₩)", 12, "e"), ("등락(%)",   9, "e"),
                             ("",           3, "e")]:
            lb = tk.Label(f, text=txt, width=w, anchor=anc,
                          bg=C["bg_header"], fg=C["fg_header"],
                          font=("맑은 고딕", 8, "bold"))
            lb.pack(side="left", padx=3)
            self._u(lb, bg="bg_header", fg="fg_header")

    def _make_add_btn(self) -> tk.Frame:
        f = tk.Frame(self._rows_frame, bg=C["bg_dark"], pady=2)
        f.pack(fill="x", padx=6)
        self._u(f, bg="bg_dark")
        lb = tk.Label(f, text="＋  종목 추가",
                      bg=C["bg_dark"], fg=C["fg_dim"],
                      font=("맑은 고딕", 8), cursor="hand2")
        lb.pack(side="left", padx=4)
        lb.bind("<Button-1>", lambda _: self._add_row())
        lb.bind("<Enter>",    lambda _: lb.config(fg=C["fg_accent"]))
        lb.bind("<Leave>",    lambda _: lb.config(fg=C["fg_dim"]))
        self._u(lb, bg="bg_dark", fg="fg_dim")
        return f

    def _add_row(self, name: str = "", ticker: str = ""):
        idx = len(self.rows)
        bg  = C["bg_row0"] if idx % 2 == 0 else C["bg_row1"]

        px = 0 if self._cur_theme == "excel" else 6
        f = tk.Frame(self._rows_frame, bg=bg)
        f.pack(fill="x", padx=px, pady=1, before=self._add_btn_frame)

        nv = tk.StringVar(value=name)
        tv = tk.StringVar(value=ticker)

        name_e = tk.Entry(f, textvariable=nv, width=14,
                          bg=C["bg_entry"], fg=C["fg_white"],
                          font=("맑은 고딕", 9),
                          insertbackground=C["fg_white"],
                          relief="flat", highlightthickness=1, bd=0,
                          highlightbackground=C["bg_header"],
                          highlightcolor=C["fg_accent"])
        name_e.pack(side="left", padx=2, pady=4)

        code_e = tk.Entry(f, textvariable=tv, width=9,
                          bg=C["bg_entry"], fg=C["fg_med"],
                          font=("Consolas", 9),
                          insertbackground=C["fg_white"],
                          relief="flat", highlightthickness=1, bd=0,
                          highlightbackground=C["bg_header"],
                          highlightcolor=C["fg_accent"])
        code_e.pack(side="left", padx=2, pady=4)

        pl = tk.Label(f, text="—", width=12, anchor="e",
                      bg=bg, fg=C["fg_dim"], font=("Consolas", 10, "bold"))
        pl.pack(side="left", padx=2)

        cl = tk.Label(f, text="—", width=9, anchor="e",
                      bg=bg, fg=C["fg_dim"], font=("Consolas", 10, "bold"))
        cl.pack(side="left", padx=2)

        row = {"frame": f, "name_var": nv, "tick_var": tv,
               "price_lb": pl, "change_lb": cl,
               "name_e": name_e, "code_e": code_e}

        xl = tk.Label(f, text="✕", bg=bg, fg=C["fg_dim"],
                      font=("맑은 고딕", 8), cursor="hand2", padx=3)
        xl.pack(side="left", padx=(4, 2))
        xl.bind("<Button-1>", lambda _, r=row: self._remove_row(r))
        xl.bind("<Enter>",    lambda _, l=xl: l.config(fg=C["fg_accent"]))
        xl.bind("<Leave>",    lambda _, l=xl: l.config(fg=C["fg_dim"]))
        row["del_btn"] = xl

        # 이름 자동완성 (로컬 DB)
        AutocompletePopup(name_e, nv, tv)
        # 코드 입력 시 이름 자동 조회
        tv.trace_add("write", lambda *_, r=row: self._on_code_change(r))

        self.rows.append(row)
        self._restripe()
        self._resize()

    def _on_code_change(self, row: dict):
        """6자리 코드 입력 완료 시 회사명 자동 조회."""
        code = row["tick_var"].get().strip()
        if len(code) == 6 and code.isdigit() and not row["name_var"].get().strip():
            threading.Thread(target=self._autofill_name, args=(row, code),
                             daemon=True).start()

    def _autofill_name(self, row: dict, code: str):
        name = fetch_stock_name(code)
        if name and row in self.rows and not row["name_var"].get().strip():
            self.root.after(0, lambda: row["name_var"].set(name))

    def _remove_row(self, row: dict):
        if row not in self.rows:
            return
        self.rows.remove(row)
        row["frame"].destroy()
        self._restripe()
        self._resize()

    def _restripe(self):
        is_excel = self._cur_theme == "excel"
        # 엑셀 모드: relief="solid" 셀 테두리, 일반: flat
        e_relief = "solid" if is_excel else "flat"
        e_bd     = 1       if is_excel else 0
        e_ht     = 0       if is_excel else 1
        l_relief = "solid" if is_excel else "flat"
        l_bd     = 1       if is_excel else 0
        border_c = C["fg_med"] if is_excel else C["bg_header"]

        for i, row in enumerate(self.rows):
            bg = C["bg_row0"] if i % 2 == 0 else C["bg_row1"]
            row["frame"].config(bg=bg)
            row["price_lb"].config(bg=bg, relief=l_relief, bd=l_bd)
            row["change_lb"].config(bg=bg, relief=l_relief, bd=l_bd)
            row["del_btn"].config(bg=bg, fg=C["fg_dim"])
            row["name_e"].config(bg=C["bg_entry"], fg=C["fg_white"],
                                 relief=e_relief, bd=e_bd,
                                 highlightthickness=e_ht,
                                 highlightbackground=border_c,
                                 insertbackground=C["fg_white"])
            row["code_e"].config(bg=C["bg_entry"], fg=C["fg_med"],
                                 relief=e_relief, bd=e_bd,
                                 highlightthickness=e_ht,
                                 highlightbackground=border_c,
                                 insertbackground=C["fg_white"])

    def _resize(self):
        self.root.update_idletasks()
        self.root.geometry(
            f"{self.root.winfo_reqwidth()}x{self.root.winfo_reqheight()}"
        )
        self._lift_resize_handles()

    def _build_resize_handles(self):
        self._resize_handles = []
        corners = [
            ("nw", "nw", 0.0, 0.0, "size_nw_se"),
            ("ne", "ne", 1.0, 0.0, "size_ne_sw"),
            ("sw", "sw", 0.0, 1.0, "size_ne_sw"),
            ("se", "se", 1.0, 1.0, "size_nw_se"),
        ]
        for corner, anchor, relx, rely, cursor in corners:
            handle = tk.Frame(
                self.root,
                width=12,
                height=12,
                bg=C["fg_dim"],
                cursor=cursor,
                highlightthickness=0,
                bd=0,
            )
            handle.place(relx=relx, rely=rely, anchor=anchor)
            handle.bind("<Button-1>", lambda e, c=corner: self._resize_start(e, c))
            handle.bind("<B1-Motion>", self._resize_move)
            handle.bind("<ButtonRelease-1>", self._resize_stop)
            self._u(handle, bg="fg_dim")
            self._resize_handles.append(handle)

    def _build_footer(self):
        sep = tk.Frame(self.root, bg=C["fg_dim"], height=1)
        sep.pack(fill="x", padx=6, pady=(4, 0))
        self._u(sep, bg="fg_dim")

        f = tk.Frame(self.root, bg=C["bg_foot"])
        f.pack(fill="x", padx=6, pady=6)
        self._u(f, bg="bg_foot")

        # 행 1: 갱신주기 + 새로고침
        r1 = tk.Frame(f, bg=C["bg_foot"])
        r1.pack(fill="x")
        self._u(r1, bg="bg_foot")

        for lbl_txt, w_pack in [("갱신(초):", "left")]:
            lbl = tk.Label(r1, text=lbl_txt, bg=C["bg_foot"], fg=C["fg_med"],
                           font=("맑은 고딕", 8))
            lbl.pack(side=w_pack)
            self._u(lbl, bg="bg_foot", fg="fg_med")

        self._ivl = tk.StringVar(value="1")
        ivl_e = tk.Entry(r1, textvariable=self._ivl, width=4,
                         bg=C["bg_entry"], fg=C["fg_white"], font=("Consolas", 9),
                         insertbackground=C["fg_white"], relief="flat",
                         highlightthickness=1, highlightbackground=C["bg_header"],
                         bd=0)
        ivl_e.pack(side="left", padx=3)
        self._u(ivl_e, bg="bg_entry", fg="fg_white",
                highlightbackground="bg_header", insertbackground="fg_white")

        btn_apply = tk.Button(r1, text="적용", command=self._apply_ivl,
                              bg=C["fg_accent"], fg="white", font=("맑은 고딕", 8),
                              relief="flat", padx=6, pady=1, bd=0, cursor="hand2",
                              activebackground="#c73050", activeforeground="white")
        btn_apply.pack(side="left", padx=2)
        self._apply_btn = btn_apply

        btn_refr = tk.Button(r1, text="새로고침",
                             command=lambda: threading.Thread(
                                 target=self._refresh, daemon=True).start(),
                             bg=C["bg_header"], fg=C["fg_white"], font=("맑은 고딕", 8),
                             relief="flat", padx=6, pady=1, bd=0, cursor="hand2")
        btn_refr.pack(side="right", padx=2)
        self._refresh_btn = btn_refr
        self._update_action_buttons()

        # 행 2: 투명도
        r2 = tk.Frame(f, bg=C["bg_foot"])
        r2.pack(fill="x", pady=(5, 0))
        self._u(r2, bg="bg_foot")

        lbl_a = tk.Label(r2, text="투명도:", bg=C["bg_foot"], fg=C["fg_med"],
                         font=("맑은 고딕", 8))
        lbl_a.pack(side="left")
        self._u(lbl_a, bg="bg_foot", fg="fg_med")

        self._alpha_var = tk.DoubleVar(value=0.9)
        self._apct = tk.Label(r2, text="90%", width=4,
                               bg=C["bg_foot"], fg=C["fg_med"], font=("맑은 고딕", 8))
        scl = tk.Scale(r2, from_=0.2, to=1.0, resolution=0.05,
                       orient="horizontal", variable=self._alpha_var,
                       length=110, sliderlength=14, bd=0,
                       bg=C["bg_foot"], fg=C["fg_dim"],
                       troughcolor=C["bg_header"],
                       highlightthickness=0, showvalue=False,
                       command=self._on_alpha)
        scl.pack(side="left", padx=3)
        self._u(scl, bg="bg_foot", fg="fg_dim", troughcolor="bg_header")
        self._apct.pack(side="left")
        self._u(self._apct, bg="bg_foot", fg="fg_med")

        # 행 3: 테마 선택
        r3 = tk.Frame(f, bg=C["bg_foot"])
        r3.pack(fill="x", pady=(5, 0))
        self._u(r3, bg="bg_foot")

        lbl_t = tk.Label(r3, text="테마:", bg=C["bg_foot"], fg=C["fg_med"],
                         font=("맑은 고딕", 8))
        lbl_t.pack(side="left")
        self._u(lbl_t, bg="bg_foot", fg="fg_med")

        self._theme_btns: dict[str, tk.Label] = {}
        for key, label in [("dark", "다크"), ("white", "화이트"), ("excel", "엑셀")]:
            btn = tk.Label(r3, text=label, bg=C["bg_foot"], fg=C["fg_dim"],
                           font=("맑은 고딕", 8), cursor="hand2",
                           padx=7, pady=2, relief="flat", bd=0)
            btn.pack(side="left", padx=2)
            btn.bind("<Button-1>", lambda _, k=key: self._apply_theme(k))
            btn.bind("<Enter>",    lambda _, b=btn: b.config(fg=C["fg_accent"]))
            btn.bind("<Leave>",    lambda _, k=key, b=btn: b.config(
                fg=C["fg_accent"] if k == self._cur_theme else C["fg_dim"]))
            self._theme_btns[key] = btn

        btn = tk.Label(r3, text="투명", bg=C["bg_foot"], fg=C["fg_dim"],
                       font=("맑은 고딕", 8), cursor="hand2",
                       padx=7, pady=2, relief="flat", bd=0)
        btn.pack(side="left", padx=2)
        btn.bind("<Button-1>", lambda _, k="transparent": self._apply_theme(k))
        btn.bind("<Enter>",    lambda _, b=btn: b.config(fg=C["fg_accent"]))
        btn.bind("<Leave>",    lambda _, k="transparent", b=btn: b.config(
            fg=C["fg_accent"] if k == self._cur_theme else C["fg_dim"]))
        self._theme_btns["transparent"] = btn

        self._update_theme_btns()

    # ── 드래그 ──────────────────────────────────────────────────────────────

    def _drag_start(self, e):
        self._dx = e.x_root - self.root.winfo_x()
        self._dy = e.y_root - self.root.winfo_y()

    def _drag_move(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def _clear_text_focus(self, e):
        widget = e.widget
        if isinstance(widget, (tk.Entry, tk.Listbox)):
            return
        self.root.after_idle(self.root.focus_set)

    def _resize_start(self, e, corner: str):
        self.root.update_idletasks()
        self._resize_state = {
            "corner": corner,
            "x_root": e.x_root,
            "y_root": e.y_root,
            "width": self.root.winfo_width(),
            "height": self.root.winfo_height(),
            "left": self.root.winfo_x(),
            "top": self.root.winfo_y(),
            "right": self.root.winfo_x() + self.root.winfo_width(),
            "bottom": self.root.winfo_y() + self.root.winfo_height(),
            "scale": self._ui_scale,
        }

    def _resize_move(self, e):
        if not self._resize_state:
            return

        state = self._resize_state
        dx = e.x_root - state["x_root"]
        dy = e.y_root - state["y_root"]

        width_factor = (
            (state["width"] + dx) / state["width"]
            if state["corner"] in ("ne", "se")
            else (state["width"] - dx) / state["width"]
        )
        height_factor = (
            (state["height"] + dy) / state["height"]
            if state["corner"] in ("sw", "se")
            else (state["height"] - dy) / state["height"]
        )

        factor = width_factor if abs(width_factor - 1.0) >= abs(height_factor - 1.0) else height_factor
        self._apply_ui_scale(state["scale"] * factor)

        self.root.update_idletasks()
        new_w = self.root.winfo_width()
        new_h = self.root.winfo_height()
        new_x = state["left"]
        new_y = state["top"]

        if state["corner"] in ("nw", "sw"):
            new_x = state["right"] - new_w
        if state["corner"] in ("nw", "ne"):
            new_y = state["bottom"] - new_h

        self.root.geometry(f"+{new_x}+{new_y}")
        self._lift_resize_handles()

    def _resize_stop(self, _=None):
        self._resize_state = None

    def _apply_ui_scale(self, scale: float):
        scale = max(0.75, min(scale, 3.0))
        if abs(scale - self._ui_scale) < 0.01:
            return
        self._ui_scale = scale
        self.root.tk.call("tk", "scaling", self._base_tk_scaling * scale)
        self._resize()

    def _lift_resize_handles(self):
        if not hasattr(self, "_resize_handles"):
            return
        for handle in self._resize_handles:
            handle.lift()

    # ── 컨트롤 ──────────────────────────────────────────────────────────────

    def _apply_ivl(self):
        try:
            v = int(self._ivl.get())
            if v >= 1:
                self.interval = v
        except ValueError:
            pass

    def _on_alpha(self, val):
        self._set_alpha(float(val))

    def _set_alpha(self, alpha: float):
        a = max(0.2, min(1.0, float(alpha)))
        if hasattr(self, "_alpha_var") and abs(self._alpha_var.get() - a) > 1e-9:
            self._alpha_var.set(a)
        self.root.attributes("-alpha", a)
        if hasattr(self, "_apct"):
            self._apct.config(text=f"{int(a * 100)}%")

    def _minimize(self):
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.bind("<Map>", self._on_map_restore)

    def _on_map_restore(self, _):
        self.root.unbind("<Map>")
        self.root.overrideredirect(True)

    def _quit(self):
        self.running = False
        self.root.destroy()

    def _center(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw - w) // 2}+{(sh - h) // 2}")

    # ── 데이터 갱신 ──────────────────────────────────────────────────────────

    def _refresh(self):
        snapshot = list(self.rows)
        tasks = []
        for row in snapshot:
            code = row["tick_var"].get().strip()
            if not code:
                self.root.after(0, self._clear_row, row)
                continue
            tasks.append((row, code))

        if tasks:
            with ThreadPoolExecutor(max_workers=min(len(tasks), 8)) as executor:
                for row, price_str, pct in executor.map(self._fetch_row_data, tasks):
                    self.root.after(0, self._set_row, row, price_str, pct)

        ts = datetime.now().strftime("%H:%M:%S")
        self.root.after(0, lambda: self._time_lbl.config(text=ts))

    def _fetch_row_data(self, task):
        row, code = task
        price_str, pct = fetch_stock(code)
        return row, price_str, pct

    def _set_row(self, row: dict, price_str, pct):
        if row not in self.rows:
            return
        if price_str is None:
            row["price_lb"].config(text="조회실패", fg=C["fg_accent"])
            row["change_lb"].config(text="—",       fg=C["fg_dim"])
            return
        row["price_lb"].config(text=price_str, fg=C["fg_white"])
        if pct is None:
            row["change_lb"].config(text="—", fg=C["fg_dim"])
        elif pct > 0:
            row["change_lb"].config(text=f"+{pct:.2f}%", fg=C["fg_up"])
        elif pct < 0:
            row["change_lb"].config(text=f"{pct:.2f}%",  fg=C["fg_down"])
        else:
            row["change_lb"].config(text=" 0.00%", fg=C["fg_med"])

    def _clear_row(self, row: dict):
        if row not in self.rows:
            return
        row["price_lb"].config(text="—", fg=C["fg_dim"])
        row["change_lb"].config(text="—", fg=C["fg_dim"])

    def _bg_loop(self):
        while self.running:
            started_at = time.monotonic()
            self._refresh()
            next_run = started_at + self.interval
            while self.running:
                remaining = next_run - time.monotonic()
                if remaining <= 0:
                    break
                time.sleep(min(0.1, remaining))


if __name__ == "__main__":
    root = tk.Tk()
    app  = App(root)
    root.protocol("WM_DELETE_WINDOW", app._quit)
    root.mainloop()

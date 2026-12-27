import os
import base64
import difflib
import html
import io
import json
import zipfile
from pathlib import Path

import requests
import streamlit as st

if __package__:
    from .ai_repair import RepairGenerationError, generate_repair_suggestion
else:
    from ai_repair import RepairGenerationError, generate_repair_suggestion


API_BASE_URL = os.getenv(
    "API_BASE_URL", "http://127.0.0.1:8000"
).rstrip("/")

ANALYSIS_ENDPOINT = f"{API_BASE_URL}/analyze"
VALIDATION_ENDPOINT = f"{API_BASE_URL}/validate"
ANALYSIS_TIMEOUT_SECONDS = 60


def validate_repair_draft(draft):
    upload = st.session_state.get("repository_upload_file")
    if upload is None:
        return {"status": "not_validated", "message": "Upload a repository first."}
    proposal = {
        key: draft.get(key)
        for key in ("conflict_id", "suggested_file", "original_text", "replacement_text")
    }
    try:
        response = requests.post(
            VALIDATION_ENDPOINT,
            files={"file": (upload.name, upload.getvalue(), "application/zip")},
            data={"proposal": json.dumps(proposal)},
            timeout=ANALYSIS_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        result = response.json()
        if not isinstance(result, dict) or result.get("status") not in ("passed", "failed"):
            raise ValueError("Unexpected validation response")
        return result
    except (requests.RequestException, ValueError):
        return {"status": "not_validated", "message": "The validation service could not validate this draft."}
PARIS_ARTWORK = {
    "Day": base64.b64encode(
        (Path(__file__).parent / "assets" / "paris-morning.svg").read_bytes()
    ).decode("ascii"),
    "Night": base64.b64encode(
        (Path(__file__).parent / "assets" / "paris-night.svg").read_bytes()
    ).decode("ascii"),
}
THEME_TOKENS = {
    "Day": {
        "color-scheme": "light",
        "canvas": "#F5F1E8",
        "surface": "#FFFCF6",
        "surface-soft": "#F0EBE1",
        "border": "#D8D1C4",
        "text": "#242B35",
        "muted": "#626873",
        "accent": "#375A78",
        "accent-hover": "#294D70",
        "warm": "#A77B45",
        "warm-text": "#72501F",
        "focus": "#375A78",
        "button-text": "#FFFFFF",
        "button-disabled-text": "#4F5660",
        "button-disabled-bg": "#E4DFD6",
        "code-surface": "#F0ECE4",
        "code-comment": "#59616D",
        "code-keyword": "#5B3F91",
        "code-string": "#176247",
        "code-number": "#8B4B1D",
        "code-literal": "#8A3B4D",
        "code-meta": "#294D70",
        "code-added": "#176247",
        "code-removed": "#9A3644",
        "shadow": "rgba(54, 48, 37, .08)",
        "status-blue": "#294D70",
        "status-blue-bg": "#E5ECF2",
        "status-green": "#176247",
        "status-green-bg": "#E2EEE8",
        "status-amber": "#80531D",
        "status-amber-bg": "#F3E9D8",
        "status-red": "#9A3644",
        "status-red-bg": "#F4E4E6",
        "status-violet": "#644995",
        "status-violet-bg": "#ECE7F5",
        "hero-overlay": "linear-gradient(90deg, rgba(245,241,232,.98) 0%, rgba(245,241,232,.93) 34%, rgba(245,241,232,.45) 60%, rgba(245,241,232,.04) 100%), linear-gradient(0deg, rgba(245,241,232,.92) 0%, transparent 34%)",
    },
    "Night": {
        "color-scheme": "dark",
        "canvas": "#101722",
        "surface": "#192332",
        "surface-soft": "#222E3E",
        "border": "#303C4C",
        "text": "#F2EEE5",
        "muted": "#A6AFBC",
        "accent": "#7899BF",
        "accent-hover": "#AFC5DE",
        "warm": "#D5AC68",
        "warm-text": "#D5AC68",
        "focus": "#AFC5DE",
        "button-text": "#101722",
        "button-disabled-text": "#A6AFBC",
        "button-disabled-bg": "#303C4C",
        "code-surface": "#121B28",
        "code-comment": "#A6AFBC",
        "code-keyword": "#D4C7FF",
        "code-string": "#92F0CA",
        "code-number": "#FFD59B",
        "code-literal": "#FFABB7",
        "code-meta": "#B9CCFF",
        "code-added": "#92F0CA",
        "code-removed": "#FFABB7",
        "shadow": "rgba(0, 0, 0, .2)",
        "status-blue": "#B9CCFF",
        "status-blue-bg": "#24354A",
        "status-green": "#92F0CA",
        "status-green-bg": "#203B36",
        "status-amber": "#FFD59B",
        "status-amber-bg": "#403626",
        "status-red": "#FFABB7",
        "status-red-bg": "#422D35",
        "status-violet": "#D4C7FF",
        "status-violet-bg": "#362F4A",
        "hero-overlay": "linear-gradient(90deg, rgba(16,23,34,.97) 0%, rgba(16,23,34,.89) 34%, rgba(16,23,34,.44) 61%, rgba(16,23,34,.06) 100%), linear-gradient(0deg, rgba(16,23,34,.94) 0%, transparent 34%)",
    },
}


def build_theme_declarations(theme_name):
    declarations = {
        f"--{name}": value
        for name, value in THEME_TOKENS[theme_name].items()
    }
    declarations["--paris-hero-art"] = (
        f'url("data:image/svg+xml;base64,{PARIS_ARTWORK[theme_name]}")'
    )
    declarations["--gold"] = THEME_TOKENS[theme_name]["warm"]
    declarations["--code-text"] = THEME_TOKENS[theme_name]["text"]
    declarations["--radius-control"] = "6px"
    declarations["--radius-card"] = "8px"
    return "\n".join(f"{name}: {value};" for name, value in declarations.items())


THEME_COMPONENT_CSS = """
.stApp {
    color-scheme: var(--color-scheme);
    background: var(--canvas) !important;
    background-image: none !important;
    color: var(--text) !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }
html, body, [class*="css"] { color: var(--text); font-family: Inter, "Source Sans 3", "Segoe UI", sans-serif; }
h1, h2, h3, .section-title, .panel-title, .repair-panel-title { color: var(--text) !important; }
h1, .hero-title {
    font-family: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Georgia, serif !important;
    font-weight: 600 !important; letter-spacing: -.035em !important;
}
h2, h3, .section-title { font-family: Inter, "Source Sans 3", "Segoe UI", sans-serif !important; }
h2, .section-title { font-size: clamp(1.35rem, 2.2vw, 1.8rem) !important; font-weight: 650 !important; }
p, li, .stMarkdown p, .section-copy, .hero-copy, .hero-microcopy,
.repair-header p, .repair-meta, .repair-notice, .repair-path-label,
.support-copy, .backend-note, .uploaded-file-size, .empty-copy, .panel-copy,
.stage-card p, .feature-card p, .footer { color: var(--muted) !important; }
.hero-title { font-size: clamp(2.6rem, 4vw, 4rem) !important; line-height: 1.08 !important; }
.hero-title span {
    background: none !important; color: var(--warm-text) !important;
    -webkit-text-fill-color: var(--warm-text) !important;
}
.hero-brandline, .hero-brandline span, .hero-badge, .hero-copy { color: var(--text) !important; }
.hero-badge { border-color: var(--border) !important; background: var(--surface) !important; }
.hero-badge i { animation: none !important; background: var(--warm) !important; box-shadow: none !important; }
.hero-microcopy { color: var(--muted) !important; }
.brand-wordmark { color: var(--text) !important; }
.brand-wordmark span {
    background: none !important; color: var(--accent) !important;
    -webkit-text-fill-color: var(--accent) !important;
}
.brand-mark, .line-icon, .feature-icon, .upload-icon, .repair-header-icon, .uploaded-file-icon {
    border-color: var(--border) !important; background: var(--surface-soft) !important;
    color: var(--accent) !important; box-shadow: none !important;
}
.nav-rule, .hero-divider { background: var(--border) !important; opacity: .8; }
[class*="st-key-top_navigation"] {
    border-color: var(--border) !important; border-radius: 0 !important;
    background: var(--canvas) !important; box-shadow: none !important; backdrop-filter: none !important;
}
[data-testid="stSelectbox"] .react-aria-ComboBox [role="group"] {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--surface) !important; border-radius: var(--radius-control) !important;
}
[data-testid="stSelectbox"] .react-aria-ComboBox input,
[data-testid="stSelectbox"] .react-aria-ComboBox button { color: var(--text) !important; }
[data-testid="stSelectbox"] [role="listbox"] {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--surface) !important;
}
[data-testid="stSelectbox"] [role="option"] { color: var(--text) !important; }
[data-testid="stCheckbox"] label, [data-testid="stWidgetLabel"] { color: var(--muted) !important; }
[data-testid="stCaptionContainer"] { color: var(--muted) !important; }
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary * { color: var(--text) !important; }
[data-testid="stExpander"] [data-testid="stExpanderDetails"] { color: var(--text) !important; }
[data-testid="stFileUploader"], [data-testid="stFileUploaderDropzone"] {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--surface-soft) !important;
}
[data-testid="stFileUploader"] label, [data-testid="stFileUploaderDropzone"] p {
    color: var(--text) !important;
}
[data-testid="stFileUploaderDropzone"] button {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--surface) !important;
}
[data-testid="stAlert"] { color: var(--text) !important; }
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
    color: var(--text) !important;
}
[data-testid="stExpander"] {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--surface) !important; box-shadow: none !important;
}
[data-testid="stCode"] {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--code-surface) !important;
}
[data-testid="stCode"] pre,
[data-testid="stCode"] code,
[data-testid="stCode"] .token,
[data-testid="stCode"] .hljs { color: var(--code-text) !important; }
[data-testid="stCode"] .token.comment,
[data-testid="stCode"] .hljs-comment,
[data-testid="stCode"] .hljs-quote { color: var(--code-comment) !important; }
[data-testid="stCode"] .token.keyword,
[data-testid="stCode"] .hljs-keyword,
[data-testid="stCode"] .hljs-selector-tag,
[data-testid="stCode"] .hljs-built_in { color: var(--code-keyword) !important; }
[data-testid="stCode"] .token.string,
[data-testid="stCode"] .hljs-string,
[data-testid="stCode"] .hljs-attr { color: var(--code-string) !important; }
[data-testid="stCode"] .token.number,
[data-testid="stCode"] .hljs-number { color: var(--code-number) !important; }
[data-testid="stCode"] .token.boolean,
[data-testid="stCode"] .token.constant,
[data-testid="stCode"] .token.literal,
[data-testid="stCode"] .hljs-literal { color: var(--code-literal) !important; }
[data-testid="stCode"] .token.coord,
[data-testid="stCode"] .hljs-meta,
[data-testid="stCode"] .hljs-section { color: var(--code-meta) !important; }
[data-testid="stCode"] .token.inserted,
[data-testid="stCode"] .hljs-addition,
[data-testid="stCode"] .gi { color: var(--code-added) !important; }
[data-testid="stCode"] .token.deleted,
[data-testid="stCode"] .hljs-deletion,
[data-testid="stCode"] .gd { color: var(--code-removed) !important; }
[data-testid="stJson"] {
    color: var(--code-text) !important; border: 1px solid var(--border) !important;
    background: var(--code-surface) !important;
}
[data-testid="stJson"] * { color: var(--code-text) !important; }
[data-testid="stJson"] [class*="key"] { color: var(--code-keyword) !important; }
[data-testid="stJson"] [class*="string"] { color: var(--code-string) !important; }
[data-testid="stJson"] [class*="number"] { color: var(--code-number) !important; }
[data-testid="stJson"] [class*="boolean"],
[data-testid="stJson"] [class*="null"] { color: var(--code-literal) !important; }
.stat-card, .feature-card, .stage-card, .panel, .empty-state, .file-row, .repair-header,
[class*="st-key-upload_panel"], [class*="st-key-instruction_support"],
[class*="st-key-uploaded_file_preview"], [class*="st-key-repair_header"],
[class*="st-key-repair_instruction_original"], [class*="st-key-repair_instruction_proposed"],
[class*="st-key-repair_explanation"], [class*="st-key-repair_validation"],
[class*="st-key-repair_decision"], [class*="st-key-repair_diff_preview"] {
    color: var(--text) !important; border-color: var(--border) !important;
    background: var(--surface) !important; border-radius: var(--radius-card) !important;
    box-shadow: 0 2px 8px var(--shadow) !important; backdrop-filter: none !important;
}
.stat-card span, .stat-card strong, .feature-card h3, .stage-card h3,
.upload-panel-title, .upload-panel-copy, .support-heading, .uploaded-file-name,
.instruction-path code, .empty-title, .panel-title, .repair-context,
.repair-header h1, .repair-header p, .repair-meta, .repair-meta strong,
.repair-panel-title, .repair-path-label { color: var(--text) !important; }
.stat-card span, .stage-number, .stage-card p, .feature-card p,
.support-copy, .uploaded-file-size, .backend-note, .repair-header p,
.repair-meta, .repair-path-label, .repair-notice, .empty-copy, .panel-copy {
    color: var(--muted) !important;
}
.instruction-path { border-color: var(--border) !important; background: var(--surface-soft) !important; }
.instruction-path svg, .line-icon, .stage-number { color: var(--accent) !important; }
.eyebrow, .section-kicker { color: var(--accent) !important; }
.preview-note, .repair-notice {
    color: var(--warm-text) !important; border-color: var(--border) !important;
    background: var(--surface-soft) !important;
}
.repair-progress {
    color: var(--status-violet) !important; border-color: var(--border) !important;
    background: var(--status-violet-bg) !important;
}
.ready-badge {
    color: var(--status-green) !important;
    border-color: var(--status-green) !important;
    background: var(--status-green-bg) !important;
}
.repair-badge-neutral {
    color: var(--muted) !important; border-color: var(--border) !important;
    background: var(--surface-soft) !important;
}
.badge-blue {
    color: var(--status-blue) !important;
    border-color: var(--border) !important;
    background: var(--status-blue-bg) !important;
}
.badge-green, .repair-badge-approved {
    color: var(--status-green) !important;
    border-color: var(--border) !important;
    background: var(--status-green-bg) !important;
}
.badge-amber, .repair-badge-review {
    color: var(--status-amber) !important;
    border-color: var(--border) !important;
    background: var(--status-amber-bg) !important;
}
.badge-red, .repair-badge-rejected, .repair-badge-failed {
    color: var(--status-red) !important;
    border-color: var(--border) !important;
    background: var(--status-red-bg) !important;
}
.repair-badge-proposed,
.repair-badge-pending {
    color: var(--status-violet) !important;
    background: var(--status-violet-bg) !important;
}
.stButton > button {
    color: var(--button-text) !important; border: 1px solid var(--accent) !important;
    border-radius: var(--radius-control) !important; background: var(--accent) !important;
    box-shadow: none !important; transition: background-color .16s ease, transform .16s ease !important;
}
.stButton > button:hover:not(:disabled) {
    color: var(--button-text) !important;
    border-color: var(--accent-hover) !important;
    background: var(--accent-hover) !important;
    filter: none !important; transform: translateY(-1px); box-shadow: none !important;
}
[class*="st-key-reject_repair_suggestion"] button {
    color: var(--status-red) !important; border-color: var(--border) !important;
    background: var(--surface-soft) !important;
}
[class*="st-key-reject_repair_suggestion"] button:hover:not(:disabled) {
    color: var(--status-red) !important;
    border-color: var(--status-red) !important;
    background: var(--status-red-bg) !important;
    filter: none !important;
}
.stButton > button:disabled,
.stButton > button[aria-disabled="true"] {
    color: var(--button-disabled-text) !important;
    border-color: var(--border) !important;
    background: var(--button-disabled-bg) !important;
    opacity: 1 !important; filter: none !important;
    transform: none !important; box-shadow: none !important;
    cursor: not-allowed !important;
}
[class*="st-key-repair_instruction_original"],
[class*="st-key-repair_instruction_proposed"] {
    color: var(--text) !important; background: var(--surface) !important;
}
[class*="st-key-repair_instruction_original"] [data-testid="stMarkdownContainer"],
[class*="st-key-repair_instruction_proposed"] [data-testid="stMarkdownContainer"] {
    color: var(--text) !important;
}
[class*="st-key-repair_diff_preview"] .token.inserted,
[class*="st-key-repair_diff_preview"] .hljs-addition,
[class*="st-key-repair_diff_preview"] .gi { color: var(--code-added) !important; }
[class*="st-key-repair_diff_preview"] .token.deleted,
[class*="st-key-repair_diff_preview"] .hljs-deletion,
[class*="st-key-repair_diff_preview"] .gd { color: var(--code-removed) !important; }
[class*="st-key-repair_diff_preview"] .token.coord,
[class*="st-key-repair_diff_preview"] .hljs-meta,
[class*="st-key-repair_diff_preview"] .gu { color: var(--code-meta) !important; }
[class*="st-key-cinematic_hero"] { border-color: var(--border) !important; }
.section-header { margin-top: 2rem; }
a:focus-visible, button:focus-visible, input:focus-visible, [role="radio"]:focus-visible,
[role="combobox"]:focus-visible {
    outline: 2px solid var(--focus) !important; outline-offset: 3px !important;
}
@media (max-width: 700px) {
    [class*="st-key-cinematic_hero"] { min-height: 400px; padding: 1.3rem 1rem 1.7rem; }
    [class*="st-key-cinematic_hero"] { background-position: center center, 72% center; }
}
"""


def render_theme_variables(theme_mode):
    if theme_mode == "System":
        declarations = (
            f":root {{ {build_theme_declarations('Night')} }}\n"
            "@media (prefers-color-scheme: light) {\n"
            f":root {{ {build_theme_declarations('Day')} }}\n"
            "}\n"
        )
    else:
        declarations = f":root {{ {build_theme_declarations(theme_mode)} }}\n"
    st.markdown(
        f"<style>{declarations}</style>",
        unsafe_allow_html=True,
    )


st.set_page_config(
    page_title="RepoHarmony | Instruction Intelligence",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.session_state.setdefault("theme_mode", "System")
render_theme_variables(st.session_state["theme_mode"])

st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-family: Inter, Geist, ui-sans-serif, system-ui, sans-serif; }
    .stApp {
        background-color: var(--canvas);
        color: var(--text);
        overflow-x: hidden;
    }
    [data-testid="stMain"] { background: transparent; }
    [data-testid="stHeader"] { background: transparent; }
    h1, h2, h3 { color: var(--text); letter-spacing: -.035em; }
    h1 { font-size: clamp(2.5rem, 5.3vw, 4.7rem) !important; line-height: 1.04 !important; }
    h2 { font-size: clamp(1.55rem, 2.8vw, 2rem) !important; }
    h3 { font-size: 1.1rem !important; }
    p, li { color: #c7d2e3; }
    .block-container { max-width: 1440px; padding: .8rem clamp(1rem, 4vw, 3.5rem) 3.5rem; }
    [data-testid="stVerticalBlock"] { gap: 1.15rem; }
    .stMarkdown p { line-height: 1.65; }
    a:focus-visible, button:focus-visible, input:focus-visible, [role="radio"]:focus-visible {
        outline: 2px solid #a78bfa !important; outline-offset: 3px !important;
    }
    .stButton > button {
        min-height: 46px; border: 1px solid rgba(126, 158, 255, .36);
        border-radius: 12px; color: #f8faff;
        background: linear-gradient(112deg, #3f83fa 0%, #675cf5 56%, #8650e8 100%);
        box-shadow: 0 8px 26px rgba(79, 111, 244, .23);
        font-weight: 680; transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
    }
    .stButton > button:hover {
        border-color: rgba(193, 203, 255, .68); transform: translateY(-2px);
        box-shadow: 0 12px 32px rgba(90, 105, 246, .32); filter: brightness(1.08);
    }
    div[class*="st-key-hero_upload_repository"] { max-width: 245px; margin-top: 1.45rem; }
    [data-testid="stSelectbox"] .react-aria-ComboBox [role="group"] {
        min-height: 40px; padding: 0 8px; border: 1px solid rgba(75, 96, 142, .46);
        border-radius: 10px; background: rgba(15, 23, 41, .92); color: #dce5f5;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox [role="group"]:hover {
        border-color: rgba(128, 151, 221, .72);
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox input {
        color: #dce5f5; background: transparent; border: 0; box-shadow: none;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox button {
        color: #aab8cf; background: transparent; border: 0; box-shadow: none;
    }
    [data-testid="stCheckbox"] label { color: #aebbd0; font-size: .78rem; }
    [data-testid="stFileUploader"] {
        background: rgba(12, 19, 34, .68); border: 1px dashed rgba(117, 148, 240, .45);
        border-radius: 16px; padding: 9px; backdrop-filter: blur(12px);
    }
    [data-testid="stFileUploader"]:hover { border-color: rgba(167, 139, 250, .72); }
    [data-testid="stFileUploader"] section { border: 0; }
    [data-testid="stAlert"] { border-radius: 12px; backdrop-filter: blur(12px); }
    [data-testid="stExpander"] {
        border: 1px solid rgba(126, 145, 183, .2); border-radius: 14px;
        background: rgba(17, 26, 46, .62); backdrop-filter: blur(14px) saturate(120%);
    }
    [data-testid="stCode"] {
        border: 1px solid rgba(126, 145, 183, .2); border-radius: 13px;
        background: rgba(8, 13, 26, .72);
    }

    [class*="st-key-top_navigation"] {
        position: relative; z-index: 3; margin: 0 0 2.1rem;
        padding: .72rem .95rem .62rem; border: 1px solid rgba(245, 197, 107, .14);
        border-top: 0; border-radius: 0 0 16px 16px;
        background: rgba(8, 13, 26, .58); backdrop-filter: blur(20px) saturate(125%);
        box-shadow: 0 14px 42px rgba(0, 0, 0, .18);
    }
    .nav-brand { display: flex; align-items: center; gap: 11px; min-height: 44px; }
    .brand-mark {
        width: 38px; height: 38px; flex: 0 0 38px; display: grid; place-items: center;
        border: 1px solid rgba(172, 190, 255, .26); border-radius: 12px;
        background: linear-gradient(145deg, rgba(79, 139, 255, .2), rgba(139, 92, 246, .22));
        box-shadow: 0 5px 22px rgba(79, 119, 255, .15);
    }
    .brand-wordmark {
        color: var(--text); font-size: 1.05rem; font-weight: 760; letter-spacing: -.04em;
        white-space: nowrap;
    }
    .brand-wordmark span {
        background: linear-gradient(90deg, #73aaff, #b29aff);
        -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .nav-rule { height: 1px; margin-top: .55rem; background: linear-gradient(90deg, transparent, rgba(104, 127, 179, .25), transparent); }
    .eyebrow {
        color: #b7a4ff; text-transform: uppercase; letter-spacing: .13em;
        font-size: .72rem; font-weight: 740;
    }
    .hero-badge {
        display: inline-flex; align-items: center; gap: 8px; width: fit-content;
        border: 1px solid rgba(245, 197, 107, .22); border-radius: 999px;
        padding: 7px 12px; color: #e8d5b0; background: rgba(17, 22, 43, .52);
        backdrop-filter: blur(12px);
        font-size: .76rem; font-weight: 650; letter-spacing: .015em;
    }
    .hero-badge i { width: 7px; height: 7px; display: inline-block; border-radius: 50%; background: var(--gold); box-shadow: 0 0 12px rgba(245, 197, 107, .68); animation: citylight-pulse 8s ease-in-out infinite; }
    @keyframes citylight-pulse { 0%, 100% { opacity: .9; } 50% { opacity: .55; } }
    .hero-title {
        max-width: 690px; margin: 1.05rem 0 .85rem; color: var(--text);
        font-size: clamp(2.7rem, 5.1vw, 4.65rem); line-height: 1.035;
        font-weight: 760; letter-spacing: -.065em; text-shadow: 0 5px 35px rgba(3, 6, 15, .55);
    }
    .hero-title span {
        background: linear-gradient(94deg, #78b4ff 4%, #a28dff 58%, #e8c77d 100%);
        -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .hero-copy { max-width: 590px; color: #c2c9dc; font-size: 1.04rem; line-height: 1.76; text-shadow: 0 2px 24px rgba(3, 6, 15, .72); }
    .hero-brandline { margin: 0 0 .65rem; color: #dce5f5; font-size: .95rem; font-weight: 660; }
    .hero-brandline span { color: #97a8c5; font-weight: 450; }
    .hero-actions { margin-top: 1.45rem; }
    .hero-actions [data-testid="stButton"] { max-width: 245px; }
    .hero-microcopy { margin-top: .75rem; color: #8392aa; font-size: .78rem; }
    [class*="st-key-cinematic_hero"] {
        min-height: 450px; display: flex; flex-direction: column; justify-content: center;
        margin: 0 0 1.2rem; padding: 2rem 2.25rem 2.5rem;
        position: relative; isolation: isolate; overflow: hidden;
        border: 1px solid var(--border); border-radius: 8px;
        background-color: var(--canvas);
        background-image: var(--hero-overlay), var(--paris-hero-art);
        background-position: center center, right center;
        background-size: cover, auto 100%;
        background-repeat: no-repeat;
    }
    [class*="st-key-cinematic_hero"]:after {
        content: ""; width: min(94%, 680px); height: 1px; margin-top: 2.2rem;
        background: linear-gradient(90deg, var(--warm), var(--border) 60%, transparent);
        opacity: .7;
    }

    .section-kicker { color: #91a4c7; font-size: .78rem; letter-spacing: .035em; }
    .section-title { margin: 0; color: var(--text); font-size: clamp(1.65rem, 3vw, 2.25rem); font-weight: 720; letter-spacing: -.045em; }
    .section-copy { max-width: 670px; margin-top: .42rem; color: var(--muted); font-size: .92rem; line-height: 1.65; }
    .section-header { margin: 2.5rem 0 1.25rem; }
    .stat-card, .feature-card, .stage-card, .upload-panel, .panel {
        border: 1px solid rgba(126, 145, 183, .2);
        background: linear-gradient(145deg, rgba(17, 26, 46, .78), rgba(13, 20, 36, .7));
        backdrop-filter: blur(16px) saturate(125%);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, .025), 0 16px 42px rgba(0, 0, 0, .2);
    }
    .stat-card { min-height: 105px; padding: 17px 18px; border-radius: 15px; }
    .stat-card span { display: block; color: #94a3b8; font-size: .78rem; }
    .stat-card strong { display: block; margin-top: 9px; color: #dce5f5; font-size: .83rem; font-weight: 570; }
    .stage-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; position: relative; }
    .stage-card {
        position: relative; min-height: 164px; padding: 16px 15px; border-radius: 15px;
        transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
    }
    .stage-card:hover, .feature-card:hover { transform: translateY(-3px); border-color: rgba(116, 145, 231, .48); box-shadow: 0 16px 38px rgba(27, 42, 84, .25); }
    .stage-card:not(:last-child):after {
        content: ""; position: absolute; z-index: 2; top: 33px; right: -13px;
        width: 13px; border-top: 1px solid rgba(112, 139, 198, .48);
    }
    .stage-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 15px; }
    .stage-number { color: #8b9bb4; font-size: .7rem; font-variant-numeric: tabular-nums; }
    .line-icon { width: 34px; height: 34px; display: grid; place-items: center; color: #a8c5ff; border: 1px solid rgba(91, 134, 232, .18); border-radius: 10px; background: rgba(79, 139, 255, .09); }
    .stage-card h3 { margin: 0 0 7px; color: #e8eef9; font-size: .88rem !important; }
    .stage-card p { margin: 0; color: #91a0b8; font-size: .76rem; line-height: 1.5; }
    .feature-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
    .feature-card { min-height: 192px; padding: 20px; border-radius: 17px; transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease; }
    .feature-icon { width: 38px; height: 38px; display: grid; place-items: center; margin-bottom: 18px; border: 1px solid rgba(129, 128, 239, .2); border-radius: 12px; color: #c3b4ff; background: linear-gradient(145deg, rgba(79, 139, 255, .12), rgba(139, 92, 246, .13)); }
    .feature-card h3 { margin: 0 0 8px; color: #edf2ff; }
    .feature-card p { margin: 0; color: #9aa8be; font-size: .82rem; line-height: 1.65; }
    .upload-panel { padding: 24px; border-radius: 19px; }
    [class*="st-key-upload_panel"] {
        padding: 22px 24px; border: 1px solid rgba(126, 145, 183, .22);
        border-radius: 19px; background: linear-gradient(145deg, rgba(17, 26, 46, .82), rgba(13, 20, 36, .76));
        backdrop-filter: blur(18px) saturate(125%);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, .025), 0 16px 42px rgba(0, 0, 0, .2);
    }
    .upload-panel h2 { margin: 0 0 6px; color: #eef3ff; font-size: 1.25rem !important; }
    .upload-panel > p { margin: 0 0 16px; color: #98a7be; font-size: .86rem; }
    .upload-icon {
        width: 52px; height: 52px; display: grid; place-items: center;
        margin-bottom: 16px; border: 1px solid rgba(123, 151, 255, .26);
        border-radius: 15px; color: #c3d5ff;
        background: linear-gradient(145deg, rgba(79, 139, 255, .18), rgba(139, 92, 246, .2));
        box-shadow: 0 0 30px rgba(87, 112, 249, .13);
    }
    .upload-panel-title { color: #eef3ff; font-size: 1.02rem; font-weight: 680; margin-bottom: 5px; }
    .upload-panel-copy { color: #98a7be; font-size: .85rem; line-height: 1.6; margin-bottom: 16px; }
    [class*="st-key-upload_panel"] [data-testid="stFileUploader"] { margin-top: 7px; }
    [class*="st-key-upload_panel"] [data-testid="stFileUploader"] label { color: #dce5f5; font-weight: 620; }
    [class*="st-key-upload_panel"] [data-testid="stFileUploaderDropzone"] {
        min-height: 150px; border: 1px dashed rgba(117, 148, 240, .5);
        border-radius: 14px; background: rgba(8, 14, 28, .5);
    }
    [class*="st-key-upload_panel"] [data-testid="stFileUploaderDropzone"]:hover {
        border-color: rgba(167, 139, 250, .75); background: rgba(24, 31, 57, .56);
    }
    [class*="st-key-upload_panel"] [data-testid="stFileUploaderDropzone"] button {
        border: 1px solid rgba(102, 132, 206, .38); border-radius: 9px;
        color: #dce5ff; background: rgba(51, 74, 128, .36);
    }
    [class*="st-key-uploaded_file_preview"] {
        margin: 13px 0 4px; padding: 14px 15px; border: 1px solid rgba(69, 92, 139, .5);
        border-radius: 13px; background: linear-gradient(130deg, rgba(24, 37, 62, .83), rgba(15, 23, 41, .9));
    }
    .uploaded-file-icon {
        width: 42px; height: 42px; display: grid; place-items: center;
        border: 1px solid rgba(105, 144, 231, .23); border-radius: 11px;
        color: #a9c7ff; background: rgba(79, 139, 255, .12);
    }
    .uploaded-file-name {
        overflow-wrap: anywhere; color: #edf3ff; font-size: .91rem;
        font-weight: 650; line-height: 1.45;
    }
    .uploaded-file-size { margin-top: 3px; color: #93a2ba; font-size: .77rem; }
    .ready-badge {
        display: inline-flex; align-items: center; gap: 6px; padding: 6px 9px;
        border: 1px solid rgba(66, 214, 164, .22); border-radius: 99px;
        background: rgba(66, 214, 164, .08); color: #9de8cb;
        font-size: .7rem; font-weight: 680; white-space: nowrap;
    }
    [class*="st-key-analyze_repository"] { margin-top: 12px; }
    [class*="st-key-analyze_repository"] button {
        width: 100%; min-height: 52px; font-size: .96rem;
        background: linear-gradient(110deg, #397ff5 0%, #605cf3 55%, #8051e9 100%);
    }
    [class*="st-key-instruction_support"] {
        height: 100%; padding: 21px; border: 1px solid rgba(245, 197, 107, .14);
        border-radius: 19px; background: linear-gradient(145deg, rgba(17, 26, 46, .78), rgba(13, 20, 36, .72));
        backdrop-filter: blur(18px) saturate(125%);
        box-shadow: 0 16px 42px rgba(0, 0, 0, .19);
    }
    .support-heading { color: #edf2ff; font-size: 1.02rem; font-weight: 680; margin-bottom: 8px; }
    .support-copy { color: #98a7be; font-size: .82rem; line-height: 1.65; margin-bottom: 14px; }
    .instruction-path {
        display: flex; align-items: flex-start; gap: 9px; margin: 9px 0;
        padding: 10px 11px; border: 1px solid rgba(47, 64, 97, .68);
        border-radius: 10px; background: rgba(9, 15, 28, .58);
    }
    .instruction-path svg { flex: 0 0 auto; margin-top: 1px; color: #91b4ff; }
    .instruction-path code {
        overflow-wrap: anywhere; color: #c9d8f3; font-size: .76rem;
        background: transparent; padding: 0;
    }
    .backend-note { margin-top: 14px; padding-top: 12px; border-top: 1px solid rgba(37, 50, 75, .7); color: #8494ad; font-size: .75rem; line-height: 1.55; }
    [data-testid="stFileUploader"] {
        background: rgba(10, 17, 32, .62); border: 1px dashed rgba(117, 148, 240, .45);
        border-radius: 14px; padding: 8px;
    }
    .upload-meta { color: #8796ad; font-size: .76rem; }
    .hero-divider { height: 1px; margin: 2rem 0; background: linear-gradient(90deg, transparent, rgba(74, 94, 139, .42), transparent); }
    .empty-state {
        text-align: center; padding: 38px 20px; border: 1px dashed rgba(120, 144, 187, .26);
        border-radius: 16px; background: rgba(15, 23, 38, .54);
    }
    .empty-icon { font-size: 1.8rem; margin-bottom: 8px; }
    .empty-title { color: var(--text); font-weight: 680; margin-bottom: 5px; }
    .empty-copy { color: var(--muted); font-size: .9rem; }
    .preview-note {
        border: 1px solid rgba(255, 191, 105, .25); border-radius: 11px;
        padding: 10px 13px; color: #ffd59b; background: rgba(255, 191, 105, .07);
        font-size: .83rem; margin: 12px 0 18px;
    }
    .panel { padding: 20px 22px; border-radius: 16px; }
    .panel-title { color: var(--text); font-size: 1rem; font-weight: 680; margin-bottom: 8px; }
    .panel-copy { color: var(--muted); font-size: .9rem; line-height: 1.55; }
    .repair-header {
        display: flex; align-items: flex-start; gap: 14px; margin: .4rem 0 1.4rem;
        padding: 22px 24px; border: 1px solid rgba(71, 88, 132, .48);
        border-radius: 18px; background:
            radial-gradient(ellipse at 92% 10%, rgba(139, 92, 246, .14), transparent 35%),
            linear-gradient(135deg, rgba(17, 26, 46, .84), rgba(13, 20, 36, .78));
        backdrop-filter: blur(18px) saturate(125%);
    }
    .repair-header-icon {
        width: 48px; height: 48px; flex: 0 0 48px; display: grid; place-items: center;
        border: 1px solid rgba(135, 120, 239, .25); border-radius: 14px;
        color: #c6b7ff; background: linear-gradient(145deg, rgba(79, 139, 255, .16), rgba(139, 92, 246, .2));
    }
    .repair-context { color: #b7a4ff; font-size: .69rem; font-weight: 740; letter-spacing: .13em; }
    .repair-header h1 { margin: 5px 0 7px; color: #f1f5f9; font-size: clamp(2rem, 3.2vw, 2.8rem) !important; }
    .repair-header p { margin: 0; color: #a3b1c8; font-size: .91rem; line-height: 1.6; }
    .repair-meta {
        display: flex; flex-wrap: wrap; gap: 8px 18px; margin: 15px 0 20px;
        color: #95a5be; font-size: .8rem;
    }
    .repair-meta strong { color: #dce5f5; font-weight: 620; }
    [class*="st-key-repair_instruction_original"], [class*="st-key-repair_instruction_proposed"] {
        min-height: 100%; padding: 18px 20px; border: 1px solid rgba(37, 50, 75, .94);
        border-radius: 16px; background: linear-gradient(145deg, rgba(17, 26, 46, .82), rgba(13, 20, 36, .76));
        backdrop-filter: blur(16px) saturate(120%);
    }
    [class*="st-key-repair_instruction_original"] { border-top: 2px solid rgba(248, 113, 113, .56); }
    [class*="st-key-repair_instruction_proposed"] { border-top: 2px solid rgba(52, 211, 153, .52); }
    .repair-panel-heading { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 9px; margin-bottom: 12px; }
    .repair-panel-title { color: #e8eef9; font-size: .96rem; font-weight: 690; }
    .repair-path-label { margin: 4px 0 6px; color: #8e9db5; font-size: .72rem; }
    .repair-badge {
        display: inline-flex; align-items: center; border-radius: 999px;
        padding: 4px 9px; font-size: .7rem; font-weight: 680; white-space: nowrap;
    }
    .repair-badge-neutral { color: #bcc7d8; border: 1px solid rgba(148, 163, 184, .21); background: rgba(148, 163, 184, .08); }
    .repair-badge-proposed { color: #cbbaff; border: 1px solid rgba(139, 92, 246, .25); background: rgba(139, 92, 246, .11); }
    .repair-badge-pending { color: #d4c7ff; border: 1px solid rgba(139, 92, 246, .29); background: rgba(139, 92, 246, .12); }
    .repair-badge-approved { color: #91e8c1; border: 1px solid rgba(52, 211, 153, .26); background: rgba(52, 211, 153, .1); }
    .repair-badge-rejected { color: #f9a2a2; border: 1px solid rgba(248, 113, 113, .25); background: rgba(248, 113, 113, .09); }
    .repair-badge-review { color: #f6cf8c; border: 1px solid rgba(251, 191, 36, .25); background: rgba(251, 191, 36, .09); }
    .repair-badge-failed { color: #fca5a5; border: 1px solid rgba(248, 113, 113, .28); background: rgba(248, 113, 113, .1); }
    [class*="st-key-repair_explanation"] {
        padding: 19px 21px; border: 1px solid rgba(139, 92, 246, .23);
        border-radius: 16px; background: linear-gradient(135deg, rgba(74, 54, 127, .22), rgba(17, 26, 46, .8) 65%);
        backdrop-filter: blur(16px) saturate(120%);
    }
    [class*="st-key-repair_explanation"] [data-testid="stMarkdownContainer"] p { color: #c3cbe0; }
    [class*="st-key-repair_validation"] {
        padding: 17px 19px; border: 1px solid rgba(37, 50, 75, .9);
        border-radius: 15px; background: rgba(17, 26, 46, .72); backdrop-filter: blur(14px);
    }
    [class*="st-key-repair_decision"] {
        padding: 20px 22px; border: 1px solid rgba(73, 92, 139, .5);
        border-radius: 17px; background: linear-gradient(135deg, rgba(20, 31, 54, .84), rgba(17, 23, 42, .8));
        backdrop-filter: blur(16px) saturate(120%);
    }
    [class*="st-key-reject_repair_suggestion"] button {
        color: #f5b0b0; border-color: rgba(248, 113, 113, .28);
        background: rgba(127, 42, 55, .18); box-shadow: none;
    }
    [class*="st-key-reject_repair_suggestion"] button:hover {
        border-color: rgba(248, 113, 113, .55); background: rgba(127, 42, 55, .3);
        box-shadow: 0 8px 24px rgba(248, 113, 113, .1);
    }
    [data-testid="stCode"] pre { overflow-x: auto; white-space: pre; }
    [class*="st-key-repair_diff_preview"] .token.inserted,
    [class*="st-key-repair_diff_preview"] .hljs-addition,
    [class*="st-key-repair_diff_preview"] .gi { color: #34d399 !important; }
    [class*="st-key-repair_diff_preview"] .token.deleted,
    [class*="st-key-repair_diff_preview"] .hljs-deletion,
    [class*="st-key-repair_diff_preview"] .gd { color: #f87171 !important; }
    [class*="st-key-repair_diff_preview"] .token.coord,
    [class*="st-key-repair_diff_preview"] .hljs-meta,
    [class*="st-key-repair_diff_preview"] .gu { color: #94a3b8 !important; }
    .repair-progress {
        display: flex; align-items: center; gap: 11px; color: #c6b7ff;
        padding: 15px 17px; border: 1px solid rgba(139, 92, 246, .22);
        border-radius: 13px; background: rgba(139, 92, 246, .08);
    }
    .repair-progress-spinner {
        width: 17px; height: 17px; flex: 0 0 17px; border: 2px solid rgba(167, 139, 250, .25);
        border-top-color: #a78bfa; border-radius: 50%; animation: repair-spin .8s linear infinite;
    }
    @keyframes repair-spin { to { transform: rotate(360deg); } }
    .repair-notice {
        margin-top: 14px; padding: 11px 13px; color: #b7c3d6;
        border: 1px solid rgba(95, 116, 161, .24); border-radius: 11px;
        background: rgba(12, 19, 34, .58); font-size: .81rem; line-height: 1.55;
    }
    .repair-recorded { margin-top: 12px; }
    .status-badge {
        display: inline-flex; align-items: center; gap: 6px; border-radius: 999px;
        padding: 5px 10px; font-size: .75rem; font-weight: 700; white-space: nowrap;
    }
    .badge-blue { color: #b9ccff; background: rgba(91, 140, 255, .13); border: 1px solid rgba(91, 140, 255, .28); }
    .badge-green { color: #92f0ca; background: rgba(66, 214, 164, .11); border: 1px solid rgba(66, 214, 164, .24); }
    .badge-amber { color: #ffd59b; background: rgba(255, 191, 105, .11); border: 1px solid rgba(255, 191, 105, .24); }
    .badge-red { color: #ffabb7; background: rgba(255, 113, 133, .11); border: 1px solid rgba(255, 113, 133, .24); }
    .file-row { padding: 12px 14px; border: 1px solid var(--border); border-radius: 11px; background: rgba(17, 26, 42, .7); margin: 8px 0; }
    .file-row strong { color: var(--text) !important; }
    .file-row-copy, .file-row-relevance { color: var(--muted) !important; }
    .file-row-relevance { font-size: .83rem; }
    .diff-caption { color: var(--muted); font-size: .8rem; margin: 8px 0; }
    .footer { border-top: 1px solid rgba(37, 50, 75, .7); margin-top: 38px; padding-top: 18px; color: #7f8da5; font-size: .8rem; }
    @media (max-width: 960px) {
        .stage-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        .feature-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .stage-card:not(:last-child):after { display: none; }
    }
    @media (max-width: 700px) {
        .block-container { padding: .4rem 1rem 2.5rem; }
        [class*="st-key-top_navigation"] { margin-bottom: 1.3rem; padding: .65rem .7rem; }
        .hero-title { font-size: clamp(2.55rem, 12vw, 3.8rem); }
        [class*="st-key-cinematic_hero"] {
            min-height: 400px; padding: 1.4rem 1.1rem 1.8rem;
            background-position: center center, 72% center;
        }
        .stage-grid, .feature-grid { grid-template-columns: 1fr; }
        .stage-card { min-height: 0; }
        .stage-grid:before { content: ""; position: absolute; top: 22px; bottom: 22px; left: 31px; border-left: 1px dashed rgba(112, 139, 198, .35); }
        .stage-card { padding-left: 58px; }
        .stage-top { position: absolute; top: 15px; left: 13px; }
        .stage-number { display: none; }
        .feature-card { min-height: 0; }
        [class*="st-key-upload_panel"] { padding: 18px; }
        div[class*="st-key-hero_upload_repository"] { max-width: none; }
        div[class*="st-key-hero_upload_repository"] button { width: 100%; }
        [data-testid="stSelectbox"] { width: 100%; }
        .repair-header { padding: 18px 16px; }
        [class*="st-key-repair_instruction_original"], [class*="st-key-repair_instruction_proposed"] { min-height: 0; padding: 16px; }
        [class*="st-key-repair_decision"] { padding: 16px; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *:before, *:after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"<style>{THEME_COMPONENT_CSS}</style>",
    unsafe_allow_html=True,
)


PAGES = (
    "Overview",
    "Repository Upload",
    "Conflict Analysis",
    "Evidence Verification",
    "Repair Studio",
    "Validation Results",
)

ICON_PATHS = {
    "repository": '<path d="M4 7.5 12 3l8 4.5-8 4.5-8-4.5Z"/><path d="M4 12l8 4.5 8-4.5M4 16.5 12 21l8-4.5"/>',
    "extract": '<path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 17v3h16v-3"/>',
    "detect": '<circle cx="10.8" cy="10.8" r="6.8"/><path d="m16 16 4.5 4.5M8 10.8h5.6"/>',
    "verify": '<path d="m5 12 4.3 4.3L19.5 6"/><path d="M12 22a10 10 0 1 0-7.1-2.9"/>',
    "repair": '<path d="m14 6 4 4M4 20l4.2-1 9.9-9.9a2.8 2.8 0 0 0-4-4L4.2 15 4 20Z"/><path d="m12 8 4 4"/>',
    "validate": '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/>',
    "structure": '<path d="M4 5h16v14H4z"/><path d="M9 5v14m6-14v14M4 10h5m6 0h5"/>',
    "human": '<path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="m17 11 2 2 4-4"/>',
    "upload": '<path d="M12 16V4m0 0L7 9m5-5 5 5"/><path d="M4 16v4h16v-4"/>',
    "zip": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v5h5M9 11h2m-2 3h2m-2 3h2m-2 3h2"/>',
}


def section_heading(title, description=None):
    st.markdown(
        f"""
        <div class="section-header">
            <h2 class="section-title">{title}</h2>
            {f'<div class="section-copy">{description}</div>' if description else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def line_icon(name, size=19):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.65" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f"{ICON_PATHS[name]}</svg>"
    )


def format_file_size(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            precision = 0 if unit == "B" else 1
            return f"{value:.{precision}f} {unit}"
        value /= 1024


def validate_zip_file(uploaded_file):
    if uploaded_file.size == 0:
        return False, "The selected file is empty. Choose a valid ZIP archive."
    if not uploaded_file.name.casefold().endswith(".zip"):
        return False, "This file does not have a .zip extension. Choose a ZIP archive."
    if not zipfile.is_zipfile(io.BytesIO(uploaded_file.getvalue())):
        return False, "This file is not a readable ZIP archive. Choose a valid .zip file and try again."
    return True, ""


def clear_repair_session_state():
    for key in (
        "repair_suggestions",
        "repair_review_decisions",
        "selected_repair_suggestion_id",
        "repair_conflict_selection",
        "repair_generation_status",
        "repair_generation_progress",
        "repair_generation_error",
    ):
        st.session_state.pop(key, None)


def sync_uploaded_file_state():
    selected_file = st.session_state.get("repository_zip")
    if selected_file is None:
        st.session_state.pop("repository_upload_file", None)
    else:
        st.session_state["repository_upload_file"] = selected_file
    clear_repair_session_state()
    st.session_state["analysis_status"] = "idle"
    st.session_state.pop("analysis_results", None)
    st.session_state.pop("analysis_error", None)


def validate_analysis_response(results):
    if not isinstance(results, dict):
        return False, "The analysis service returned an unexpected response."
    for field in ("instruction_count", "conflict_count"):
        value = results.get(field)
        if type(value) is not int or value < 0:
            return False, f"The analysis response is missing a valid {field}."
    if not isinstance(results.get("conflicts"), list):
        return False, "The analysis response is missing a valid conflicts list."
    if "instructions" in results and not isinstance(results["instructions"], list):
        return False, "The analysis response contains an invalid instructions list."
    return True, ""


def analyze_repository(uploaded_file):
    clear_repair_session_state()
    st.session_state["analysis_status"] = "running"
    st.session_state.pop("analysis_error", None)
    st.session_state.pop("analysis_results", None)
    try:
        response = requests.post(
            ANALYSIS_ENDPOINT,
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "application/zip",
                )
            },
            timeout=ANALYSIS_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        st.session_state["analysis_status"] = "failed"
        st.session_state["analysis_error"] = str(error)
        return

    try:
        results = response.json()
    except ValueError:
        st.session_state["analysis_status"] = "failed"
        st.session_state["analysis_error"] = (
            "The analysis service returned invalid JSON."
        )
        return

    valid_response, error_message = validate_analysis_response(results)
    if not valid_response:
        st.session_state["analysis_status"] = "failed"
        st.session_state["analysis_error"] = error_message
        return

    st.session_state["analysis_results"] = results
    st.session_state["analysis_status"] = "succeeded"


def get_analysis_results():
    results = st.session_state.get("analysis_results")
    return results if isinstance(results, dict) else None


def render_analysis_counts(results):
    st.markdown("#### Analysis summary")
    count_columns = st.columns(2)
    for column, title, field in (
        (count_columns[0], "Instruction Files", "instruction_count"),
        (count_columns[1], "Potential Conflicts", "conflict_count"),
    ):
        with column:
            st.metric(title, results[field])


def render_instruction_records(instructions):
    st.markdown("#### Extracted instructions")
    if instructions is None:
        st.info("Instruction records were not included in the analysis response.")
        return
    if not instructions:
        st.info("The analysis service returned no instruction records.")
        return

    for instruction in instructions:
        file_path = None
        if isinstance(instruction, dict):
            file_path = next(
                (
                    instruction.get(field)
                    for field in ("file_path", "source_file", "path", "file")
                    if isinstance(instruction.get(field), str)
                ),
                None,
            )
        label = file_path or "Instruction record"
        with st.expander(label):
            st.json(instruction)


def render_conflict_records(conflicts):
    if not conflicts:
        st.info("The analysis service returned no conflicts.")
        return

    st.caption(
        "Conflict details and evidence are sent to Gemini only when you select AI Suggest Repair. "
        "Repository files are never changed."
    )
    suggestions, suggestion_error = load_repair_suggestions()
    if suggestion_error:
        st.error(suggestion_error)
        suggestions = []
    can_store_suggestions = suggestion_error is None

    conflict_ids = [
        str(conflict["conflict_id"]).strip()
        for conflict in conflicts
        if isinstance(conflict, dict)
        and (
            isinstance(conflict.get("conflict_id"), str)
            or (
                isinstance(conflict.get("conflict_id"), int)
                and not isinstance(conflict.get("conflict_id"), bool)
            )
        )
        and str(conflict["conflict_id"]).strip()
    ]
    duplicate_conflict_ids = {
        conflict_id
        for conflict_id in conflict_ids
        if conflict_ids.count(conflict_id) > 1
    }

    for index, conflict in enumerate(conflicts, start=1):
        conflict_id = (
            conflict.get("conflict_id")
            if isinstance(conflict, dict)
            else None
        )
        label = str(conflict_id) if conflict_id is not None else "Conflict details"
        with st.expander(label):
            if not isinstance(conflict, dict):
                st.json(conflict)
                continue

            if conflict.get("category") is not None:
                st.write("Category", conflict["category"])

            instruction_fields = (
                ("file_a", "instruction_a"),
                ("file_b", "instruction_b"),
            )
            for column, (file_field, instruction_field) in zip(
                st.columns(2),
                instruction_fields,
            ):
                with column:
                    file_path = conflict.get(file_field)
                    if file_path is not None:
                        st.caption(str(file_path))
                    instruction = conflict.get(instruction_field)
                    if instruction is not None:
                        if isinstance(instruction, str):
                            st.code(instruction)
                        else:
                            st.json(instruction)

            for field, label in (
                ("status", "Status"),
                ("verification_status", "Verification status"),
            ):
                if conflict.get(field) is not None:
                    st.write(label, conflict[field])

            evidence = conflict.get("evidence")
            if evidence is None:
                st.info("Evidence was not included for this conflict.")
            elif evidence:
                st.markdown("**Evidence**")
                st.json(evidence)
            else:
                st.info("The analysis service returned no evidence for this conflict.")

            displayed_fields = {
                "conflict_id",
                "category",
                "file_a",
                "file_b",
                "instruction_a",
                "instruction_b",
                "status",
                "verification_status",
                "evidence",
            }
            other_fields = {
                field: value
                for field, value in conflict.items()
                if field not in displayed_fields
            }
            if other_fields:
                st.json(other_fields)

            valid_conflict_id = (
                isinstance(conflict_id, str)
                and bool(conflict_id.strip())
            ) or (
                isinstance(conflict_id, int)
                and not isinstance(conflict_id, bool)
            )
            normalized_conflict_id = str(conflict_id).strip() if valid_conflict_id else None
            duplicate_conflict_id = normalized_conflict_id in duplicate_conflict_ids
            suggestion = next(
                (
                    item
                    for item in suggestions
                    if normalized_conflict_id is not None
                    and str(item.get("conflict_id", "")).strip()
                    == normalized_conflict_id
                ),
                None,
            )
            button_disabled = (
                not can_store_suggestions
                or not valid_conflict_id
                or duplicate_conflict_id
                or suggestion is not None
            )
            if st.button(
                "AI Suggest Repair",
                key=f"ai_suggest_repair_{index}",
                disabled=button_disabled,
                help="Generate an evidence-grounded draft for this conflict. Repository files are not changed.",
            ):
                try:
                    with st.spinner("Evaluating this conflict and its repository evidence..."):
                        generated = generate_repair_suggestion(conflict)
                except RepairGenerationError as error:
                    st.error(f"Could not generate a repair suggestion: {error}")
                else:
                    if generated["abstained"]:
                        st.info(generated["explanation"])
                        st.caption(generated["reasoning"])
                    else:
                        suggestion_id = get_repair_suggestion_id(generated)
                        if suggestion_id is None:
                            st.error("The repair generator returned no stable suggestion ID.")
                        else:
                            suggestion = dict(generated)
                            suggestion["validation"] = validate_repair_draft(generated)
                            suggestion.update(
                                {
                                    "original_path": generated["suggested_file"],
                                    "target_path": generated["suggested_file"],
                                    "proposed_text": generated["replacement_text"],
                                    "diff": generated["unified_diff"],
                                    "evidence": conflict.get("evidence", []),
                                }
                            )
                            suggestions.append(suggestion)
                            st.session_state["repair_suggestions"] = suggestions
                            st.success(
                                "Repair draft created for review. It has not been applied."
                            )

            if not valid_conflict_id:
                st.caption("A conflict ID is required to associate a repair draft with this finding.")
            elif duplicate_conflict_id:
                st.caption("This analysis returned duplicate conflict IDs; repair generation is disabled.")
            elif suggestion is not None:
                st.caption("A repair draft for this conflict is already available below and in Repair Studio.")
                render_conflict_repair_suggestion(suggestion)


def render_conflict_repair_suggestion(suggestion):
    suggestion_id = get_repair_suggestion_id(suggestion)
    if suggestion_id is None:
        st.error("The repair suggestion has no stable ID and cannot be reviewed.")
        return

    with st.container(key=f"conflict_repair_preview_{suggestion_id}"):
        st.markdown("#### AI repair suggestion")
        explanation = get_text_field(suggestion, "explanation")
        if explanation:
            st.text(explanation)
        else:
            st.info("No explanation was returned with this suggestion.")

        suggested_file = get_text_field(suggestion, "suggested_file", "target_path")
        if suggested_file:
            st.markdown("**Proposed correction**")
            st.code(suggested_file)
        replacement_text = get_instruction_text(
            suggestion,
            "replacement_text",
            "proposed_text",
            "proposed_instruction",
        )
        if replacement_text is not None:
            st.code(replacement_text, language="text")

        diff_text = get_text_field(suggestion, "unified_diff", "diff")
        if diff_text:
            st.markdown("**Unified diff preview**")
            st.code(diff_text, language="diff")
        else:
            st.info("No unified diff was returned for this suggestion.")
        render_validation_panel(suggestion)
        render_review_decision(suggestion_id, suggestion.get("validation", {}).get("status") == "passed")

def empty_state(title, description, icon="◇"):
    st.markdown(
        f"""
        <div class="empty-state">
            <div class="empty-icon">{icon}</div>
            <div class="empty-title">{title}</div>
            <div class="empty-copy">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def preview_notice():
    st.markdown(
        '<div class="preview-note"><strong>Illustrative UI preview.</strong> '
        "The sample below is fictional and is not analysis of your repository.</div>",
        unsafe_allow_html=True,
    )


def render_navigation():
    st.session_state.setdefault("active_page", "Overview")
    st.session_state.setdefault("theme_mode", "System")
    legacy_pages = {
        "Upload Repository": "Repository Upload",
        "Suggested Repairs": "Repair Studio",
    }
    active_page = st.session_state["active_page"]
    if active_page in legacy_pages:
        st.session_state["active_page"] = legacy_pages[active_page]

    with st.container(key="top_navigation"):
        brand_col, nav_col, theme_col = st.columns([1.3, 2.55, 1.35], gap="medium")
        with brand_col:
            st.markdown(
                f"""
                <div class="nav-brand">
                    <span class="brand-mark">{line_icon("repository", 21)}</span>
                    <span class="brand-wordmark">Repo<span>Harmony</span></span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with nav_col:
            page = st.selectbox(
                "Workspace navigation",
                PAGES,
                label_visibility="collapsed",
                key="active_page",
            )
        with theme_col:
            st.selectbox(
                "Color theme",
                ("Day", "Night", "System"),
                format_func=lambda mode: {
                    "Day": "☀  Day",
                    "Night": "☾  Night",
                    "System": "▣  System",
                }[mode],
                key="theme_mode",
                help="Choose Day, Night, or follow your system appearance.",
            )
        st.markdown('<div class="nav-rule"></div>', unsafe_allow_html=True)
    return page


def go_to_upload():
    st.session_state["active_page"] = "Repository Upload"


def render_hero_copy():
    st.markdown(
        """
        <div class="hero-brandline">RepoHarmony <span>· Developer workspace</span></div>
        <h1 class="hero-title">Repository clarity,<br><span>thoughtfully engineered.</span></h1>
        <div class="hero-copy">
            Review repository instructions, identify conflicts, and evaluate proposed
            corrections in one workspace.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.button(
        "Upload Repository",
        type="primary",
        key="hero_upload_repository",
        on_click=go_to_upload,
    )
    st.markdown(
        '<div class="hero-microcopy">ZIP upload · Review before applying · No automatic file changes</div>',
        unsafe_allow_html=True,
    )


def render_metrics():
    results = get_analysis_results()
    if results is None:
        cards = (
            ("Instruction files", "Awaiting analysis"),
            ("Potential conflicts", "Awaiting analysis"),
            ("Verified findings", "Not yet reviewed"),
            ("Suggested repairs", "No suggestions yet"),
        )
    else:
        repair_suggestions = results.get("repair_suggestions")
        repair_count = (
            len(repair_suggestions)
            if isinstance(repair_suggestions, list)
            else "Not returned"
        )
        verified_count = results.get("verified_finding_count")
        if type(verified_count) is not int or verified_count < 0:
            verified_count = "Not returned"
        cards = (
            ("Instruction files", str(results["instruction_count"])),
            ("Potential conflicts", str(results["conflict_count"])),
            ("Verified findings", str(verified_count)),
            ("Suggested repairs", str(repair_count)),
        )
    columns = st.columns(4)
    for column, (title, state) in zip(columns, cards):
        with column:
            st.markdown(
                f'<div class="stat-card"><span>{title}</span><strong>{state}</strong></div>',
                unsafe_allow_html=True,
            )


def render_workflow():
    stages = (
        ("extract", "Extraction", "Collect repository instruction sources."),
        ("detect", "Detection", "Compare guidance for potential conflicts."),
        ("verify", "Verification", "Trace findings to supporting files."),
        ("repair", "Repair", "Review proposed corrections before use."),
        ("validate", "Validation", "Check results after a repair."),
    )
    stage_cards = "".join(
        f'<div class="stage-card"><div class="stage-top"><span class="stage-number">{index:02d} / 05</span><span class="line-icon">{line_icon(icon)}</span></div><h3>{title}</h3><p>{description}</p></div>'
        for index, (icon, title, description) in enumerate(stages, start=1)
    )
    st.markdown(
        f'<div class="stage-grid" aria-label="Five-stage analysis workflow">{stage_cards}</div>',
        unsafe_allow_html=True,
    )


def render_features():
    features = (
        ("structure", "Repository overview", "Bring instruction sources and repository context into one focused workspace."),
        ("detect", "Intelligent conflict analysis", "Compare overlapping agent guidance and review potential incompatibilities."),
        ("verify", "Evidence-first insights", "Keep supporting files and explanations alongside each candidate finding."),
        ("human", "Human-reviewed repairs", "Inspect unified diffs and choose what to approve. Files are never changed automatically."),
    )
    feature_cards = "".join(
        f'<article class="feature-card"><div class="feature-icon">{line_icon(icon, 20)}</div><h3>{title}</h3><p>{description}</p></article>'
        for icon, title, description in features
    )
    st.markdown(
        f'<div class="feature-grid">{feature_cards}</div>',
        unsafe_allow_html=True,
    )


def render_upload():
    section_heading(
        "Upload Repository",
        "Upload your repository ZIP to prepare it for intelligent analysis.",
    )
    upload_column, support_column = st.columns([1.45, .85], gap="large")
    with upload_column:
        with st.container(key="upload_panel"):
            st.markdown(
                f'<div class="upload-icon">{line_icon("upload", 24)}</div>'
                '<div class="upload-panel-title">Repository archive</div>'
                '<div class="upload-panel-copy">Choose a ZIP file to prepare your repository for analysis. '
                "The archive is validated before it can be submitted.</div>",
                unsafe_allow_html=True,
            )
            widget_file = st.file_uploader(
                "Repository ZIP",
                type=["zip"],
                key="repository_zip",
                on_change=sync_uploaded_file_state,
                help="Choose a .zip archive. The selected file is validated before analysis.",
            )
            uploaded_file = widget_file or st.session_state.get("repository_upload_file")
            st.caption("Accepted format: .zip")

            valid_archive = False
            validation_message = ""
            if uploaded_file is not None:
                valid_archive, validation_message = validate_zip_file(uploaded_file)
                if valid_archive:
                    st.success("ZIP file received successfully.")
                    with st.container(key="uploaded_file_preview"):
                        icon_column, file_column, status_column = st.columns(
                            [.55, 2.1, 1.25],
                        )
                        with icon_column:
                            st.markdown(
                                f'<div class="uploaded-file-icon">{line_icon("zip", 21)}</div>',
                                unsafe_allow_html=True,
                            )
                        safe_filename = html.escape(uploaded_file.name, quote=True)
                        with file_column:
                            st.markdown(
                                f'<div class="uploaded-file-name" title="{safe_filename}">{safe_filename}</div>'
                                f'<div class="uploaded-file-size">{format_file_size(uploaded_file.size)}</div>',
                                unsafe_allow_html=True,
                            )
                        with status_column:
                            st.markdown(
                                '<span class="ready-badge">● Ready for analysis</span>',
                                unsafe_allow_html=True,
                            )

                else:
                    st.error(validation_message)
            else:
                st.caption("No repository uploaded yet. Select a ZIP archive to continue.")

            analysis_status = st.session_state.get("analysis_status", "idle")
            analyze_clicked = st.button(
                "Analyze Repository",
                type="primary",
                key="analyze_repository",
                disabled=not valid_archive or analysis_status == "running",
                help="Submit this validated ZIP for repository analysis.",
            )
            if analyze_clicked and valid_archive:
                with st.spinner("Sending the repository to the analysis service..."):
                    analyze_repository(uploaded_file)

            analysis_status = st.session_state.get("analysis_status", "idle")
            if analysis_status == "succeeded":
                results = get_analysis_results()
                if results is not None:
                    st.success("Repository analyzed successfully.")
                    render_analysis_counts(results)
                    render_instruction_records(results.get("instructions"))
                    st.markdown("#### Returned conflicts")
                    render_conflict_records(results["conflicts"])
            elif analysis_status == "failed":
                st.error(
                    "Analysis failed. Check that the FastAPI service is running, "
                    "then retry."
                )
                st.caption(st.session_state.get("analysis_error", "No error details returned."))

    with support_column:
        with st.container(key="instruction_support"):
            st.markdown(
                '<div class="support-heading">Supported Instruction Files</div>'
                '<div class="support-copy">These files contain repository-specific instructions '
                "when supported by the analysis logic.</div>",
                unsafe_allow_html=True,
            )
            instruction_paths = (
                "AGENTS.md",
                "CLAUDE.md",
                ".github/copilot-instructions.md",
            )
            for path in instruction_paths:
                st.markdown(
                    f'<div class="instruction-path">{line_icon("repository", 16)}'
                    f"<code>{html.escape(path)}</code></div>",
                    unsafe_allow_html=True,
                )
            st.markdown(
                '<div class="backend-note">Instruction-file detection depends on the connected '
                "analysis service. Repository contents are sent to the local analysis API only "
                "when you select Analyze Repository.</div>",
                unsafe_allow_html=True,
            )


def render_overview():
    with st.container(key="cinematic_hero"):
        render_hero_copy()
    st.checkbox(
        "Show illustrative UI preview",
        key="show_demo_preview",
        help="Display clearly labeled fictional examples when analysis results are unavailable.",
    )
    st.markdown('<div class="hero-divider"></div>', unsafe_allow_html=True)
    render_metrics()
    section_heading(
        "How RepoHarmony Works",
        "A transparent path from repository upload to verified, reviewable results.",
    )
    render_workflow()
    section_heading(
        "Built for Developer Clarity",
        "Designed to make instruction conflicts easier to understand and safer to resolve.",
    )
    render_features()
    render_upload()


def render_conflict_analysis():
    section_heading(
        "Conflict analysis",
        "Review detected instruction pairs, their severity, and their resolution status.",
    )
    results = get_analysis_results()
    if results is not None:
        render_analysis_counts(results)
        render_instruction_records(results.get("instructions"))
        st.markdown("#### Detected conflicts")
        render_conflict_records(results["conflicts"])
        return

    if not st.session_state.get("show_demo_preview"):
        empty_state(
            "No conflict analysis yet",
            "Upload a repository and run analysis to see findings here.",
            "⌕",
        )
        return

    preview_notice()
    st.markdown(
        '<span class="status-badge badge-red">● High severity</span> '
        '<span class="status-badge badge-amber">◷ Needs verification</span>',
        unsafe_allow_html=True,
    )
    st.markdown("#### Illustrative conflict · Build tooling")
    left, right = st.columns(2)
    with left:
        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Instruction A <span class="status-badge badge-blue">.github/copilot-instructions.md</span></div>
                <div class="panel-copy">“Use Poetry to install dependencies and run the test suite.”</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Instruction B <span class="status-badge badge-blue">AGENTS.md</span></div>
                <div class="panel-copy">“Use pip with requirements.txt for local development and tests.”</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.caption("Illustrative explanation: these examples prescribe different dependency workflows.")


def render_evidence():
    section_heading(
        "Evidence verification",
        "Trace each finding to repository context before proposing a correction.",
    )
    results = get_analysis_results()
    if results is not None:
        evidence = results.get("evidence")
        evidence_records = []
        if evidence is not None:
            evidence_records.append(("Repository evidence", evidence))

        for conflict in results["conflicts"]:
            if not isinstance(conflict, dict):
                continue
            conflict_id = conflict.get("conflict_id")
            for field in (
                "evidence",
                "supporting_evidence",
                "evidence_files",
                "verified_evidence",
            ):
                if field in conflict:
                    label = (
                        f"Conflict {conflict_id} · {field}"
                        if conflict_id is not None
                        else field
                    )
                    evidence_records.append((label, conflict[field]))

        if not evidence_records:
            empty_state(
                "No evidence returned",
                "The completed analysis response did not include repository evidence.",
                "⌕",
            )
            return

        for label, record in evidence_records:
            with st.expander(str(label)):
                st.json(record)
        return

    if not st.session_state.get("show_demo_preview"):
        empty_state(
            "Evidence will appear here",
            "Verified source paths and explanations require a completed repository analysis.",
            "⌕",
        )
        return

    preview_notice()
    st.markdown("#### Illustrative supporting files")
    rows = (
        (
            "📄  pyproject.toml",
            "Defines Poetry project metadata and dependency groups.",
            "Supports a Poetry-based workflow.",
        ),
        (
            "📄  requirements.txt",
            "Lists pip-installable packages for this example.",
            "Supports a pip-based workflow.",
        ),
    )
    for name, explanation, relevance in rows:
        st.markdown(
            f"""
            <div class="file-row">
                <strong>{name}</strong><br>
                <span class="file-row-copy">{explanation}</span><br>
                <span class="file-row-relevance">{relevance}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def get_repair_suggestion_id(suggestion):
    suggestion_id = suggestion.get("suggestion_id")
    if suggestion_id is None:
        suggestion_id = suggestion.get("id")
    if isinstance(suggestion_id, str) and suggestion_id.strip():
        return suggestion_id.strip()
    return None


def load_repair_suggestions():
    """Read backend-provided suggestions without manufacturing a fallback result."""
    suggestions = st.session_state.get("repair_suggestions", [])
    if suggestions is None:
        return [], None
    if not isinstance(suggestions, list):
        return [], "Repair suggestions must be provided as a list."
    if any(not isinstance(item, dict) for item in suggestions):
        return [], "A repair suggestion has an invalid data format."

    identifiers = [get_repair_suggestion_id(item) for item in suggestions]
    if any(identifier is None for identifier in identifiers):
        return [], "Each repair suggestion must include a stable suggestion ID."
    if len(set(identifiers)) != len(identifiers):
        return [], "Repair suggestion IDs must be unique."
    return suggestions, None


def get_text_field(data, *keys):
    for key in keys:
        value = data.get(key)
        if isinstance(value, str) and value:
            return value
    return None


def get_instruction_text(data, *keys):
    for key in keys:
        value = data.get(key)
        if isinstance(value, str):
            return value
    return None


def get_line_reference(data, start_keys, end_keys, text=None):
    start = next(
        (
            data[key]
            for key in start_keys
            if isinstance(data.get(key), int)
            and not isinstance(data.get(key), bool)
            and data[key] > 0
        ),
        None,
    )
    if start is None:
        return None

    end = next(
        (
            data[key]
            for key in end_keys
            if isinstance(data.get(key), int)
            and not isinstance(data.get(key), bool)
            and data[key] >= start
        ),
        None,
    )
    if end is None and isinstance(text, str):
        end = start + max(len(text.splitlines()) - 1, 0)
    if end is None or end == start:
        return f"Line {start}"
    return f"Lines {start}–{end}"


def get_review_decisions():
    decisions = st.session_state.get("repair_review_decisions", {})
    if not isinstance(decisions, dict):
        return None
    return decisions


def record_repair_decision(suggestion_id, decision):
    decisions = get_review_decisions()
    if decisions is None or decision not in ("Approved", "Rejected"):
        return
    updated_decisions = dict(decisions)
    updated_decisions[suggestion_id] = decision
    st.session_state["repair_review_decisions"] = updated_decisions


def render_repair_generation_state():
    generation_status = st.session_state.get("repair_generation_status", "idle")
    if generation_status == "generating":
        progress = st.session_state.get("repair_generation_progress")
        if (
            isinstance(progress, (int, float))
            and not isinstance(progress, bool)
            and 0 <= progress <= 100
        ):
            st.progress(
                progress / 100,
                text=f"Backend-reported progress: {progress:g}%",
            )
        else:
            st.markdown(
                '<div class="repair-progress" role="status">'
                '<span class="repair-progress-spinner" aria-hidden="true"></span>'
                "The backend reports that repair suggestions are being generated."
                "</div>",
                unsafe_allow_html=True,
            )
        return True

    if generation_status == "failed":
        st.error("Repair suggestion generation failed.")
        error_message = st.session_state.get("repair_generation_error")
        if isinstance(error_message, str) and error_message:
            st.text(error_message)
        st.caption("Retry is unavailable because no backend retry action is configured.")
        return True
    return False


def render_repair_header(suggestion):
    st.markdown(
        f"""
        <div class="repair-header">
            <div class="repair-header-icon">{line_icon("repair", 23)}</div>
            <div>
                <div class="repair-context">AI-ASSISTED REPOSITORY REPAIR</div>
                <h1>Repair Studio</h1>
                <p>Review proposed instruction corrections with evidence, validation, and explicit approval.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    repository_name = get_text_field(suggestion, "repository_name")
    if repository_name is None:
        repository_name = get_text_field(st.session_state, "repository_name")
    conflict_id = suggestion.get("conflict_id")
    if conflict_id is None:
        conflict_id = st.session_state.get(
            "selected_conflict_id",
            st.session_state.get("active_conflict_id"),
        )
    suggestion_id = get_repair_suggestion_id(suggestion)

    meta = []
    if repository_name:
        meta.append(f"Repository: {repository_name}")
    if conflict_id is not None and conflict_id != "":
        meta.append(f"Conflict: {conflict_id}")
    if suggestion_id:
        meta.append(f"Suggestion: {suggestion_id}")
    if meta:
        st.text("  ·  ".join(meta))


def render_instruction_panel(title, path, text, line_reference, kind):
    badge_class = "repair-badge-neutral" if kind == "original" else "repair-badge-proposed"
    badge_text = "Original" if kind == "original" else "Proposed Change"
    with st.container(key=f"repair_instruction_{kind}"):
        st.markdown(
            f"""
            <div class="repair-panel-heading">
                <span class="repair-panel-title">{title}</span>
                <span class="repair-badge {badge_class}">{badge_text}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if path:
            st.markdown('<div class="repair-path-label">File path</div>', unsafe_allow_html=True)
            st.code(path)
        if line_reference:
            st.caption(line_reference)
        if isinstance(text, str):
            if text:
                st.code(text, language="text", line_numbers=bool(line_reference))
            else:
                st.info("The instruction text is empty.")
        else:
            empty_state("Instruction unavailable", "No instruction text was returned for this side of the comparison.")


def render_instruction_comparison(suggestion):
    section_heading(
        "Instruction Comparison",
        "Review the source instruction beside the proposed correction.",
    )
    original_text = get_instruction_text(
        suggestion,
        "original_text",
        "original_instruction",
        "original_instruction_text",
    )
    proposed_text = get_instruction_text(
        suggestion,
        "proposed_text",
        "proposed_instruction",
        "corrected_instruction",
        "corrected_instruction_text",
    )
    original_path = get_text_field(suggestion, "original_path", "source_path", "source_file_path")
    target_path = get_text_field(
        suggestion,
        "target_path",
        "target_file",
        "target_file_path",
        "file_path",
    )
    original_lines = get_line_reference(
        suggestion,
        ("original_start_line", "source_start_line", "original_line_start", "line_start"),
        ("original_end_line", "source_end_line", "original_line_end", "line_end"),
        original_text,
    )
    proposed_lines = get_line_reference(
        suggestion,
        ("proposed_start_line", "target_start_line", "target_line_start", "proposed_line_start"),
        ("proposed_end_line", "target_end_line", "target_line_end", "proposed_line_end"),
        proposed_text,
    )
    original_col, proposed_col = st.columns(2, gap="large")
    with original_col:
        render_instruction_panel(
            "Original Instruction",
            original_path,
            original_text,
            original_lines,
            "original",
        )
    with proposed_col:
        render_instruction_panel(
            "Proposed Correction",
            target_path,
            proposed_text,
            proposed_lines,
            "proposed",
        )


def build_unified_diff(suggestion):
    original_text = get_instruction_text(
        suggestion,
        "original_text",
        "original_instruction",
        "original_instruction_text",
    )
    proposed_text = get_instruction_text(
        suggestion,
        "proposed_text",
        "proposed_instruction",
        "corrected_instruction",
        "corrected_instruction_text",
    )
    if not isinstance(original_text, str) or not isinstance(proposed_text, str):
        return None
    if original_text == proposed_text:
        return None

    original_path = get_text_field(
        suggestion,
        "original_path",
        "source_path",
        "source_file_path",
    ) or "original instruction"
    target_path = get_text_field(
        suggestion,
        "target_path",
        "target_file",
        "target_file_path",
        "file_path",
    ) or "proposed instruction"
    return "".join(
        difflib.unified_diff(
            original_text.splitlines(keepends=True),
            proposed_text.splitlines(keepends=True),
            fromfile=f"a/{original_path}",
            tofile=f"b/{target_path}",
            lineterm="\n",
        )
    )


def render_change_preview(suggestion):
    section_heading(
        "Change Preview",
        "Read-only unified diff generated from the returned instruction text or backend diff.",
    )
    backend_diff = suggestion.get("diff")
    if backend_diff is None:
        backend_diff = suggestion.get("unified_diff")
    if isinstance(backend_diff, str) and backend_diff:
        diff_text = backend_diff
    else:
        if backend_diff is not None and not isinstance(backend_diff, str):
            st.warning("The backend diff was not text; using the instruction text when available.")
        diff_text = build_unified_diff(suggestion)

    if diff_text:
        with st.container(key="repair_diff_preview"):
            st.code(diff_text, language="diff")
    else:
        empty_state(
            "No change preview available",
            "A diff requires a backend-provided patch or distinct original and proposed instruction text.",
            "≋",
        )


def render_repair_explanation(suggestion):
    section_heading(
        "Why This Correction?",
        "Review the returned explanation and reasoning before deciding.",
    )
    explanation = get_text_field(suggestion, "explanation", "reason", "ai_explanation")
    reasoning = get_text_field(suggestion, "reasoning")
    with st.container(key="repair_explanation"):
        st.markdown(
            f'<div class="repair-panel-title">{line_icon("verify", 17)} &nbsp; AI correction explanation</div>',
            unsafe_allow_html=True,
        )
        if explanation:
            st.text(explanation)
        else:
            st.info("No explanation was provided with this suggestion.")
        if reasoning:
            st.markdown("**Reasoning**")
            st.text(reasoning)


def render_supporting_evidence(suggestion):
    evidence = suggestion.get("evidence")
    if evidence is None:
        evidence = suggestion.get("supporting_evidence")
    with st.expander("Supporting Evidence", expanded=False):
        if evidence is None or evidence == []:
            empty_state(
                "No supporting evidence available",
                "The backend did not return repository evidence for this suggestion.",
            )
            return
        if not isinstance(evidence, list):
            st.error("Supporting evidence must be provided as a list.")
            return

        for index, item in enumerate(evidence, start=1):
            if not isinstance(item, dict):
                st.error(f"Evidence item {index} has an invalid data format.")
                continue
            path = get_text_field(item, "path", "file_path", "source_path")
            description = get_text_field(item, "description")
            excerpt = get_instruction_text(item, "excerpt", "instruction_text")
            conflict_id = item.get("conflict_id")
            related_conflicts = item.get("related_conflict_ids")
            line_reference = get_line_reference(
                item,
                ("line_start", "start_line"),
                ("line_end", "end_line"),
                excerpt,
            )

            if index > 1:
                st.divider()
            if path:
                st.markdown("**Source file**")
                st.code(path)
            if line_reference:
                st.caption(line_reference)
            if conflict_id is not None and conflict_id != "":
                st.caption(f"Related conflict: {conflict_id}")
            if isinstance(related_conflicts, list) and related_conflicts:
                st.text(
                    "Related conflicts: "
                    + ", ".join(str(value) for value in related_conflicts)
                )
            if description:
                st.text(description)
            if excerpt is not None:
                st.markdown("**Relevant excerpt**")
                st.code(excerpt, language="text", line_numbers=bool(line_reference))
            if not any((path, description, excerpt)):
                st.info("This evidence entry contains no displayable details.")


def render_validation_panel(suggestion):
    section_heading("Validation", "Validation state and checks returned by the backend.")
    validation = suggestion.get("validation")
    if validation is None:
        validation = suggestion.get("validation_result")
    if not isinstance(validation, dict):
        if validation is not None:
            st.warning("The backend validation result was not an object.")
        validation = {}
    if "status" not in validation:
        backend_status = suggestion.get("validation_status")
        if isinstance(backend_status, str):
            validation = dict(validation)
            validation["status"] = backend_status

    raw_status = validation.get("status")
    status_map = {
        "not_validated": ("Not Validated", "repair-badge-neutral"),
        "pending": ("Validation Pending", "repair-badge-pending"),
        "validation_pending": ("Validation Pending", "repair-badge-pending"),
        "passed": ("Passed", "repair-badge-approved"),
        "needs_review": ("Needs Review", "repair-badge-review"),
        "failed": ("Failed", "repair-badge-failed"),
    }
    unknown_status = False
    if isinstance(raw_status, str):
        normalized_status = raw_status.casefold().replace(" ", "_").replace("-", "_")
        if normalized_status in status_map:
            label, badge_class = status_map[normalized_status]
        else:
            label, badge_class = "Not Validated", "repair-badge-neutral"
            unknown_status = True
    else:
        label, badge_class = "Not Validated", "repair-badge-neutral"

    with st.container(key="repair_validation"):
        st.markdown(
            f'<span class="repair-badge {badge_class}">{label}</span>',
            unsafe_allow_html=True,
        )
        if unknown_status:
            st.warning("The backend returned an unrecognized validation status.")
            st.text(raw_status)
        message = get_text_field(validation, "message", "summary")
        if message is None:
            message = get_text_field(suggestion, "validation_message")
        if message:
            st.text(message)
        checks = validation.get("checks", [])
        if checks:
            if not isinstance(checks, list):
                st.error("Validation checks must be provided as a list.")
            else:
                for check in checks:
                    if isinstance(check, str):
                        st.text(check)
                    elif isinstance(check, dict):
                        name = get_text_field(check, "name", "label")
                        check_status = get_text_field(check, "status")
                        check_message = get_text_field(check, "message")
                        details = " · ".join(
                            value for value in (name, check_status, check_message) if value
                        )
                        if details:
                            st.text(details)
                    else:
                        st.error("A validation check has an invalid data format.")


def render_review_decision(suggestion_id, validation_passed=False):
    section_heading(
        "Review Decision",
        "Choose whether to accept or reject this suggestion. You can revise the decision later.",
    )
    with st.container(key=f"repair_decision_{suggestion_id}"):
        st.markdown(
            '<div class="repair-notice">Approval records your decision for this session. '
            "Repository files remain unchanged.</div>",
            unsafe_allow_html=True,
        )
        approve_col, reject_col = st.columns(2, gap="medium")
        with approve_col:
            st.button(
                "Approve Suggestion",
                type="primary",
                disabled=not validation_passed,
                key=f"approve_repair_suggestion_{suggestion_id}",
                on_click=record_repair_decision,
                args=(suggestion_id, "Approved"),
            )
        with reject_col:
            st.button(
                "Reject Suggestion",
                key=f"reject_repair_suggestion_{suggestion_id}",
                on_click=record_repair_decision,
                args=(suggestion_id, "Rejected"),
            )

        decision = st.session_state.get("repair_review_decisions", {}).get(suggestion_id)
        if decision == "Approved":
            st.success("Review recorded: Approved. The repository has not been changed.")
        elif decision == "Rejected":
            st.info("Review recorded: Rejected. The repository has not been changed.")
        else:
            st.markdown(
                '<span class="repair-badge repair-badge-pending">Pending Review</span>',
                unsafe_allow_html=True,
            )


def render_repair_generation_control(suggestions):
    results = get_analysis_results()
    if results is None:
        return False

    conflicts = results.get("conflicts")
    if not isinstance(conflicts, list):
        st.error("The analysis response did not contain a valid conflicts list.")
        return True
    if not conflicts:
        return False

    conflicts_by_id = {}
    for conflict in conflicts:
        if not isinstance(conflict, dict):
            continue
        raw_id = conflict.get("conflict_id")
        if isinstance(raw_id, str) and raw_id.strip():
            conflict_id = raw_id.strip()
        elif isinstance(raw_id, int) and not isinstance(raw_id, bool):
            conflict_id = str(raw_id)
        else:
            continue
        if conflict_id in conflicts_by_id:
            st.error("The analysis response contains duplicate conflict IDs.")
            return True
        conflicts_by_id[conflict_id] = conflict

    conflict_ids = list(conflicts_by_id)
    if not conflict_ids:
        st.error("No detected conflicts have a usable conflict ID.")
        return True
    if st.session_state.get("repair_conflict_selection") not in conflicts_by_id:
        st.session_state["repair_conflict_selection"] = conflict_ids[0]

    section_heading(
        "Create a Repair Draft",
        "Ask Gemini to evaluate one detected conflict using its repository evidence.",
    )
    st.caption(
        "The selected conflict and its evidence are sent to Gemini when you generate a draft. "
        "Repository files are never changed."
    )

    def conflict_label(conflict_id):
        conflict = conflicts_by_id[conflict_id]
        category = get_text_field(conflict, "category")
        file_a = get_text_field(conflict, "file_a")
        file_b = get_text_field(conflict, "file_b")
        details = [conflict_id]
        if category:
            details.append(category)
        if file_a or file_b:
            details.append(" / ".join(path for path in (file_a, file_b) if path))
        return " · ".join(details)

    selected_id = st.selectbox(
        "Conflict to review",
        conflict_ids,
        format_func=conflict_label,
        key="repair_conflict_selection",
    )
    already_generated = any(
        str(item.get("conflict_id", "")).strip() == selected_id
        for item in suggestions
    )
    if already_generated:
        st.caption("A repair draft for this conflict is already available for review.")
    if not st.button(
        "Generate AI Repair Draft",
        type="primary",
        key="generate_ai_repair_draft",
        disabled=already_generated,
    ):
        return True

    try:
        with st.spinner("Evaluating the conflict and repository evidence..."):
            generated = generate_repair_suggestion(conflicts_by_id[selected_id])
    except RepairGenerationError as error:
        st.error(f"Could not generate a repair draft: {error}")
        return True

    if generated["abstained"]:
        st.info(generated["explanation"])
        st.caption(generated["reasoning"])
        return True

    suggestion_id = get_repair_suggestion_id(generated)
    existing_ids = {get_repair_suggestion_id(item) for item in suggestions}
    if suggestion_id in existing_ids:
        st.info("This repair draft is already available in the Repair Studio.")
        return True

    suggestion = dict(generated)
    suggestion["validation"] = validate_repair_draft(generated)
    suggestion.update(
        {
            "original_path": generated["suggested_file"],
            "target_path": generated["suggested_file"],
            "proposed_text": generated["replacement_text"],
            "diff": generated["unified_diff"],
            "evidence": conflicts_by_id[selected_id].get("evidence", []),
        }
    )
    suggestions.append(suggestion)
    st.session_state["repair_suggestions"] = suggestions
    st.success("Draft created for review. It has not been applied to the repository.")
    return True


def render_repairs():
    st.markdown(
        f"""
        <div class="repair-header">
            <div class="repair-header-icon">{line_icon("repair", 23)}</div>
            <div>
                <div class="repair-context">AI-ASSISTED REPOSITORY REPAIR</div>
                <h1>Repair Studio</h1>
                <p>Review proposed instruction corrections with evidence, validation, and explicit approval.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    suggestions, error = load_repair_suggestions()
    if error:
        st.error(error)
        return
    if not suggestions:
        if render_repair_generation_state():
            return
    generation_control_rendered = render_repair_generation_control(suggestions)
    if not suggestions:
        if generation_control_rendered:
            return
        results = get_analysis_results()
        if results is None:
            empty_state(
                "Analyze a Repository First",
                "Run repository analysis to choose a detected conflict for an evidence-grounded repair draft.",
                line_icon("repair", 18),
            )
        else:
            empty_state(
                "No Conflicts to Repair",
                "The latest analysis did not return any conflicts for the Repair Studio.",
                line_icon("repair", 18),
            )
        return

    decisions = get_review_decisions()
    if decisions is None:
        st.error("Review decision state is invalid. No decision was changed.")
        return
    if "repair_review_decisions" not in st.session_state:
        st.session_state["repair_review_decisions"] = {}
        decisions = st.session_state["repair_review_decisions"]

    suggestion_ids = [get_repair_suggestion_id(item) for item in suggestions]
    suggestions_by_id = dict(zip(suggestion_ids, suggestions))
    if len(suggestions) > 1:
        if st.session_state.get("selected_repair_suggestion_id") not in suggestions_by_id:
            st.session_state["selected_repair_suggestion_id"] = suggestion_ids[0]

        def suggestion_label(suggestion_id):
            item = suggestions_by_id[suggestion_id]
            conflict_id = item.get("conflict_id")
            target_path = get_text_field(
                item,
                "target_path",
                "target_file",
                "target_file_path",
                "file_path",
            )
            decision = decisions.get(suggestion_id, "Pending Review")
            parts = [suggestion_id]
            if conflict_id is not None:
                parts.append(f"Conflict {conflict_id}")
            if target_path:
                parts.append(target_path)
            parts.append(decision)
            return " · ".join(parts)

        selected_id = st.selectbox(
            "Repair suggestion",
            suggestion_ids,
            format_func=suggestion_label,
            key="selected_repair_suggestion_id",
        )
    else:
        selected_id = suggestion_ids[0]

    suggestion = suggestions_by_id[selected_id]
    render_repair_header(suggestion)
    decision = decisions.get(selected_id, "Pending Review")
    badge_class = {
        "Approved": "repair-badge-approved",
        "Rejected": "repair-badge-rejected",
    }.get(decision, "repair-badge-pending")
    st.markdown(
        f'<span class="repair-badge {badge_class}">{decision}</span>',
        unsafe_allow_html=True,
    )
    render_instruction_comparison(suggestion)
    render_change_preview(suggestion)
    render_repair_explanation(suggestion)
    render_supporting_evidence(suggestion)
    render_validation_panel(suggestion)
    render_review_decision(selected_id, suggestion.get("validation", {}).get("status") == "passed")


def render_validation():
    section_heading(
        "Validation results",
        "Review static validation results for drafts in this session.",
    )
    suggestions = st.session_state.get("repair_suggestions", [])
    if not suggestions:
        empty_state(
            "Validation has not run",
            "Generate a repair draft to request static validation.",
            "✓",
        )
        return
    for suggestion in suggestions:
        st.markdown(f"**Conflict {suggestion.get('conflict_id', 'Unknown')}**")
        render_validation_panel(suggestion)
    st.caption("Static checks only. No repository tests were executed.")


def main():
    page = render_navigation()
    if page == "Overview":
        render_overview()
    elif page == "Repository Upload":
        render_upload()
    elif page == "Conflict Analysis":
        render_conflict_analysis()
    elif page == "Evidence Verification":
        render_evidence()
    elif page == "Repair Studio":
        render_repairs()
    elif page == "Validation Results":
        render_validation()

    st.markdown(
        '<div class="footer">RepoHarmony · AI Coding-Agent Instruction Verification</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

"""
AgroScan AI - Premium SaaS UI Components & Styling System
Provides:
- Modern CSS design system (Forest green, emerald, soft mint, off-white, sleek typography)
- Enterprise Top Navigation Bar
- Compact Hero Section
- Color-coded Severity Status Badges
- 5-Pillar Farmer Diagnostic Card (A, B, C, D, E Questions)
- Modern Metric Cards with Progress Indicators
"""

import streamlit as st
from typing import Dict, Any, Optional

def inject_custom_styles():
    """Injects high-end, responsive CSS styling for an Enterprise AgriTech SaaS look."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');
        
        :root {
            --forest-900: #064e3b;
            --forest-800: #065f46;
            --forest-700: #047857;
            --emerald-600: #059669;
            --emerald-500: #10b981;
            --emerald-400: #34d399;
            --mint-100: #d1fae5;
            --mint-50: #ecfdf5;
            --slate-900: #0f172a;
            --slate-800: #1e293b;
            --slate-700: #334155;
            --slate-600: #475569;
            --slate-500: #64748b;
            --slate-200: #e2e8f0;
            --slate-100: #f1f5f9;
            --slate-50: #f8fafc;
            --bg-page: #f8faf9;
            --card-shadow: 0 4px 20px -2px rgba(16, 24, 40, 0.05), 0 1px 3px rgba(16, 24, 40, 0.03);
            --card-shadow-hover: 0 12px 30px -4px rgba(16, 185, 129, 0.12), 0 4px 10px -2px rgba(16, 24, 40, 0.04);
        }

        /* Global Font & Viewport */
        html, body, [class*="css"], [class*="st-"] {
            font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', -apple-system, sans-serif;
            color: var(--slate-800);
        }

        .stApp {
            background-color: var(--bg-page);
            background-image: 
                radial-gradient(at 0% 0%, rgba(16, 185, 129, 0.04) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(4, 120, 87, 0.03) 0px, transparent 50%);
        }

        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 3.5rem !important;
            max-width: 1220px !important;
        }

        /* Hide Streamlit default clutter */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header[data-testid="stHeader"] {background: transparent;}

        /* Top Navigation Header */
        .top-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #ffffff;
            border: 1px solid var(--slate-200);
            border-radius: 16px;
            padding: 14px 22px;
            margin-bottom: 20px;
            box-shadow: var(--card-shadow);
        }

        .nav-left {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .nav-logo-box {
            width: 44px;
            height: 44px;
            background: linear-gradient(135deg, var(--forest-800) 0%, var(--emerald-500) 100%);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.4rem;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
        }

        .nav-brand-title {
            font-size: 1.3rem;
            font-weight: 800;
            color: var(--forest-900);
            letter-spacing: -0.5px;
            line-height: 1.2;
        }

        .nav-brand-tag {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--slate-500);
        }

        .nav-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: var(--mint-50);
            border: 1px solid var(--mint-100);
            color: var(--forest-800);
            font-size: 0.8rem;
            font-weight: 700;
            padding: 6px 14px;
            border-radius: 20px;
        }

        .pulse-dot {
            width: 8px;
            height: 8px;
            background: var(--emerald-500);
            border-radius: 50%;
            display: inline-block;
            box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.25);
            animation: pulse-ring 2s infinite;
        }

        @keyframes pulse-ring {
            0% { transform: scale(0.9); opacity: 0.8; }
            50% { transform: scale(1.3); opacity: 1; }
            100% { transform: scale(0.9); opacity: 0.8; }
        }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(135deg, #09392b 0%, #115e44 60%, #168058 100%);
            border-radius: 18px;
            padding: 30px 32px;
            color: #ffffff;
            margin-bottom: 24px;
            box-shadow: 0 10px 28px rgba(6, 78, 59, 0.2);
            position: relative;
            overflow: hidden;
        }

        .hero-banner::after {
            content: "";
            position: absolute;
            right: -60px;
            bottom: -60px;
            width: 240px;
            height: 240px;
            background: radial-gradient(circle, rgba(52, 211, 153, 0.18) 0%, transparent 70%);
            border-radius: 50%;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.22);
            color: #d1fae5;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.8px;
            padding: 5px 12px;
            border-radius: 20px;
            text-transform: uppercase;
            margin-bottom: 12px;
            backdrop-filter: blur(8px);
        }

        .hero-title {
            color: #ffffff !important;
            font-size: 2.1rem;
            font-weight: 800;
            margin: 0 0 8px 0;
            letter-spacing: -0.6px;
            line-height: 1.25;
        }

        .hero-subtitle {
            color: #d1fae5;
            font-size: 1.02rem;
            font-weight: 500;
            margin: 0;
            max-width: 760px;
            line-height: 1.5;
        }

        /* Modern Tabs Navigation */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background: #ffffff;
            padding: 6px 8px;
            border-radius: 14px;
            border: 1px solid var(--slate-200);
            box-shadow: var(--card-shadow);
            margin-bottom: 20px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px;
            padding: 8px 18px;
            font-size: 0.95rem;
            font-weight: 700;
            color: var(--slate-600);
            border: none !important;
            background: transparent;
            transition: all 0.2s ease;
        }

        .stTabs [data-baseweb="tab"]:hover {
            color: var(--forest-800);
            background: var(--mint-50);
        }

        .stTabs [aria-selected="true"] {
            background: var(--mint-100) !important;
            color: var(--forest-900) !important;
        }

        /* Modern SaaS Card & Streamlit Native Border Container Polish */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #ffffff !important;
            border: 1px solid var(--slate-200) !important;
            border-radius: 16px !important;
            padding: 22px 24px !important;
            margin-bottom: 20px !important;
            box-shadow: var(--card-shadow) !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }

        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            box-shadow: var(--card-shadow-hover) !important;
        }

        .saas-card {
            background: #ffffff;
            border: 1px solid var(--slate-200);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: var(--card-shadow);
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .saas-card:hover {
            box-shadow: var(--card-shadow-hover);
        }

        .card-header-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 18px;
            padding-bottom: 12px;
            border-bottom: 1px solid var(--slate-200);
        }

        .card-header-title {
            font-size: 1.15rem;
            font-weight: 800;
            color: var(--slate-900);
            display: flex;
            align-items: center;
            gap: 8px;
        }

        /* Primary Action Button */
        .stButton button[kind="primary"], .stButton button[data-testid="baseButton-primary"] {
            background: linear-gradient(135deg, var(--forest-800) 0%, var(--emerald-600) 100%) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 1.02rem !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 12px 28px !important;
            box-shadow: 0 4px 14px rgba(5, 150, 105, 0.35) !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }

        .stButton button[kind="primary"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 22px rgba(5, 150, 105, 0.45) !important;
            background: linear-gradient(135deg, var(--forest-900) 0%, var(--forest-700) 100%) !important;
        }

        /* Uploader Area Polish */
        [data-testid="stFileUploadDropzone"] {
            background: #ffffff !important;
            border: 2px dashed #6ee7b7 !important;
            border-radius: 16px !important;
            padding: 26px 20px !important;
            transition: all 0.2s ease !important;
        }

        [data-testid="stFileUploadDropzone"]:hover {
            border-color: var(--emerald-500) !important;
            background: var(--mint-50) !important;
        }

        /* Severity Badges */
        .sev-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 7px 18px;
            border-radius: 24px;
            font-weight: 700;
            font-size: 0.92rem;
            letter-spacing: 0.2px;
        }

        .sev-mild {
            background: #dcfce7;
            color: #166534;
            border: 1px solid #86efac;
        }

        .sev-moderate {
            background: #ffedd5;
            color: #9a3412;
            border: 1px solid #fdba74;
        }

        .sev-severe {
            background: #fee2e2;
            color: #991b1b;
            border: 1px solid #fca5a5;
        }

        /* Metric Dashboard Cards */
        .metric-card {
            background: #ffffff;
            border: 1px solid var(--slate-200);
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: var(--card-shadow);
            transition: all 0.2s ease;
        }

        .metric-card:hover {
            transform: translateY(-2px);
            border-color: var(--emerald-400);
            box-shadow: var(--card-shadow-hover);
        }

        .metric-label {
            font-size: 0.82rem;
            font-weight: 700;
            color: var(--slate-500);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
        }

        .metric-value {
            font-size: 1.7rem;
            font-weight: 800;
            color: var(--slate-900);
            letter-spacing: -0.5px;
            line-height: 1.1;
        }

        .metric-subtext {
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--forest-700);
            margin-top: 6px;
        }

        .metric-meter {
            height: 5px;
            width: 100%;
            background: var(--slate-100);
            border-radius: 10px;
            overflow: hidden;
            margin-top: 8px;
        }

        .metric-meter-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--emerald-500) 0%, var(--forest-800) 100%);
            border-radius: 10px;
        }

        /* 5-Pillar Action Card */
        .action-card {
            background: #ffffff;
            border: 1px solid #bbf7d0;
            border-radius: 18px;
            padding: 22px 24px;
            margin: 20px 0;
            box-shadow: 0 4px 18px rgba(16, 185, 129, 0.08);
        }

        .action-card-header {
            font-size: 1.22rem;
            font-weight: 800;
            color: var(--forest-900);
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
            border-bottom: 1px solid var(--slate-200);
            padding-bottom: 10px;
        }

        .action-row {
            margin-bottom: 12px;
            padding: 12px 16px;
            border-radius: 12px;
            background: #fafbfc;
            border: 1px solid var(--slate-200);
            border-left: 4px solid var(--emerald-500);
            transition: all 0.2s ease;
        }

        .action-row:hover {
            background: #ffffff;
            border-color: #cbd5e1;
        }

        .action-q {
            font-size: 0.96rem;
            font-weight: 800;
            color: var(--slate-900);
            margin-bottom: 4px;
        }

        .action-a {
            font-size: 0.92rem;
            color: var(--slate-700);
            line-height: 1.55;
        }

        /* Image Display Grid Frames */
        .image-frame {
            background: #ffffff;
            border: 1px solid var(--slate-200);
            border-radius: 14px;
            padding: 10px;
            box-shadow: var(--card-shadow);
        }

        .image-frame-title {
            font-size: 0.88rem;
            font-weight: 700;
            color: var(--slate-800);
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: #ffffff !important;
            border-right: 1px solid var(--slate-200) !important;
        }

        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
            color: var(--forest-900) !important;
            font-size: 1.05rem !important;
            font-weight: 800 !important;
        }

        .sidebar-section-card {
            background: var(--slate-50);
            border: 1px solid var(--slate-200);
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 14px;
        }

        /* Pathogen Spec Cards */
        .spec-card {
            background: #ffffff;
            border: 1px solid var(--slate-200);
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 12px;
            box-shadow: var(--card-shadow);
        }

        .spec-lbl {
            font-size: 0.8rem;
            font-weight: 700;
            color: var(--slate-500);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
        }

        .spec-val {
            font-size: 0.98rem;
            font-weight: 700;
            color: var(--slate-900);
        }

        /* Action Checklist Card */
        .advisory-item {
            background: #ffffff;
            border: 1px solid var(--slate-200);
            border-radius: 12px;
            padding: 12px 16px;
            margin-bottom: 10px;
            display: flex;
            align-items: flex-start;
            gap: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.02);
            transition: all 0.2s ease;
        }

        .advisory-item:hover {
            border-color: var(--emerald-400);
            background: var(--mint-50);
        }

        .advisory-bullet {
            font-size: 1.1rem;
            line-height: 1;
            margin-top: 2px;
        }

        .advisory-desc {
            font-size: 0.93rem;
            color: var(--slate-800);
            line-height: 1.5;
            font-weight: 500;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def clean_html(html_str: str) -> str:
    """Strips leading/trailing whitespace and line indentation so Markdown parses HTML cleanly without treating it as an indented code block."""
    return "".join(line.strip() for line in html_str.strip().splitlines() if line.strip())

def render_top_navbar(lang: str = "English"):
    """Renders a modern top SaaS navigation header."""
    is_hi = (lang == "Hindi")
    tagline = "उन्नत फसल स्वास्थ्य एवं निदान मंच" if is_hi else "Enterprise Crop Health Intelligence Platform"
    status_text = "YOLOv8s • ONNX Edge Ready"
    html = (
        f'<div class="top-nav">'
        f'<div class="nav-left">'
        f'<div class="nav-logo-box">🌱</div>'
        f'<div><div class="nav-brand-title">AgroScan AI</div><div class="nav-brand-tag">{tagline}</div></div>'
        f'</div>'
        f'<div class="nav-status-pill"><span class="pulse-dot"></span><span>{status_text}</span></div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)

def render_hero_section(ui: Dict[str, str]):
    """Renders a compact, high-impact hero banner."""
    html = (
        f'<div class="hero-banner">'
        f'<div class="hero-badge">{ui["hero_badge"]}</div>'
        f'<h1 class="hero-title">{ui["hero_title"]}</h1>'
        f'<p class="hero-subtitle">{ui["hero_subtitle"]}</p>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)

def render_severity_badge(level: str, percentage: float, lang: str = "English") -> str:
    """Renders modern color-coded severity badge."""
    level_lower = level.lower()
    icon = "🟢" if level_lower == "mild" else ("🟡" if level_lower == "moderate" else "🔴")
    css_class = f"sev-{level_lower}"
    
    if lang == "Hindi":
        hi_levels = {
            "mild": "हल्का (Mild)",
            "moderate": "मध्यम (Moderate)",
            "severe": "गंभीर (Severe)"
        }
        lvl_display = hi_levels.get(level_lower, level)
        return f'<div class="sev-badge {css_class}"><span>{icon}</span><span>बीमारी का स्तर: <strong>{lvl_display}</strong></span><span>•</span><span>{percentage:.1f}% पत्ती क्षेत्र</span></div>'
    else:
        return f'<div class="sev-badge {css_class}"><span>{icon}</span><span>Severity Level: <strong>{level}</strong></span><span>•</span><span>{percentage:.1f}% Foliage Area</span></div>'

def render_metric_card(title: str, value: str, subtext: str = "", progress_pct: Optional[float] = None) -> str:
    """Returns HTML for an individual modern metric card."""
    meter_html = ""
    if progress_pct is not None:
        clamp = max(0.0, min(100.0, progress_pct))
        meter_html = f'<div class="metric-meter"><div class="metric-meter-fill" style="width: {clamp:.1f}%;"></div></div>'
    subtext_html = f'<div class="metric-subtext">{subtext}</div>' if subtext else ""
    return f'<div class="metric-card"><div class="metric-label">{title}</div><div class="metric-value">{value}</div>{meter_html}{subtext_html}</div>'

def render_farmer_summary_card(
    points: Dict[str, str], 
    lang: str = "English", 
    is_healthy: bool = False
):
    """
    Renders the modern 5-Pillar Farmer Summary Card
    answering questions A, B, C, D, and E in clean SaaS layout.
    """
    is_hindi = (lang == "Hindi")
    card_title = "🌾 किसान समाधान रिपोर्ट (मुख्य 5 बातें)" if is_hindi else "🌾 Farmer Action & Diagnostic Summary (5 Key Takeaways)"
    
    if is_healthy:
        html = (
            f'<div class="action-card" style="border-color: #86efac; background: #f0fdf4;">'
            f'<div class="action-card-header" style="color: #14532d;"><span>{card_title}</span></div>'
            f'<div class="action-row" style="border-left-color: #22c55e; background: #ffffff;"><div class="action-q">🌱 {"पौधे की स्थिति" if is_hindi else "Crop Condition"}</div><div class="action-a"><strong>{points["what"]}</strong></div></div>'
            f'<div class="action-row" style="border-left-color: #22c55e; background: #ffffff;"><div class="action-q">🔬 {"जांच परिणाम" if is_hindi else "Diagnostic Findings"}</div><div class="action-a">{points["problem"]}</div></div>'
            f'<div class="action-row" style="border-left-color: #22c55e; background: #ffffff;"><div class="action-q">🚜 {"किसान के लिए सलाह" if is_hindi else "Advice for Farmer"}</div><div class="action-a">{points["immediate"]}</div></div>'
            f'<div class="action-row" style="border-left-color: #22c55e; background: #ffffff;"><div class="action-q">🛡️ {"नियमित देखभाल" if is_hindi else "Care Routine"}</div><div class="action-a">{points["prevention"]}</div></div>'
            f'</div>'
        )
    else:
        q_a = "A. बीमारी क्या है?" if is_hindi else "A. What is the disease?"
        q_b = "B. पौधे में क्या समस्या दिखाई दी?" if is_hindi else "B. What problem was observed on the plant?"
        q_c = "C. बीमारी कितनी गंभीर है?" if is_hindi else "C. How severe is this condition?"
        q_d = "D. अभी किसान को क्या करना चाहिए?" if is_hindi else "D. What should the farmer do right now?"
        q_e = "E. आगे बीमारी से बचाव कैसे करें?" if is_hindi else "E. How to prevent this in the future?"

        html = (
            f'<div class="action-card">'
            f'<div class="action-card-header"><span>{card_title}</span></div>'
            f'<div class="action-row" style="border-left-color: #e11d48;"><div class="action-q">🔍 {q_a}</div><div class="action-a"><strong>{points["what"]}</strong></div></div>'
            f'<div class="action-row" style="border-left-color: #f59e0b;"><div class="action-q">🌿 {q_b}</div><div class="action-a">{points["problem"]}</div></div>'
            f'<div class="action-row" style="border-left-color: #ea580c;"><div class="action-q">⚠️ {q_c}</div><div class="action-a">{points["severity"]}</div></div>'
            f'<div class="action-row" style="border-left-color: #10b981;"><div class="action-q">🚜 {q_d}</div><div class="action-a"><strong>{points["immediate"]}</strong></div></div>'
            f'<div class="action-row" style="border-left-color: #0284c7;"><div class="action-q">🛡️ {q_e}</div><div class="action-a">{points["prevention"]}</div></div>'
            f'</div>'
        )

    st.markdown(html, unsafe_allow_html=True)

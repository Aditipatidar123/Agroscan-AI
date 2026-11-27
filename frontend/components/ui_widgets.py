"""
AgroScan AI - UI Styling & Widget Component
Provides custom CSS styles, bilingual severity badges, and the 5-Pillar Farmer Summary Card.
"""

import streamlit as st
from typing import Dict, Any

def inject_custom_styles():
    """Injects modern, premium CSS styling into Streamlit app."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', sans-serif;
        }

        .main-header {
            background: linear-gradient(135deg, #134e5e 0%, #71b280 100%);
            padding: 24px;
            border-radius: 16px;
            color: white;
            margin-bottom: 24px;
            box-shadow: 0 8px 24px rgba(19, 78, 94, 0.25);
        }

        .main-header h1 {
            color: white !important;
            font-weight: 800;
            margin: 0;
            font-size: 2.2rem;
        }

        .main-header p {
            color: #e0f2fe;
            margin: 6px 0 0 0;
            font-size: 1.05rem;
        }

        .severity-badge {
            display: inline-block;
            padding: 9px 20px;
            border-radius: 24px;
            font-weight: 700;
            font-size: 1.0rem;
            letter-spacing: 0.3px;
            margin-bottom: 8px;
        }

        .severity-mild {
            background-color: #dcfce7;
            color: #166534;
            border: 1.5px solid #86efac;
        }

        .severity-moderate {
            background-color: #ffedd5;
            color: #9a3412;
            border: 1.5px solid #fdba74;
        }

        .severity-severe {
            background-color: #fee2e2;
            color: #991b1b;
            border: 1.5px solid #fca5a5;
        }

        /* 5-Pillar Farmer Summary Card */
        .farmer-card {
            background: #ffffff;
            border: 2px solid #a7f3d0;
            border-radius: 16px;
            padding: 20px 24px;
            margin: 16px 0;
            box-shadow: 0 4px 16px rgba(16, 185, 129, 0.08);
        }

        .farmer-card-healthy {
            background: #f0fdf4;
            border: 2px solid #86efac;
            border-radius: 16px;
            padding: 20px 24px;
            margin: 16px 0;
            box-shadow: 0 4px 16px rgba(34, 197, 94, 0.12);
        }

        .farmer-card-title {
            font-size: 1.25rem;
            font-weight: 800;
            color: #065f46;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
            border-bottom: 1.5px solid #e2e8f0;
            padding-bottom: 10px;
        }

        .pillar-row {
            margin-bottom: 14px;
            padding: 10px 14px;
            border-radius: 10px;
            background: #f8fafc;
            border-left: 4px solid #10b981;
        }

        .pillar-row:last-child {
            margin-bottom: 0;
        }

        .pillar-q {
            font-size: 0.98rem;
            font-weight: 700;
            color: #1e293b;
            margin-bottom: 4px;
        }

        .pillar-a {
            font-size: 0.94rem;
            color: #334155;
            line-height: 1.5;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def render_severity_badge(level: str, percentage: float, lang: str = "English") -> str:
    """Renders HTML badge according to severity category in English or Hindi."""
    level_lower = level.lower()
    icon = "🟢" if level_lower == "mild" else ("🟡" if level_lower == "moderate" else "🔴")
    css_class = f"severity-{level_lower}"
    
    if lang == "Hindi":
        hi_levels = {
            "mild": "हल्का (Mild)",
            "moderate": "मध्यम (Moderate)",
            "severe": "गंभीर (Severe)"
        }
        lvl_display = hi_levels.get(level_lower, level)
        return f"""
        <div class="severity-badge {css_class}">
            {icon} बीमारी का स्तर: {lvl_display} ({percentage:.1f}% पत्ती क्षेत्र)
        </div>
        """
    else:
        return f"""
        <div class="severity-badge {css_class}">
            {icon} Severity Level: {level} ({percentage:.1f}% Foliage Area)
        </div>
        """

def render_farmer_summary_card(
    points: Dict[str, str], 
    lang: str = "English", 
    is_healthy: bool = False
):
    """
    Renders the prominent 5-Pillar Farmer Summary Card
    answering questions A, B, C, D, and E in clean, farmer-friendly language.
    """
    is_hindi = (lang == "Hindi")
    card_title = "🌾 किसान समाधान रिपोर्ट (मुख्य 5 बातें)" if is_hindi else "🌾 Farmer Action & Diagnostic Summary (5 Key Takeaways)"
    
    if is_healthy:
        html = f"""
        <div class="farmer-card-healthy">
            <div class="farmer-card-title">{card_title}</div>
            <div class="pillar-row" style="border-left-color: #22c55e; background: #ffffff;">
                <div class="pillar-q">🌱 {'पौधे की स्थिति' if is_hindi else 'Crop Condition'}</div>
                <div class="pillar-a"><strong>{points['what']}</strong></div>
            </div>
            <div class="pillar-row" style="border-left-color: #22c55e; background: #ffffff;">
                <div class="pillar-q">🔬 {'जांच परिणाम' if is_hindi else 'Diagnostic Findings'}</div>
                <div class="pillar-a">{points['problem']}</div>
            </div>
            <div class="pillar-row" style="border-left-color: #22c55e; background: #ffffff;">
                <div class="pillar-q">🚜 {'किसान के लिए सलाह' if is_hindi else 'Advice for Farmer'}</div>
                <div class="pillar-a">{points['immediate']}</div>
            </div>
            <div class="pillar-row" style="border-left-color: #22c55e; background: #ffffff;">
                <div class="pillar-q">🛡️ {'नियमित देखभाल' if is_hindi else 'Care Routine'}</div>
                <div class="pillar-a">{points['prevention']}</div>
            </div>
        </div>
        """
    else:
        q_a = "A. बीमारी क्या है?" if is_hindi else "A. What is the disease?"
        q_b = "B. पौधे में क्या समस्या दिखाई दी?" if is_hindi else "B. What problem was observed on the plant?"
        q_c = "C. बीमारी कितनी गंभीर है?" if is_hindi else "C. How severe is this condition?"
        q_d = "D. अभी किसान को क्या करना चाहिए?" if is_hindi else "D. What should the farmer do right now?"
        q_e = "E. आगे बीमारी से बचाव कैसे करें?" if is_hindi else "E. How to prevent this in the future?"

        html = f"""
        <div class="farmer-card">
            <div class="farmer-card-title">{card_title}</div>
            <div class="pillar-row" style="border-left-color: #e11d48;">
                <div class="pillar-q">🔍 {q_a}</div>
                <div class="pillar-a"><strong>{points['what']}</strong></div>
            </div>
            <div class="pillar-row" style="border-left-color: #f59e0b;">
                <div class="pillar-q">🌿 {q_b}</div>
                <div class="pillar-a">{points['problem']}</div>
            </div>
            <div class="pillar-row" style="border-left-color: #ea580c;">
                <div class="pillar-q">⚠️ {q_c}</div>
                <div class="pillar-a">{points['severity']}</div>
            </div>
            <div class="pillar-row" style="border-left-color: #10b981;">
                <div class="pillar-q">🚜 {q_d}</div>
                <div class="pillar-a"><strong>{points['immediate']}</strong></div>
            </div>
            <div class="pillar-row" style="border-left-color: #0284c7;">
                <div class="pillar-q">🛡️ {q_e}</div>
                <div class="pillar-a">{points['prevention']}</div>
            </div>
        </div>
        """

    st.markdown(html, unsafe_allow_html=True)

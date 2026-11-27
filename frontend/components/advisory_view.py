"""
AgroScan AI - Diagnostic & Advisory Rendering Component
Renders categorized agricultural advice (Preventive, Biological, Chemical, Immediate Actions)
with modern SaaS spec cards, checklist items, and complete bilingual support.
"""

import streamlit as st
from typing import Dict, Any
from utils.translations import get_translated_advisory, UI_STRINGS

def render_advisory_section(
    advisory: Dict[str, Any], 
    lang: str = "English", 
    disease_key: str = ""
):
    """
    Renders structured advisory information across categorized tabs in English or Hindi.
    """
    is_hindi = (lang == "Hindi")
    ui = UI_STRINGS["Hindi"] if is_hindi else UI_STRINGS["English"]

    if not advisory:
        st.info("No advisory information available." if not is_hindi else "सलाह की जानकारी उपलब्ध नहीं है।")
        return

    # Translate advisory content if Hindi is active
    adv = get_translated_advisory(advisory, lang=lang, disease_key=disease_key) if is_hindi else advisory

    st.markdown(f"### {ui['advisory_section_title']}")

    # Pathogen summary & Host crop details (Modern Spec Cards)
    sci_val = adv.get('scientific_name') or ("उपलब्ध नहीं" if is_hindi else "Not Specified")
    crops = adv.get("affected_crops", [])
    crop_str = ", ".join(crops) if isinstance(crops, list) else str(crops)
    if not crop_str or crop_str == "N/A":
        crop_str = ui["multiple_crops"]

    cond_val = adv.get('favorable_conditions') or ("सामान्य मौसमी परिस्थितियाँ" if is_hindi else "Standard field conditions")
    if cond_val == "N/A":
        cond_val = "सामान्य कृषि परिस्थितियाँ" if is_hindi else "Standard conditions"

    sev_note = adv.get("severity_note", "")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="spec-card">
                <div class="spec-lbl">🔬 {ui['scientific_name']}</div>
                <div class="spec-val" style="font-style: italic; color: #047857;">{sci_val}</div>
                <div style="margin-top: 10px;" class="spec-lbl">🌾 {ui['host_crops']}</div>
                <div class="spec-val">{crop_str}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col2:
        sev_html = f'<div style="margin-top: 10px;" class="spec-lbl">📊 {ui["severity_impact"]}</div><div class="spec-val" style="font-size: 0.88rem; font-weight: 500;">{sev_note}</div>' if sev_note else ""
        st.markdown(
            f"""
            <div class="spec-card">
                <div class="spec-lbl">☁️ {ui['favorable_conditions']}</div>
                <div class="spec-val" style="font-size: 0.88rem; font-weight: 500;">{cond_val}</div>
                {sev_html}
            </div>
            """,
            unsafe_allow_html=True
        )

    # Clinical symptoms expander
    if adv.get("symptoms"):
        with st.expander(f"{ui['clinical_symptoms']}", expanded=False):
            st.markdown(
                f"""
                <div style="padding: 10px 14px; background: #f8fafc; border-left: 3px solid #10b981; border-radius: 8px; font-size: 0.94rem; line-height: 1.6; color: #1e293b;">
                    {adv.get('symptoms')}
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    # Four distinct action pillars with modern checklist cards
    tab1, tab2, tab3, tab4 = st.tabs([
        ui["tab_preventive"],
        ui["tab_biological"],
        ui["tab_chemical"],
        ui["tab_field_actions"]
    ])

    with tab1:
        preventive = adv.get("preventive_measures", [])
        if preventive:
            for item in preventive:
                st.markdown(
                    f"""
                    <div class="advisory-item">
                        <span class="advisory-bullet">🛡️</span>
                        <span class="advisory-desc">{item}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            fallback = "फसल चक्र अपनाएं, उचित दूरी रखें और खेत में सामान्य स्वच्छता बनाए रखें।" if is_hindi else "Maintain standard crop sanitation, plant spacing, and crop rotation practices."
            st.info(fallback)

    with tab2:
        bio = adv.get("biological_organic_treatments", [])
        if bio:
            for item in bio:
                st.markdown(
                    f"""
                    <div class="advisory-item">
                        <span class="advisory-bullet">🌿</span>
                        <span class="advisory-desc">{item}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            fallback = "इस स्तर पर किसी विशेष जैविक फफूंदनाशक की आवश्यकता नहीं है; नीम अर्क का सामान्य उपयोग कर सकते हैं।" if is_hindi else "No specific organic bio-fungicide needed at this stage; general neem oil spray is adequate."
            st.info(fallback)

    with tab3:
        chem = adv.get("chemical_management", [])
        if chem:
            st.markdown(
                f"""
                <div style="background: #fffbeb; border: 1.5px solid #fde68a; border-radius: 12px; padding: 12px 16px; margin-bottom: 14px; color: #92400e; font-size: 0.9rem; font-weight: 600;">
                    {ui['chem_warning']}
                </div>
                """,
                unsafe_allow_html=True
            )
            for item in chem:
                st.markdown(
                    f"""
                    <div class="advisory-item" style="border-left: 3px solid #f59e0b;">
                        <span class="advisory-bullet">🧪</span>
                        <span class="advisory-desc">{item}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            fallback = "वर्तमान स्थिति में रासायनिक उपचार की आवश्यकता नहीं है। आवश्यकता पड़ने पर ही कृषि विशेषज्ञ की सलाह से छिड़काव करें।" if is_hindi else "Chemical intervention is not required. Spray only under severe infestation after consulting an agronomist."
            st.info(fallback)

    with tab4:
        actions = adv.get("field_actions", [])
        if actions:
            for item in actions:
                st.markdown(
                    f"""
                    <div class="advisory-item" style="border-left: 3px solid #ef4444;">
                        <span class="advisory-bullet">🚩</span>
                        <span class="advisory-desc"><strong>{item}</strong></span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            fallback = "फसल और खेत की नियमित निगरानी जारी रखें और अत्यधिक नमी से बचें।" if is_hindi else "Continue routine monitoring of canopy, soil moisture, and leaf hygiene."
            st.info(fallback)

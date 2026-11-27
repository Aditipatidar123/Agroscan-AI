"""
AgroScan AI - Diagnostic & Advisory Rendering Component
Renders categorized agricultural advice (Preventive, Biological, Chemical, Immediate Actions)
with complete bilingual (English and Hindi) support.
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

    # Pathogen summary & Host crop details
    col1, col2 = st.columns([1, 1])
    with col1:
        sci_label = ui["scientific_name"]
        sci_val = adv.get('scientific_name') or ("उपलब्ध नहीं" if is_hindi else "Not Specified")
        st.markdown(f"**{sci_label}:** *{sci_val}*")
        
        crop_label = ui["host_crops"]
        crops = adv.get("affected_crops", [])
        crop_str = ", ".join(crops) if isinstance(crops, list) else str(crops)
        if not crop_str or crop_str == "N/A":
            crop_str = ui["multiple_crops"]
        st.markdown(f"**{crop_label}:** {crop_str}")
        
    with col2:
        cond_label = ui["favorable_conditions"]
        cond_val = adv.get('favorable_conditions') or ("सामान्य मौसमी परिस्थितियाँ" if is_hindi else "Standard field conditions")
        if cond_val == "N/A":
            cond_val = "सामान्य कृषि परिस्थितियाँ" if is_hindi else "Standard conditions"
        st.markdown(f"**{cond_label}:** {cond_val}")
        
        if adv.get("severity_note"):
            impact_label = ui["severity_impact"]
            st.markdown(f"**{impact_label}:** {adv.get('severity_note')}")

    # Clinical symptoms expander
    if adv.get("symptoms"):
        symp_label = ui["clinical_symptoms"]
        with st.expander(symp_label, expanded=False):
            st.write(adv.get("symptoms"))

    # Four distinct action pillars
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
                st.markdown(f"- ✅ **{item}**")
        else:
            fallback = "फसल चक्र अपनाएं, उचित दूरी रखें और खेत में सामान्य स्वच्छता बनाए रखें।" if is_hindi else "Maintain standard crop sanitation, plant spacing, and crop rotation practices."
            st.write(fallback)

    with tab2:
        bio = adv.get("biological_organic_treatments", [])
        if bio:
            for item in bio:
                st.markdown(f"- 🌿 **{item}**")
        else:
            fallback = "इस स्तर पर किसी विशेष जैविक फफूंदनाशक की आवश्यकता नहीं है; नीम अर्क का सामान्य उपयोग कर सकते हैं।" if is_hindi else "No specific organic bio-fungicide needed at this stage; general neem oil spray is adequate."
            st.write(fallback)

    with tab3:
        chem = adv.get("chemical_management", [])
        if chem:
            st.warning(ui["chem_warning"])
            for item in chem:
                st.markdown(f"- 🧪 **{item}**")
        else:
            fallback = "वर्तमान स्थिति में रासायनिक उपचार की आवश्यकता नहीं है। आवश्यकता पड़ने पर ही कृषि विशेषज्ञ की सलाह से छिड़काव करें।" if is_hindi else "Chemical intervention is not required. Spray only under severe infestation after consulting an agronomist."
            st.write(fallback)

    with tab4:
        actions = adv.get("field_actions", [])
        if actions:
            for item in actions:
                st.markdown(f"- 🚩 **{item}**")
        else:
            fallback = "फसल और खेत की नियमित निगरानी जारी रखें और अत्यधिक नमी से बचें।" if is_hindi else "Continue routine monitoring of canopy, soil moisture, and leaf hygiene."
            st.write(fallback)

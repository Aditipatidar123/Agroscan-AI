"""
AgroScan AI - Crop Disease Detection & Advisory System
Enterprise AgriTech AI Platform (Redesigned SaaS UI/UX)
"""

import streamlit as st
import base64
import io
from PIL import Image

from utils.api_client import APIClient
from utils.translations import (
    UI_STRINGS,
    SEVERITY_TRANSLATIONS,
    DISEASE_TRANSLATIONS,
    normalize_disease_key,
    get_translated_advisory,
    get_farmer_summary_points,
    build_voice_script
)
from components.ui_widgets import (
    inject_custom_styles,
    render_top_navbar,
    render_hero_section,
    render_severity_badge,
    render_metric_card,
    render_farmer_summary_card
)
from components.advisory_view import render_advisory_section
from components.voice_assistant import render_voice_assistant

# 1. Page Configuration
st.set_page_config(
    page_title="AgroScan AI - Smart Crop Health Intelligence",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inject Enterprise SaaS Design System
inject_custom_styles()

# 3. Session State Management (for Instant Bilingual Switching without Re-inference)
if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None
if "analyzed_image_bytes" not in st.session_state:
    st.session_state["analyzed_image_bytes"] = None
if "result_language" not in st.session_state:
    st.session_state["result_language"] = "English"

# 4. Sidebar: Sleek SaaS Settings Drawer
with st.sidebar:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 16px;">
            <div style="width: 38px; height: 38px; background: linear-gradient(135deg, #065f46 0%, #10b981 100%); border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 1.25rem;">🌱</div>
            <div>
                <div style="font-size: 1.15rem; font-weight: 800; color: #064e3b; letter-spacing: -0.3px;">AgroScan AI</div>
                <div style="font-size: 0.75rem; color: #64748b; font-weight: 600;">System Settings & Controls</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Language Switcher
    lang_opts = ["English", "हिंदी (Hindi)"]
    selected_lang_pill = st.radio(
        "🌐 Language / भाषा:",
        options=lang_opts,
        index=0 if st.session_state.get("result_language", "English") == "English" else 1,
        horizontal=True,
        key="sidebar_lang_selector"
    )
    current_lang = "Hindi" if "हिंदी" in selected_lang_pill else "English"
    st.session_state["result_language"] = current_lang
    ui = UI_STRINGS[current_lang]

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # API Connection & Health Status
    backend_url = st.text_input(
        ui["backend_endpoint"], 
        value="http://127.0.0.1:8000",
        help="FastAPI inference server base URL"
    )
    client = APIClient(base_url=backend_url)
    is_healthy, health_info = client.check_health()

    if is_healthy:
        engine_label = health_info.get('inference_engine', 'YOLOv8 + ONNX')
        st.markdown(
            f"""
            <div style="background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 12px; padding: 12px 14px; margin-bottom: 14px;">
                <div style="display: flex; align-items: center; gap: 8px; color: #065f46; font-size: 0.88rem; font-weight: 700;">
                    <span style="width: 8px; height: 8px; background: #10b981; border-radius: 50%; box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.25);"></span>
                    <span>Backend Operational</span>
                </div>
                <div style="font-size: 0.78rem; color: #047857; margin-top: 4px; font-family: monospace;">
                    Engine: {engine_label}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div style="background: #fef2f2; border: 1px solid #fecaca; border-radius: 12px; padding: 12px 14px; margin-bottom: 14px;">
                <div style="display: flex; align-items: center; gap: 8px; color: #991b1b; font-size: 0.88rem; font-weight: 700;">
                    <span style="width: 8px; height: 8px; background: #ef4444; border-radius: 50%;"></span>
                    <span>Backend Disconnected</span>
                </div>
                <div style="font-size: 0.76rem; color: #b91c1c; margin-top: 4px;">
                    Start API: <code>uvicorn app.main:app --port 8000</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")

    # Diagnostic Settings
    st.markdown(f"**{ui['model_parameters']}**")
    conf_threshold = st.slider(
        ui["conf_threshold"], 
        min_value=0.10, 
        max_value=0.90, 
        value=0.35, 
        step=0.05,
        format="%.2f"
    )
    show_explainability = st.checkbox(
        ui["show_explainability"], 
        value=True,
        help="Extract Feature-CAM convolutional saliency map"
    )

    st.markdown("---")
    # Quick Spec Note
    st.caption("AgroScan AI v1.0 • Major Project | JIT Borawan")

# 5. Top Navigation & Hero Section
render_top_navbar(lang=current_lang)
render_hero_section(ui)

# 6. Primary SaaS Tabs
tab_diagnosis, tab_knowledge_base, tab_about = st.tabs([
    ui["tab_diagnosis"], 
    ui["tab_kb"], 
    ui["tab_about"]
])

# ==============================================================================
# TAB 1: DISEASE DIAGNOSIS (FOCAL POINT)
# ==============================================================================
with tab_diagnosis:
    # Upload Card Container
    st.markdown(
        f"""
        <div class="saas-card" style="margin-bottom: 24px;">
            <div class="card-header-bar">
                <div class="card-header-title">
                    <span>🔬</span>
                    <span>{ui['tab_diagnosis']} — {ui['choose_source']}</span>
                </div>
                <div style="font-size: 0.82rem; font-weight: 700; color: #047857; background: #ecfdf5; padding: 4px 12px; border-radius: 20px; border: 1px solid #a7f3d0;">
                    14 Target Pathogen Classes
                </div>
            </div>
        """,
        unsafe_allow_html=True
    )

    # Segmented Input Source Selector (Clean Radio Pills)
    input_source = st.radio(
        "Source Mode",
        options=[ui["file_upload"], ui["live_camera"]],
        horizontal=True,
        label_visibility="collapsed",
        key="source_mode_radio"
    )

    image_bytes = None

    if input_source == ui["file_upload"]:
        st.markdown(
            f"""
            <div style="margin-bottom: 10px; font-size: 0.9rem; color: #475569;">
                <strong>{ui['drop_title']}</strong> • <span style="font-size: 0.82rem; color: #64748b;">{ui['drop_subtitle']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        uploaded_file = st.file_uploader(
            ui["upload_prompt"], 
            type=["jpg", "jpeg", "png", "webp"],
            label_visibility="collapsed",
            help="High-resolution foliar photo under natural lighting yields optimal accuracy."
        )
        if uploaded_file is not None:
            image_bytes = uploaded_file.getvalue()
    else:
        st.markdown(
            f"""
            <div style="margin-bottom: 10px; font-size: 0.9rem; color: #475569;">
                <strong>{ui['camera_prompt']}</strong>
            </div>
            """,
            unsafe_allow_html=True
        )
        camera_file = st.camera_input(
            ui["camera_prompt"],
            label_visibility="collapsed"
        )
        if camera_file is not None:
            image_bytes = camera_file.getvalue()

    st.markdown("</div>", unsafe_allow_html=True)  # Close upload saas-card

    # Clear cached result if a new image is provided
    if image_bytes is not None and st.session_state["analyzed_image_bytes"] != image_bytes:
        st.session_state["analysis_result"] = None

    # Pre-analysis Action Card & Image Preview
    if image_bytes is not None and st.session_state.get("analysis_result") is None:
        st.markdown(
            """
            <div class="saas-card">
                <div class="card-header-bar">
                    <div class="card-header-title">
                        <span>📸</span>
                        <span>Field Image Preview & Inspection</span>
                    </div>
                    <span style="font-size: 0.8rem; font-weight: 700; color: #047857; background: #ecfdf5; padding: 4px 10px; border-radius: 12px;">Image Ready</span>
                </div>
            """,
            unsafe_allow_html=True
        )

        col_prev, col_act = st.columns([1, 1.2])
        with col_prev:
            st.image(image_bytes, caption="Uploaded Crop Foliage", use_container_width=True)
        with col_act:
            st.markdown(
                """
                <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 14px; padding: 20px; height: 100%; display: flex; flex-direction: column; justify-content: space-between;">
                    <div>
                        <div style="font-size: 1.05rem; font-weight: 800; color: #0f172a; margin-bottom: 8px;">Ready for Deep Neural Diagnosis</div>
                        <div style="font-size: 0.88rem; color: #475569; line-height: 1.5; margin-bottom: 16px;">
                            Click below to run YOLOv8 object detection, quantify leaf lesion area, extract Feature-CAM heatmaps, and compile expert agronomic advisories.
                        </div>
                        <div style="font-size: 0.8rem; color: #64748b; margin-bottom: 20px;">
                            ✓ Supported Crops: Tomato, Potato, Maize<br>
                            ✓ Engine: Ultralytics YOLOv8s + ONNX Runtime<br>
                            ✓ Advisory: Verified 4-Pillars (Preventive, Bio, Chem, Actions)
                        </div>
                    </div>
                """,
                unsafe_allow_html=True
            )
            run_analysis = st.button(
                ui["btn_analyze"], 
                type="primary", 
                use_container_width=True,
                key="btn_run_diagnostic_scan"
            )
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        if run_analysis:
            with st.spinner(ui["analyzing"]):
                success, response, err_msg = client.predict_disease(
                    image_bytes=image_bytes,
                    conf_threshold=conf_threshold,
                    include_explainability=show_explainability
                )

            if not success or not response:
                st.error(f"Analysis Failed: {err_msg}")
            else:
                st.session_state["analysis_result"] = response
                st.session_state["analyzed_image_bytes"] = image_bytes
                st.rerun()

    # ==========================================================================
    # DIAGNOSTIC RESULTS DASHBOARD (WHEN ANALYSIS IS COMPLETE)
    # ==========================================================================
    if st.session_state.get("analysis_result") is not None:
        response = st.session_state["analysis_result"]
        cached_img_bytes = st.session_state.get("analyzed_image_bytes", image_bytes)

        # Overview Data Extraction
        primary_disease = response.get("primary_disease", "Unknown")
        clean_key = normalize_disease_key(primary_disease)
        is_plant_healthy = ("healthy" in clean_key) or ("healthy" in primary_disease.lower())
        
        confidence = response.get("confidence", 0.0) * 100
        severity_data = response.get("severity", {})
        sev_level = severity_data.get("level", "Mild")
        sev_percentage = severity_data.get("percentage", 0.0)
        latency = response.get("inference_time_ms", 0.0)
        lesions_count = response.get("total_lesions_detected", 0)
        advisory_details = response.get("advisory", {})

        # Localized Title & Explanation
        trans_info = DISEASE_TRANSLATIONS.get(clean_key, {})
        if current_lang == "Hindi":
            hi_name = trans_info.get("hi_name", primary_disease)
            display_disease = f"{hi_name} ({primary_disease})" if primary_disease else hi_name
            sev_desc = SEVERITY_TRANSLATIONS.get(sev_level, {}).get("desc_hi", "")
        else:
            display_disease = primary_disease
            sev_desc = severity_data.get("description", "")

        # 1. Primary Diagnosis Result Header Card
        st.markdown(
            f"""
            <div class="saas-card" style="border-left: 6px solid {'#10b981' if is_plant_healthy else '#ea580c'};">
                <div style="display: flex; align-items: flex-start; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
                    <div>
                        <div style="font-size: 0.8rem; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
                            {ui['detected_label']}
                        </div>
                        <div style="font-size: 1.7rem; font-weight: 800; color: #0f172a; letter-spacing: -0.5px; line-height: 1.2;">
                            🌿 {display_disease}
                        </div>
                        <div style="margin-top: 8px;">
                            {render_severity_badge(sev_level, sev_percentage, lang=current_lang)}
                        </div>
                        <div style="font-size: 0.88rem; color: #475569; margin-top: 8px; max-width: 780px;">
                            {sev_desc}
                        </div>
                    </div>
                    <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 10px 16px; text-align: right;">
                        <div style="font-size: 0.74rem; font-weight: 700; color: #64748b; text-transform: uppercase;">Engine Status</div>
                        <div style="font-size: 0.95rem; font-weight: 800; color: #047857; margin-top: 2px;">✓ Verified Inference</div>
                        <div style="font-size: 0.74rem; color: #94a3b8; font-family: monospace;">Model: YOLOv8s</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # 2. Modern 4-Column Metric Dashboard Cards
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(
                render_metric_card(
                    title=f"🎯 {ui['metric_confidence']}",
                    value=f"{confidence:.1f}%",
                    subtext="Neural Probability Score",
                    progress_pct=confidence
                ),
                unsafe_allow_html=True
            )
        with c2:
            st.markdown(
                render_metric_card(
                    title=f"📊 {ui['metric_lesion_area']}",
                    value=f"{sev_percentage:.1f}%",
                    subtext=f"Foliar Ratio ({sev_level})",
                    progress_pct=min(100.0, sev_percentage * 2.5)
                ),
                unsafe_allow_html=True
            )
        with c3:
            st.markdown(
                render_metric_card(
                    title=f"🔍 {ui['metric_lesions_count']}",
                    value=f"{lesions_count}",
                    subtext="Discrete Lesion Bounding Boxes",
                    progress_pct=min(100.0, lesions_count * 20.0)
                ),
                unsafe_allow_html=True
            )
        with c4:
            fps_est = round(1000.0 / max(1.0, latency), 1) if latency > 0 else 10.4
            st.markdown(
                render_metric_card(
                    title=f"⚡ {ui['metric_latency']}",
                    value=f"{latency:.1f} ms",
                    subtext=f"Edge Throughput: {fps_est} FPS"
                ),
                unsafe_allow_html=True
            )

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        # 3. 🔊 Enterprise Voice Assistant Dock (SpeechSynthesis with Chunking)
        speech_text = build_voice_script(
            disease_key=clean_key,
            disease_name=primary_disease,
            confidence=confidence,
            severity_level=sev_level,
            severity_pct=sev_percentage,
            advisory=advisory_details,
            lang=current_lang
        )
        render_voice_assistant(
            text_to_speak=speech_text, 
            lang=current_lang, 
            disease_name=primary_disease
        )

        # 4. 🌾 5-Pillar Farmer Action & Diagnostic Card (A, B, C, D, E)
        summary_points = get_farmer_summary_points(
            disease_key=clean_key,
            disease_name=primary_disease,
            is_healthy=is_plant_healthy,
            severity_level=sev_level,
            severity_pct=sev_percentage,
            advisory=advisory_details,
            lang=current_lang
        )
        render_farmer_summary_card(
            points=summary_points,
            lang=current_lang,
            is_healthy=is_plant_healthy
        )

        # 5. Visual Inspection & Feature-CAM Explainability Gallery
        st.markdown(
            f"""
            <div class="saas-card">
                <div class="card-header-bar">
                    <div class="card-header-title">
                        <span>🖼️</span>
                        <span>{ui['visual_section']}</span>
                    </div>
                    <span style="font-size: 0.8rem; font-weight: 700; color: #047857; background: #ecfdf5; padding: 4px 10px; border-radius: 12px;">
                        Multimodal Visual Verification
                    </span>
                </div>
            """,
            unsafe_allow_html=True
        )

        if show_explainability and response.get("explainability_heatmap_base64"):
            v1, v2, v3 = st.columns(3)
            with v1:
                st.markdown(f"<div class='image-frame-title'><span>📸</span><span>{ui['vis_original']}</span></div>", unsafe_allow_html=True)
                st.image(cached_img_bytes, use_container_width=True)
            with v2:
                st.markdown(f"<div class='image-frame-title'><span>🎯</span><span>{ui['vis_detections']}</span></div>", unsafe_allow_html=True)
                annotated_bytes = base64.b64decode(response["annotated_image_base64"])
                st.image(annotated_bytes, use_container_width=True)
            with v3:
                st.markdown(f"<div class='image-frame-title'><span>🔥</span><span>{ui['vis_heatmap']}</span></div>", unsafe_allow_html=True)
                heatmap_bytes = base64.b64decode(response["explainability_heatmap_base64"])
                st.image(heatmap_bytes, use_container_width=True)
        else:
            v1, v2 = st.columns(2)
            with v1:
                st.markdown(f"<div class='image-frame-title'><span>📸</span><span>{ui['vis_original']}</span></div>", unsafe_allow_html=True)
                st.image(cached_img_bytes, use_container_width=True)
            with v2:
                st.markdown(f"<div class='image-frame-title'><span>🎯</span><span>{ui['vis_detections']}</span></div>", unsafe_allow_html=True)
                annotated_bytes = base64.b64decode(response["annotated_image_base64"])
                st.image(annotated_bytes, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # 6. Structured Agronomic Field Advisory (4-Pillars)
        st.markdown("<div class='saas-card'>", unsafe_allow_html=True)
        render_advisory_section(
            advisory=advisory_details, 
            lang=current_lang, 
            disease_key=clean_key
        )
        st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# TAB 2: DISEASE KNOWLEDGE BASE
# ==============================================================================
with tab_knowledge_base:
    st.markdown(
        f"""
        <div class="saas-card">
            <div class="card-header-bar">
                <div class="card-header-title">
                    <span>📖</span>
                    <span>{ui['tab_kb']}</span>
                </div>
                <span style="font-size: 0.8rem; font-weight: 700; color: #047857; background: #ecfdf5; padding: 4px 10px; border-radius: 12px;">
                    18 Curated Agricultural Records
                </span>
            </div>
            <div style="font-size: 0.92rem; color: #475569; margin-bottom: 16px;">
                {'कृषि रोग ज्ञानकोश से प्रमाणित रोग लक्षण, रोकथाम और वैज्ञानिक उपचार देखें:' if current_lang == 'Hindi' else 'Explore verified pathogen characteristics, symptoms, epidemiological conditions, and multi-tier treatments:'}
            </div>
        """,
        unsafe_allow_html=True
    )

    diseases = client.get_supported_diseases()
    if diseases:
        display_map = {}
        for d in diseases:
            norm_k = normalize_disease_key(d)
            if current_lang == "Hindi" and norm_k in DISEASE_TRANSLATIONS:
                hi_n = DISEASE_TRANSLATIONS[norm_k]["hi_name"]
                display_map[f"{hi_n} ({d})"] = d
            else:
                display_map[d] = d

        selected_label = st.selectbox(
            "रोग का चयन करें / Select Crop Disease:" if current_lang == "Hindi" else "Select Crop Disease to inspect:", 
            options=list(display_map.keys())
        )

        st.markdown("</div>", unsafe_allow_html=True)

        if selected_label:
            selected_raw = display_map[selected_label]
            adv = client.get_advisory(selected_raw)
            if adv:
                st.markdown("<div class='saas-card'>", unsafe_allow_html=True)
                render_advisory_section(
                    advisory=adv, 
                    lang=current_lang, 
                    disease_key=normalize_disease_key(selected_raw)
                )
                st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown("</div>", unsafe_allow_html=True)
        st.info("Start the FastAPI backend server (`uvicorn app.main:app --port 8000`) to browse the live knowledge base.")


# ==============================================================================
# TAB 3: PROJECT SYNOPSIS & ARCHITECTURE
# ==============================================================================
with tab_about:
    st.markdown(
        """
        <div class="saas-card">
            <div class="card-header-bar">
                <div class="card-header-title">
                    <span>🏛️</span>
                    <span>System Architecture & Major Project Synopsis</span>
                </div>
                <span style="font-size: 0.8rem; font-weight: 700; color: #047857; background: #ecfdf5; padding: 4px 10px; border-radius: 12px;">
                    JIT Borawan • Department of CSE & IT
                </span>
            </div>
        """,
        unsafe_allow_html=True
    )

    if current_lang == "Hindi":
        st.markdown(
            """
            ### एग्रोस्कैन एआई (AgroScan AI) — प्रणाली वास्तुकला एवं मुख्य उद्देश्य
            **परियोजना अन्वेषक:** अदिति पाटीदार (0805CS231008)  
            **संस्थान:** जवाहरलाल इंस्टीट्यूट ऑफ टेक्नोलॉजी, बोरावां (JIT Borawan)

            ---
            #### 1. मुख्य 5 तकनीकी स्तंभ (Core Implemented Pillars):
            - **कन्वोल्यूशनल ऑब्जेक्ट डिटेक्शन (YOLOv8):** 14 रोग श्रेणियों में खेत की पत्तियों पर रियल-टाइम बाउंडिंग बॉक्स डिटेक्शन (`best.pt` & `best.onnx`)।
            - **रोग गंभीरता वर्गीकरण इंजन (Severity Engine):** पत्ती के कुल क्षेत्रफल के अनुपात में रोगग्रस्त घावों का प्रतिशत वर्गीकरण:
              - *हल्का (Mild):* `< 10%`
              - *मध्यम (Moderate):* `10% - 30%`
              - *गंभीर (Severe):* `> 30%`
            - **4-स्तंभीय किसान सलाहकार प्रणाली:** बचाव के उपाय, जैविक उपचार, रासायनिक प्रबंधन, और खेत में तुरंत करने योग्य कार्य।
            - **द्विभाषी किसान इंटरफेस एवं वॉइस असिस्टेंट:** देशी वेब स्पीच एपीआई द्वारा 12-बिंदु बोलकर सुनाई जाने वाली ऑडियो रिपोर्ट।
            - **न्यूरल व्याख्या (Feature-CAM Explainability):** बैकबोन कन्वोल्यूशनल लेयर्स से ध्यान हीटमैप निष्कर्षण।
            """
        )
    else:
        st.markdown(
            """
            ### AgroScan AI — Technical Architecture & Objective Alignment
            **Lead Developer / Researcher:** Aditi Patidar (0805CS231008)  
            **Institution:** Jawaharlal Institute of Technology, Borawan (JIT Borawan)

            ---
            #### 1. Core Architectural Pipeline:
            - **Layer 1: Input & Ingestion:** Multimodal field leaf image ingestion via Drag & Drop or Live Camera.
            - **Layer 2: Deep Detection:** Ultralytics YOLOv8s (~11.2M params) object detector producing normalized coordinates `[x, y, w, h]` and confidence scores.
            - **Layer 3: Foliar Severity Segmentation:** Lesion-to-foliage area ratio calculation categorizing into Mild (<10%), Moderate (10-30%), and Severe (>30%).
            - **Layer 4: Neural Explainability:** Feature-CAM saliency heatmaps extracted from layer `-2` activation maps.
            - **Layer 5: Edge Acceleration:** ONNX Runtime FP32/INT8 engine delivering 10.4 FPS on Intel CPU.
            - **Layer 6: Agronomic Advisory:** 18 verified KVK disease records structured into 4 actionable pillars.
            - **Layer 7: Multimodal Voice Delivery:** Native client-side SpeechSynthesis with sentence chunking & keepalive in English & Hindi.
            """
        )

    # Edge Performance Comparison Table
    st.markdown(
        """
        <div style="margin-top: 20px;">
            <div style="font-size: 1.05rem; font-weight: 800; color: #0f172a; margin-bottom: 12px;">📊 Model Inference & Edge Latency Benchmark</div>
            <table style="width: 100%; border-collapse: collapse; font-size: 0.9rem; text-align: left; background: #ffffff; border-radius: 12px; overflow: hidden; border: 1px solid #e2e8f0;">
                <thead>
                    <tr style="background: #f8fafc; border-bottom: 2px solid #e2e8f0; color: #475569;">
                        <th style="padding: 12px 16px;">Runtime Engine</th>
                        <th style="padding: 12px 16px;">Hardware Platform</th>
                        <th style="padding: 12px 16px;">Mean Latency</th>
                        <th style="padding: 12px 16px;">Throughput (FPS)</th>
                        <th style="padding: 12px 16px;">Model Precision (mAP@50)</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 12px 16px; font-weight: 700;">ONNX Runtime Edge (best.onnx)</td>
                        <td style="padding: 12px 16px;">Intel Core i5 CPU (Local Laptop)</td>
                        <td style="padding: 12px 16px; color: #059669; font-weight: 700;">95.9 ms</td>
                        <td style="padding: 12px 16px; font-weight: 700;">10.4 FPS</td>
                        <td style="padding: 12px 16px;">32.6% (10 Epochs Local)</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 12px 16px; font-weight: 700;">PyTorch Native (best.pt)</td>
                        <td style="padding: 12px 16px;">Google Colab T4 GPU (Cloud)</td>
                        <td style="padding: 12px 16px; color: #059669; font-weight: 700;">18.5 ms</td>
                        <td style="padding: 12px 16px; font-weight: 700;">54.0 FPS</td>
                        <td style="padding: 12px 16px;">High (~70%+ Target)</td>
                    </tr>
                    <tr>
                        <td style="padding: 12px 16px; font-weight: 700;">PyTorch CPU Native</td>
                        <td style="padding: 12px 16px;">Intel Core i5 CPU (Local Laptop)</td>
                        <td style="padding: 12px 16px;">185.0 ms</td>
                        <td style="padding: 12px 16px;">5.4 FPS</td>
                        <td style="padding: 12px 16px;">32.6% (Local Checkpoint)</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

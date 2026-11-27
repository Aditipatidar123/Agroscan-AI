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
    render_severity_badge, 
    render_farmer_summary_card
)
from components.advisory_view import render_advisory_section
from components.voice_assistant import render_voice_assistant

# Configure Streamlit page
st.set_page_config(
    page_title="AgroScan AI - Crop Disease Detection & Advisory",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

inject_custom_styles()

# Initialize session state for persistent bilingual results
if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None
if "analyzed_image_bytes" not in st.session_state:
    st.session_state["analyzed_image_bytes"] = None
if "result_language" not in st.session_state:
    st.session_state["result_language"] = "English"

# Top Language Toggle in Sidebar for global app localization
st.sidebar.subheader("🌐 Language / भाषा")
global_lang_choice = st.sidebar.radio(
    "Select App Language / भाषा चुनें:",
    options=["English", "हिंदी (Hindi)"],
    index=0 if st.session_state.get("result_language", "English") == "English" else 1,
    horizontal=True,
    key="global_lang_choice"
)
current_lang = "Hindi" if "हिंदी" in global_lang_choice else "English"
st.session_state["result_language"] = current_lang
ui = UI_STRINGS[current_lang]

# Header banner
st.markdown(
    f"""
    <div class="main-header">
        <h1>{ui['app_title']}</h1>
        <p>{ui['app_subtitle']}</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Sidebar Configuration
st.sidebar.header(ui["system_settings"])
backend_url = st.sidebar.text_input(ui["backend_endpoint"], value="http://127.0.0.1:8000")
client = APIClient(base_url=backend_url)

# Backend Health Check
is_healthy, health_info = client.check_health()
if is_healthy:
    st.sidebar.success(f"{ui['backend_connected']}: {health_info.get('app_name', 'API')}")
    st.sidebar.caption(f"Engine: {health_info.get('inference_engine', 'YOLO')} | v{health_info.get('version')}")
else:
    st.sidebar.error(ui["backend_disconnected"])
    st.sidebar.caption(ui["backend_instructions"])

st.sidebar.divider()

# Input Configuration
st.sidebar.subheader(ui["input_mode"])
input_mode = st.sidebar.radio(
    ui["choose_source"],
    options=[ui["file_upload"], ui["live_camera"]],
    index=0
)

st.sidebar.subheader(ui["model_parameters"])
conf_threshold = st.sidebar.slider(
    ui["conf_threshold"], 
    min_value=0.10, 
    max_value=0.90, 
    value=0.35, 
    step=0.05
)
show_explainability = st.sidebar.checkbox(
    ui["show_explainability"], 
    value=True
)

# Main Application Tabs
tab_detection, tab_knowledge_base, tab_about = st.tabs([
    ui["tab_diagnosis"], 
    ui["tab_kb"], 
    ui["tab_about"]
])

with tab_detection:
    image_bytes = None

    if input_mode == ui["file_upload"]:
        uploaded_file = st.file_uploader(
            ui["upload_prompt"], 
            type=["jpg", "jpeg", "png", "webp"]
        )
        if uploaded_file is not None:
            image_bytes = uploaded_file.getvalue()
    else:
        camera_file = st.camera_input(ui["camera_prompt"])
        if camera_file is not None:
            image_bytes = camera_file.getvalue()

    # Clear cached result if a new image is uploaded
    if image_bytes is not None and st.session_state["analyzed_image_bytes"] != image_bytes:
        st.session_state["analysis_result"] = None

    if image_bytes is not None:
        col_btn, _ = st.columns([1, 4])
        with col_btn:
            run_analysis = st.button(ui["btn_analyze"], type="primary", use_container_width=True)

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

    # Render results from session state (allows instant language toggle without re-running inference)
    if st.session_state.get("analysis_result") is not None:
        response = st.session_state["analysis_result"]
        cached_img_bytes = st.session_state.get("analyzed_image_bytes", image_bytes)

        st.divider()

        # Result Top Bar with In-Place Language Toggle
        col_banner, col_lang_switch = st.columns([3, 2])
        with col_lang_switch:
            result_lang_choice = st.radio(
                ui["lang_selector_label"],
                options=["English", "हिंदी (Hindi)"],
                index=0 if current_lang == "English" else 1,
                horizontal=True,
                key="result_section_lang_switch"
            )
            # Update current language instantly
            if ("हिंदी" in result_lang_choice and current_lang != "Hindi") or ("English" in result_lang_choice and current_lang != "English"):
                st.session_state["result_language"] = "Hindi" if "हिंदी" in result_lang_choice else "English"
                st.rerun()

        with col_banner:
            st.success(ui["diagnosis_complete"])

        # Overview Data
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

        # Localized Disease Title
        trans_info = DISEASE_TRANSLATIONS.get(clean_key, {})
        if current_lang == "Hindi":
            hi_name = trans_info.get("hi_name", primary_disease)
            display_disease = f"{hi_name} ({primary_disease})" if primary_disease else hi_name
            sev_desc = SEVERITY_TRANSLATIONS.get(sev_level, {}).get("desc_hi", "")
        else:
            display_disease = primary_disease
            sev_desc = severity_data.get("description", "")

        # Summary Header & Badge
        st.markdown(f"## 🌿 {ui['detected_label']}: **{display_disease}**")
        st.markdown(render_severity_badge(sev_level, sev_percentage, lang=current_lang), unsafe_allow_html=True)
        if sev_desc:
            st.caption(sev_desc)

        st.write("")
        # Metric Cards (Fully localized)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(ui["metric_confidence"], f"{confidence:.1f}%")
        m2.metric(ui["metric_lesion_area"], f"{sev_percentage:.1f}%")
        m3.metric(ui["metric_lesions_count"], f"{lesions_count}")
        m4.metric(ui["metric_latency"], f"{latency:.1f} ms")

        st.divider()

        # 🔊 PROMINENT FARMER VOICE ASSISTANT (Web Speech API with Chunking & Keep-Alive)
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

        # 🌾 5-PILLAR FARMER DIAGNOSTIC & ACTION CARD (A, B, C, D, E Questions)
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

        st.divider()

        # Visualizations & Explainability Heatmap
        st.subheader(ui["visual_section"])
        if show_explainability and response.get("explainability_heatmap_base64"):
            v1, v2, v3 = st.columns(3)
            with v1:
                st.markdown(f"**{ui['vis_original']}**")
                st.image(cached_img_bytes, use_container_width=True)
            with v2:
                st.markdown(f"**{ui['vis_detections']}**")
                annotated_bytes = base64.b64decode(response["annotated_image_base64"])
                st.image(annotated_bytes, use_container_width=True)
            with v3:
                st.markdown(f"**{ui['vis_heatmap']}**")
                heatmap_bytes = base64.b64decode(response["explainability_heatmap_base64"])
                st.image(heatmap_bytes, use_container_width=True)
        else:
            v1, v2 = st.columns(2)
            with v1:
                st.markdown(f"**{ui['vis_original']}**")
                st.image(cached_img_bytes, use_container_width=True)
            with v2:
                st.markdown(f"**{ui['vis_detections']}**")
                annotated_bytes = base64.b64decode(response["annotated_image_base64"])
                st.image(annotated_bytes, use_container_width=True)

        st.divider()

        # Categorized Field Advisory (Preventive, Biological, Chemical, Field Actions)
        render_advisory_section(
            advisory=advisory_details, 
            lang=current_lang, 
            disease_key=clean_key
        )

with tab_knowledge_base:
    st.subheader(ui["tab_kb"])
    
    st.markdown(
        "कृषि रोग ज्ञानकोश से प्रमाणित रोग लक्षण, रोकथाम और वैज्ञानिक उपचार देखें:"
        if current_lang == "Hindi" else
        "Explore verified pathogen characteristics, symptoms, and treatments from the curated database:"
    )
    
    diseases = client.get_supported_diseases()
    if diseases:
        # Create display options with Hindi names if in Hindi mode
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
        if selected_label:
            selected_raw = display_map[selected_label]
            adv = client.get_advisory(selected_raw)
            if adv:
                render_advisory_section(
                    advisory=adv, 
                    lang=current_lang, 
                    disease_key=normalize_disease_key(selected_raw)
                )
    else:
        st.info("Start the FastAPI backend to browse the live knowledge base.")

with tab_about:
    st.subheader(ui["tab_about"])
    if current_lang == "Hindi":
        st.markdown(
            """
            ### मेजर प्रोजेक्ट-I: फसल रोग पहचान एवं किसान सलाहकार प्रणाली
            **जवाहरलाल इंस्टीट्यूट ऑफ टेक्नोलॉजी, बोरावां**  
            *कंप्यूटर साइंस एवं इंजीनियरिंग / सूचना प्रौद्योगिकी विभाग*

            #### मुख्य कार्यान्वित उद्देश्य (Implemented Objectives):
            1. **YOLOv8 आधारित रीयल-टाइम रोग पहचान:** खेत की पत्तियों की फोटो में रोग के धब्बों की सटीक पहचान (`best.pt` और `best.onnx`)।
            2. **नुकसान आकलन इंजन (Severity Classification):**
               - **हल्का (Mild):** `< 10%` पत्ती क्षेत्र प्रभावित
               - **मध्यम (Moderate):** `10% - 30%` पत्ती क्षेत्र प्रभावित
               - **गंभीर (Severe):** `> 30%` पत्ती क्षेत्र प्रभावित
            3. **4-स्तंभीय किसान सलाहकार प्रणाली:** बचाव के उपाय, जैविक/प्राकृतिक उपचार, रासायनिक प्रबंधन और खेत में तुरंत करने योग्य कार्य।
            4. **संपूर्ण द्विभाषी (हिंदी एवं अंग्रेज़ी) परिणाम एवं आवाज़ सहायक:** बिना पढ़े-लिखे किसान भी 'पूरी रिपोर्ट सुनें' बटन दबाकर पूरी जांच हिंदी में सुन सकते हैं।
            5. **एआई ध्यान क्षेत्र (Feature-CAM Heatmaps) एवं एज ऑप्टिमाइजेशन:** कन्वोल्यूशनल हीटमैप और ओएनएनएक्स रनटाइम द्वारा तीव्र गति।
            """
        )
    else:
        st.markdown(
            """
            ### Major Project-I: Plant Disease Detection & Advisory System
            **Jawaharlal Institute of Technology, Borawan**  
            *Department of Computer Science & Engineering / Information Technology*

            #### Core Objectives Implemented:
            1. **YOLO-based Object Detection:** Real-time localization of foliar disease symptoms on field images (`best.pt` & `best.onnx`).
            2. **Severity Classification Engine:**
               - **Mild:** `< 10%` affected lesion area
               - **Moderate:** `10% - 30%` affected lesion area
               - **Severe:** `> 30%` affected lesion area
            3. **Structured Advisory Engine:** Multi-tiered guidance with Preventive, Biological/Organic, Chemical, and Immediate Field Actions.
            4. **Complete Bilingual Interface & Voice Assistant:** Instant English and Hindi language toggle with native SpeechSynthesis audio report playback.
            5. **Explainability & Edge Optimization:** Convolutional Feature-CAM heatmaps and ONNX Runtime edge inference engine.
            """
        )

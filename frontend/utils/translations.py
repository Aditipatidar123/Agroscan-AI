"""
AgroScan AI - Complete Bilingual Translation & Farmer Voice Script Engine
Provides comprehensive Hindi and English content for:
- 18 Disease categories (Tomato, Potato, Corn, Apple, Rice, Bell Pepper, Healthy)
- 5-Pillar Farmer Summary Card (A, B, C, D, E Questions)
- Conversational 12-point Audio Report for farmers
- Fallback resolution for N/A, All Crops, Optimal health, and status values
"""

import re
from typing import Dict, Any, List

UI_STRINGS = {
    "English": {
        "app_title": "🌱 AgroScan AI",
        "app_subtitle": "Intelligent Field-Image Crop Disease Detection, Severity Estimation & Multimodal Advisory System",
        "hero_badge": "🌿 AI CROP DIAGNOSTIC SYSTEM",
        "hero_title": "Smart Crop Health Intelligence",
        "hero_subtitle": "AI-powered crop disease detection, severity assessment, and actionable agricultural guidance.",
        "nav_tagline": "Enterprise Crop Health Intelligence Platform",
        "drop_title": "Upload Field Leaf Image",
        "drop_subtitle": "Drag & drop your leaf photo here, or browse files (Max 15MB)",
        "supported_formats": "Supported Formats: JPG, JPEG, PNG, WEBP",
        "system_settings": "⚙️ System Settings",
        "backend_endpoint": "Backend API Endpoint",
        "backend_connected": "🟢 Connected",
        "backend_disconnected": "🔴 Backend Disconnected",
        "backend_instructions": "Ensure backend is running: `uvicorn app.main:app --port 8000` inside `backend/`",
        "input_mode": "📸 Image Input Source",
        "choose_source": "Choose Input Source",
        "file_upload": "📁 File Upload",
        "live_camera": "📷 Live Camera",
        "upload_prompt": "Upload crop leaf photo from your field (JPG, PNG, WebP)...",
        "camera_prompt": "Take a photo of the crop leaf using camera",
        "model_parameters": "🎯 Diagnostic Settings",
        "conf_threshold": "Confidence Threshold",
        "show_explainability": "Generate Attention Heatmap (Feature-CAM)",
        "tab_diagnosis": "🔬 Disease Diagnosis",
        "tab_kb": "📖 Disease Knowledge Base",
        "tab_about": "ℹ️ Project Synopsis & Architecture",
        "btn_analyze": "🚀 Analyze Plant Health",
        "analyzing": "Analyzing leaf with YOLOv8, calculating severity & fetching advisory...",
        "diagnosis_complete": "Diagnostic Scan Complete!",
        "detected_label": "Detected Condition",
        "lang_selector_label": "🌐 Language / भाषा चुनें:",
        "metric_confidence": "Detection Confidence",
        "metric_lesion_area": "Affected Leaf Area",
        "metric_lesions_count": "Lesions Localized",
        "metric_latency": "Inference Latency",
        "farmer_card_title": "🌾 Farmer Diagnostic Summary (Key Action Card)",
        "q_what_disease": "A. What is the Disease?",
        "q_what_problem": "B. What problem was observed on the plant?",
        "q_how_severe": "C. How severe is this condition?",
        "q_what_to_do_now": "D. What should the farmer do right now?",
        "q_how_to_prevent": "E. How to prevent this in the future?",
        "visual_section": "🖼️ Visual Inspection & Explainability",
        "vis_original": "1. Original Leaf Image",
        "vis_detections": "2. YOLO Disease Detections",
        "vis_heatmap": "3. Attention Heatmap (Feature-CAM)",
        "advisory_section_title": "📋 Complete Agricultural Advisory & Treatment Guide",
        "scientific_name": "Scientific Name (Pathogen)",
        "host_crops": "Host Crops",
        "favorable_conditions": "Optimal Weather & Spread Factors",
        "severity_impact": "Severity Impact & Foliar Damage",
        "clinical_symptoms": "🔍 Clinical Symptoms & Identification Guide",
        "tab_preventive": "🛡️ Preventive Measures",
        "tab_biological": "🌿 Biological & Organic",
        "tab_chemical": "🧪 Chemical Management",
        "tab_field_actions": "🚜 Immediate Field Actions",
        "chem_warning": "⚠️ Always follow recommended dosage, safety withholding periods, and wear PPE (mask & gloves) when handling chemical fungicides.",
        "voice_title": "🎙️ Farmer Audio Assistant (Listen Aloud)",
        "btn_listen": "🔊 Listen to Complete Report",
        "btn_pause": "⏸️ Pause",
        "btn_resume": "▶️ Resume",
        "btn_stop": "⏹️ Stop",
        "voice_status_ready": "Click 'Listen to Complete Report' to hear the entire report aloud.",
        "voice_speaking": "Speaking in English...",
        "voice_paused": "Playback paused.",
        "voice_finished": "Report reading completed.",
        "voice_not_supported": "Browser does not support Speech Synthesis.",
        "healthy_status": "Healthy Plant (No Disease Detected)",
        "diseased_status": "Diseased Foliage Detected",
        "na_fallback": "Information not applicable / None",
        "multiple_crops": "Multiple agricultural crops",
        "consult_expert": "For critical outbreaks, consult your local agricultural extension officer."
    },
    "Hindi": {
        "app_title": "🌱 एग्रोस्कैन एआई (AgroScan AI)",
        "app_subtitle": "खेत की फसलों के रोग की पहचान, नुकसान का सटीक आकलन एवं किसान सलाहकार प्रणाली",
        "hero_badge": "🌿 एआई फसल निदान प्रणाली",
        "hero_title": "स्मार्ट फसल स्वास्थ्य इंटेलिजेंस",
        "hero_subtitle": "एआई द्वारा फसल रोग पहचान, नुकसान का सटीक आकलन एवं उपयोगी कृषि सलाह।",
        "nav_tagline": "उन्नत फसल स्वास्थ्य एवं निदान मंच",
        "drop_title": "खेत की पत्ती की फोटो अपलोड करें",
        "drop_subtitle": "पत्ती की फोटो यहाँ खींचें या फ़ाइल चुनें (अधिकतम 15MB)",
        "supported_formats": "स्वीकृत प्रारूप: JPG, JPEG, PNG, WEBP",
        "system_settings": "⚙️ सिस्टम सेटिंग्स",
        "backend_endpoint": "बैकएंड एपीआई लिंक",
        "backend_connected": "🟢 बैकएंड जुड़ा हुआ है",
        "backend_disconnected": "🔴 बैकएंड संपर्क टूटा",
        "backend_instructions": "बैकएंड शुरू करें: `backend/` में `uvicorn app.main:app --port 8000` चलाएं",
        "input_mode": "📸 फोटो इनपुट माध्यम",
        "choose_source": "फोटो का माध्यम चुनें",
        "file_upload": "📁 फ़ाइल अपलोड करें",
        "live_camera": "📷 लाइव कैमरा से फोटो खींचें",
        "upload_prompt": "खेत से पौधे या पत्ती की फोटो अपलोड करें (JPG, PNG, WebP)...",
        "camera_prompt": "कैमरे से पौधे की पत्ती की साफ फोटो खींचें",
        "model_parameters": "🎯 जांच सेटिंग्स",
        "conf_threshold": "पहचान संवेदनशीलता (Confidence)",
        "show_explainability": "एआई ध्यान क्षेत्र (Heatmap) दिखाएं",
        "tab_diagnosis": "🔬 फसल रोग जांच",
        "tab_kb": "📖 कृषि रोग ज्ञानकोश",
        "tab_about": "ℹ️ प्रोजेक्ट विवरण एवं जानकारी",
        "btn_analyze": "🚀 पौधे के स्वास्थ्य की जांच करें",
        "analyzing": "एआई मॉडल पत्ती की जांच कर रहा है, रोग और नुकसान का आकलन किया जा रहा है...",
        "diagnosis_complete": "जांच पूरी हुई! (रिपोर्ट तैयार है)",
        "detected_label": "पहचाना गया रोग",
        "lang_selector_label": "🌐 भाषा चुनें / Select Language:",
        "metric_confidence": "पहचान सटीकता (विश्वास)",
        "metric_lesion_area": "प्रभावित पत्ती क्षेत्र",
        "metric_lesions_count": "पहचाने गए रोग के धब्बे",
        "metric_latency": "जांच में लगा समय",
        "farmer_card_title": "🌾 किसान समाधान रिपोर्ट (मुख्य 5 बातें)",
        "q_what_disease": "A. बीमारी क्या है?",
        "q_what_problem": "B. पौधे में क्या समस्या दिखाई दी?",
        "q_how_severe": "C. बीमारी कितनी गंभीर है?",
        "q_what_to_do_now": "D. अभी किसान को क्या करना चाहिए?",
        "q_how_to_prevent": "E. आगे बीमारी से बचाव कैसे करें?",
        "visual_section": "🖼️ दृश्य निरीक्षण एवं एआई विश्लेषण",
        "vis_original": "1. मूल पत्ती की फोटो",
        "vis_detections": "2. बीमारी पहचान (YOLO बॉक्सेस)",
        "vis_heatmap": "3. एआई ध्यान क्षेत्र (हीटमैप)",
        "advisory_section_title": "📋 विस्तृत कृषि सलाह एवं उपचार गाइड",
        "scientific_name": "वैज्ञानिक नाम (रोगकारक फफूंद/जीवाणु)",
        "host_crops": "प्रभावित होने वाली फसलें",
        "favorable_conditions": "बीमारी फैलाने वाला अनुकूल मौसम",
        "severity_impact": "बीमारी का प्रभाव व पत्ती नुकसान",
        "clinical_symptoms": "🔍 खेत में दिखने वाले मुख्य लक्षण व पहचान",
        "tab_preventive": "🛡️ बचाव एवं रोकथाम",
        "tab_biological": "🌿 जैविक एवं प्राकृतिक उपचार",
        "tab_chemical": "🧪 रासायनिक प्रबंधन",
        "tab_field_actions": "🚜 खेत में तुरंत करने योग्य कार्य",
        "chem_warning": "⚠️ ध्यान दें: रासायनिक कीटनाशक/फफूंदनाशक का छिड़काव करते समय अनुशंसित मात्रा का ही प्रयोग करें। मास्क और दस्ताने अवश्य पहनें और स्थानीय कृषि विशेषज्ञ की सलाह लें।",
        "voice_title": "🎙️ किसान आवाज़ सहायक (पूरी रिपोर्ट बोलकर सुनें)",
        "btn_listen": "🔊 पूरी रिपोर्ट सुनें",
        "btn_pause": "⏸️ रोकें",
        "btn_resume": "▶️ जारी रखें",
        "btn_stop": "⏹️ बंद करें",
        "voice_status_ready": "'पूरी रिपोर्ट सुनें' बटन दबाकर पूरी जांच हिंदी में बोलकर सुनें।",
        "voice_speaking": "हिंदी में पूरी रिपोर्ट सुनाई जा रही है...",
        "voice_paused": "आवाज़ रोकी गई है (Paused)।",
        "voice_finished": "रिपोर्ट का वाचन सफलतापूर्वक पूरा हुआ।",
        "voice_not_supported": "आपके ब्राउज़र में आवाज़ (Speech) की सुविधा उपलब्ध नहीं है।",
        "healthy_status": "पौधा पूरी तरह स्वस्थ है (कोई बीमारी नहीं पाई गई)",
        "diseased_status": "पौधे में बीमारी के लक्षण पाए गए हैं",
        "na_fallback": "लागू नहीं / जानकारी अनुपलब्ध",
        "multiple_crops": "विभिन्न संबंधित फसलें",
        "consult_expert": "गंभीर बीमारी की स्थिति में नजदीकी कृषि विज्ञान केंद्र या कृषि विशेषज्ञ से संपर्क करें।"
    }
}

SEVERITY_TRANSLATIONS = {
    "Mild": {
        "en": "Mild (Low Damage)",
        "hi": "हल्का (शुरुआती स्तर - कम नुकसान)",
        "badge_hi": "🟢 हल्का स्तर (<10% पत्ती क्षेत्र)",
        "desc_hi": "बीमारी अभी शुरुआती स्तर पर है। पत्ती का 10% से कम भाग प्रभावित है। सावधानी और जैविक उपायों से इसे तुरंत रोका जा सकता है।"
    },
    "Moderate": {
        "en": "Moderate (Action Required)",
        "hi": "मध्यम (ध्यान देने योग्य - फैलाव जारी)",
        "badge_hi": "🟡 मध्यम स्तर (10%-30% पत्ती क्षेत्र)",
        "desc_hi": "बीमारी फैल रही है और पत्ती का 10% से 30% भाग प्रभावित है। तुरंत अनुशंसित जैविक या रासायनिक उपचार शुरू करें।"
    },
    "Severe": {
        "en": "Severe (Critical Damage)",
        "hi": "गंभीर (खतरनाक स्तर - तुरंत उपचार आवश्यक)",
        "badge_hi": "🔴 गंभीर स्तर (>30% पत्ती क्षेत्र)",
        "desc_hi": "पौधे को भारी नुकसान हो रहा है और 30% से अधिक पत्ती क्षेत्र खराब हो चुका है। प्रभावित पत्तियों को तुरंत हटाएं और फफूंदनाशक का छिड़काव करें।"
    }
}

CROP_TRANSLATIONS = {
    "Tomato": "टमाटर",
    "Potato": "आलू",
    "Corn": "मक्का (भुट्टा)",
    "Maize": "मक्का",
    "Corn (Maize)": "मक्का",
    "Eggplant": "बैंगन",
    "Pepper": "शिमला मिर्च",
    "Bell Pepper": "शिमला मिर्च",
    "Apple": "सेब",
    "Rice": "धान (चावल)",
    "Wheat": "गेहूं",
    "Multiple": "विभिन्न फसलें",
    "All Crops": "सभी संबंधित फसलें"
}

DISEASE_TRANSLATIONS = {
    "tomato_early_blight": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का अगेती झुलसा रोग (Early Blight)",
        "hi_status": "रोगग्रस्त (अगेती झुलसा संक्रमण)",
        "hi_what_is_it": "यह अल्टरनेरिया सोलेनाई नामक फफूंद से फैलने वाला रोग है जो निचली पत्तियों से शुरू होकर पूरे पौधे को सुखा देता है।",
        "hi_symptoms": "निचली पुरानी पत्तियों पर गहरे भूरे और काले रंग के गोल छल्लेदार (टारगेट/पहिए जैसे) धब्बे बनते हैं। धब्बों के चारों ओर पत्ती पीली पड़कर सूखने और झड़ने लगती है।",
        "hi_conditions": "गर्म तापमान (24-29°C) और अधिक आर्द्रता (नमी), लगातार बारिश या भारी ओस।",
        "hi_preventive": [
            "2 से 3 साल तक टमाटर वाले खेत में आलू या बैंगन की फसल न लगाएं (फसल चक्र अपनाएं)।",
            "पौधों के बीच कम से कम 60 सेमी की दूरी रखें ताकि हवा और धूप सही से मिल सके।",
            "पत्तियों पर ऊपर से पानी छिड़कने के बजाय टपक (ड्रिप) सिंचाई का उपयोग करें।",
            "पौधों की जड़ों के पास पलवार (मल्चिंग) करें ताकि मिट्टी के फफूंद के कण पत्तियों पर न उछलें।"
        ],
        "hi_biological": [
            "ट्राइकोडर्मा विरिडी या बैसिलस सबटिलिस (5 ग्राम प्रति लीटर पानी) का पत्तियों पर छिड़काव करें।",
            "सुबह या शाम के समय 0.5% से 1% कोल्ड-प्रेस्ड नीम के तेल का छिड़काव करें।",
            "कॉपर हाइड्रोक्साइड या 1% बोर्डो मिश्रण का सुरक्षात्मक छिड़काव करें।"
        ],
        "hi_chemical": [
            "शुरुआती रोकथाम के लिए क्लोरोथैलोनिल (2 ग्राम/लीटर) या मैंकोजेब 75% WP (2.5 ग्राम/लीटर) का छिड़काव करें।",
            "बीमारी अधिक होने पर एजोक्सीस्ट्रोबिन (1 मिली/लीटर) या डाइफेनोकोनाजोल 25% EC (0.5 मिली/लीटर) का उपयोग करें।"
        ],
        "hi_field_actions": [
            "रोगग्रस्त निचली पत्तियों को तुरंत काटकर खेत से दूर ले जाकर जमीन में गाड़ दें या जलाएं; खाद में न डालें।",
            "पत्तियां गीली होने पर खेत में काम न करें, इससे बीमारी तेजी से फैलती है।",
            "खेत में पानी का निकास सही रखें।"
        ]
    },
    "tomato_late_blight": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का पछेती झुलसा रोग (Late Blight)",
        "hi_status": "रोगग्रस्त (पछेती झुलसा - अत्यंत घातक)",
        "hi_what_is_it": "यह फाइटोफ्थोरा इन्फेस्टन्स फफूंद से लगने वाली बेहद खतरनाक बीमारी है जो 2-3 दिन में पूरी फसल को नष्ट कर सकती है।",
        "hi_symptoms": "पत्तियों पर पानी से भीगे हुए अनियमित, हल्के हरे से गहरे भूरे रंग के बड़े धब्बे बनते हैं जो तेजी से फैलते हैं। नमी में पत्ती की निचली सतह पर सफेद रुई जैसी फफूंद दिखाई देती है। तना काला पड़कर सड़ जाता है।",
        "hi_conditions": "ठंडा मौसम (15-21°C) और 90% से अधिक हवा में नमी (कोहरा व लगातार बारिश)।",
        "hi_preventive": [
            "केवल प्रमाणित और बीमारी-मुक्त पौध का ही उपयोग करें।",
            "आलू और टमाटर की फसल को कभी भी पास-पास न लगाएं।",
            "खेत में जलभराव बिल्कुल न होने दें।"
        ],
        "hi_biological": [
            "रोग के शुरुआती लक्षण दिखते ही कॉपर ऑक्सीक्लोराइड (2.5 ग्राम/लीटर) का छिड़काव करें।",
            "ट्राइकोडर्मा आधारित जैविक फफूंदनाशक का नियमित इस्तेमाल करें।"
        ],
        "hi_chemical": [
            "शुरुआती सुरक्षा के लिए मैंकोजेब 75% WP (2.5 ग्राम/लीटर) का छिड़काव करें।",
            "तीव्र प्रकोप होने पर सिस्टेमिक फफूंदनाशक जैसे मेटालैक्सिल + मैंकोजेब (रिडोमिल गोल्ड @ 2 ग्राम/लीटर) या साइमोक्सानिल + मैंकोजेब का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "पूरी तरह संक्रमित पौधों को तुरंत उखाड़कर खेत से बाहर जला दें।",
            "खेत में अत्यधिक नमी न रहने दें, पानी का तुरंत निकास करें।"
        ]
    },
    "tomato_bacterial_spot": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का जीवाणु पत्ती धब्बा रोग (Bacterial Spot)",
        "hi_status": "रोगग्रस्त (जीवाणु संक्रमण)",
        "hi_what_is_it": "यह जैंथोमोनास जीवाणु (बैक्टीरिया) से होता है, जो पत्तियों और फलों पर धब्बे बनाकर पैदावार घटाता है।",
        "hi_symptoms": "पत्तियों और फलों पर छोटे (2-3 मिमी), काले, पानी से भीगे हुए कोणीय धब्बे दिखाई देते हैं जिनके चारों ओर पीला घेरा बन जाता है।",
        "hi_conditions": "गर्म तापमान (25-30°C) के साथ भारी बारिश और तेज हवाएं।",
        "hi_preventive": [
            "बीज को गर्म पानी (50°C पर 25 मिनट) से उपचारित करके ही बोएं।",
            "खेत में ऊपर से पानी के तेज फव्वारों से बचें।"
        ],
        "hi_biological": [
            "तांबे (कॉपर) आधारित जैविक मिश्रण और नीम अर्क का छिड़काव करें।"
        ],
        "hi_chemical": [
            "कॉपर हाइड्रोक्साइड (2 ग्राम/लीटर) के साथ स्ट्रेप्टोमाइसिन सल्फेट / प्लांटोमाइसिन (1 ग्राम प्रति 10 लीटर पानी) मिलाकर छिड़कें।"
        ],
        "hi_field_actions": [
            "संक्रमित पौधों के अवशेषों को खेत से बाहर निकालें।",
            "काम करते समय औजारों को डेटॉल या सैनिटाइज़र से साफ रखें।"
        ]
    },
    "tomato_septoria_leaf_spot": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का सेप्टोरिया पत्ती धब्बा रोग (Septoria Leaf Spot)",
        "hi_status": "रोगग्रस्त (सेप्टोरिया फफूंद)",
        "hi_what_is_it": "यह सेप्टोरिया फफूंद से निचली पत्तियों पर अनगिनत छोटे धब्बे बनाकर पत्तियां गिरा देता है।",
        "hi_symptoms": "पत्तियों पर छोटे-छोटे गोल धब्बे बनते हैं जिनका किनारा गहरा भूरा और केंद्र हल्का भूरा या धूसर होता है। धब्बे के बीच में छोटे काले बिंदु दिखाई देते हैं।",
        "hi_conditions": "मध्यम तापमान (20-25°C) और लंबी आर्द्र अवधि।",
        "hi_preventive": [
            "निचली पुरानी पत्तियों की छंटाई करें ताकि जमीन से संपर्क न रहे।",
            "फसल कटाई के बाद खेत की गहरी जुताई करें।"
        ],
        "hi_biological": [
            "जैविक ट्राइकोडर्मा और स्यूडोमोनास फ्लूरोसेन्स (5 ग्राम/लीटर) का छिड़काव करें।"
        ],
        "hi_chemical": [
            "क्लोरोथैलोनिल या मैंकोजेब (2.5 ग्राम/लीटर) का 10-12 दिन के अंतराल पर छिड़काव करें।"
        ],
        "hi_field_actions": [
            "प्रभावित पत्तियों को हाथ से तोड़कर नष्ट करें।",
            "पौधों को सहारा देकर जमीन से ऊपर रखें।"
        ]
    },
    "tomato_leaf_mold": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का पत्ती मोल्ड/फफूंद रोग (Leaf Mold)",
        "hi_status": "रोगग्रस्त (पत्ती फफूंद)",
        "hi_what_is_it": "यह अधिक नमी में पत्तियों के नीचे मखमली फफूंद बनाकर भोजन बनाने की प्रक्रिया रोक देता है।",
        "hi_symptoms": "पत्ती की ऊपरी सतह पर हल्के हरे या पीले धब्बे और ठीक नीचे निचली सतह पर जैतून जैसे हरे या मखमली भूरे रंग की फफूंद जम जाती है।",
        "hi_conditions": "ग्रीनहाउस या खेत में 85% से अधिक नमी और 21-24°C तापमान।",
        "hi_preventive": [
            "खेत और पॉलीहाउस में हवा का आवागमन (वेंटिलेशन) बढ़ाएं।",
            "पौधों को अधिक घना न लगाएं।"
        ],
        "hi_biological": [
            "पोटेशियम बाइकार्बोनेट (3 ग्राम/लीटर) या नीम आधारित फफूंदनाशक का प्रयोग करें।"
        ],
        "hi_chemical": [
            "डाइफेनोकोनाजोल या कॉपर ऑक्सीक्लोराइड का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "हवा के प्रवाह को बढ़ाने के लिए निचली घनी पत्तियों की छंटाई करें।"
        ]
    },
    "tomato_mosaic_virus": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का मोज़ेक वायरस रोग (ToMV)",
        "hi_status": "रोगग्रस्त (विषाणु संक्रमण)",
        "hi_what_is_it": "यह एक संक्रामक विषाणु (वायरस) रोग है जो छूने, औजारों और बीजों से फैलता है।",
        "hi_symptoms": "पत्तियों पर हल्के और गहरे हरे रंग का चितकबरा (मोज़ेक) पैटर्न बनता है। पत्तियां मुड़ जाती हैं, सिकुड़ती हैं और पौधा बौना रह जाता है।",
        "hi_conditions": "संक्रमित औजारों, हाथों, बीजों या कामगारों के स्पर्श से तेजी से फैलता है।",
        "hi_preventive": [
            "वायरस-प्रतिरोधी किस्मों का चुनाव करें।",
            "खेत में काम करते समय तंबाकू या बीड़ी का उपयोग बिल्कुल न करें।"
        ],
        "hi_biological": [
            "दूध के घोल (10% स्किम्ड मिल्क) का स्प्रे करें जो वायरस के फैलाव को रोकता है।"
        ],
        "hi_chemical": [
            "वायरस के लिए कोई रासायनिक दवा नहीं होती; रसचूसक कीड़ों को रोकने के लिए इमिडाक्लोप्रिड का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "संक्रमित पौधों को तुरंत जड़ सहित उखाड़कर जला दें।",
            "काम करने के बाद हाथों को साबुन से अच्छी तरह धोएं।"
        ]
    },
    "tomato_yellow_leaf_curl": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर का पीला पत्ती मरोड़िया रोग (Leaf Curl Virus)",
        "hi_status": "रोगग्रस्त (सफेद मक्खी जनित वायरस)",
        "hi_what_is_it": "यह सफेद मक्खी द्वारा फैलाया जाने वाला वायरस है जिससे पत्तियां मुड़कर पीली हो जाती हैं और फल नहीं लगते।",
        "hi_symptoms": "पत्तियां ऊपर की ओर मुड़कर कटोरी जैसी हो जाती हैं, किनारे पीले पड़ जाते हैं। पौधा झाड़ीनुमा और बौना हो जाता है, फूल झड़ जाते हैं।",
        "hi_conditions": "गर्म और शुष्क मौसम में सफेद मक्खी (Whitefly) की अत्यधिक संख्या।",
        "hi_preventive": [
            "खेत के चारों ओर पीले चिपचिपे कार्ड (Yellow Sticky Traps - 15-20 प्रति एकड़) लगाएं।",
            "पौध को खेत में लगाने से पहले नेट हाउस में तैयार करें।"
        ],
        "hi_biological": [
            "सफेद मक्खी नियंत्रण के लिए नीम तेल (5 मिली/लीटर) या वर्टिसिलियम लेकानी (5 ग्राम/लीटर) का छिड़काव करें।"
        ],
        "hi_chemical": [
            "सफेद मक्खी के नियंत्रण हेतु थायमेथॉक्सम 25% WG (0.5 ग्राम/लीटर) या एसीटामिप्रिड का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "रोगग्रस्त पौधों को तुरंत खेत से उखाड़कर नष्ट करें।",
            "खेत के आसपास के खरपतवार नष्ट करें जहां सफेद मक्खी पनपती है।"
        ]
    },
    "tomato_healthy": {
        "crop_en": "Tomato",
        "crop_hi": "टमाटर",
        "hi_name": "टमाटर की स्वस्थ पत्ती (Healthy Tomato)",
        "hi_status": "पूरी तरह स्वस्थ (निरोगी पौधा)",
        "hi_what_is_it": "पौधे में किसी भी बीमारी, फफूंद या कीट के लक्षण नहीं हैं। फसल की बढ़वार बहुत अच्छी है।",
        "hi_symptoms": "पत्तियां सामान्य हरी, चमकदार और एक समान हैं। कोई धब्बा, झुलसा या कीड़े के लक्षण नहीं हैं।",
        "hi_conditions": "संतुलित तापमान (20-28°C) और उचित पोषण व सिंचाई।",
        "hi_preventive": [
            "संतुलित खाद (NPK और सूक्ष्म पोषक तत्व) का नियमित उपयोग जारी रखें।",
            "सप्ताह में एक बार फसल का सामान्य निरीक्षण करते रहें।"
        ],
        "hi_biological": [
            "रोग प्रतिरोधक क्षमता बनाए रखने के लिए जीवामृत या नीम अर्क का हल्का छिड़काव कर सकते हैं।"
        ],
        "hi_chemical": [
            "किसी भी रासायनिक दवा की आवश्यकता नहीं है।"
        ],
        "hi_field_actions": [
            "उचित सिंचाई और निराई-गुड़ाई जारी रखें।"
        ]
    },
    "potato_early_blight": {
        "crop_en": "Potato",
        "crop_hi": "आलू",
        "hi_name": "आलू का अगेती झुलसा रोग (Potato Early Blight)",
        "hi_status": "रोगग्रस्त (अगेती झुलसा)",
        "hi_what_is_it": "यह आलू की पत्तियों पर छल्लेदार धब्बे बनाकर पैदावार और कंदों का आकार कम कर देता है।",
        "hi_symptoms": "निचली पत्तियों पर गोल या कोणीय भूरे-काले धब्बे बनते हैं जिनमें संकेंद्रीय छल्ले (रिंग) दिखाई देते हैं। पत्तियां पीली पड़कर सूखने लगती हैं।",
        "hi_conditions": "गर्म दिन (24-28°C) और ठंडी रातें, अधिक आर्द्रता।",
        "hi_preventive": [
            "प्रमाणित बीज कंदों का ही प्रयोग करें।",
            "पौधों पर मिट्टी सही समय पर चढ़ाएं।"
        ],
        "hi_biological": [
            "ट्राइकोडर्मा विरिडी (5 ग्राम/लीटर) या नीम अर्क का छिड़काव करें।"
        ],
        "hi_chemical": [
            "मैंकोजेब 75% WP (2.5 ग्राम/लीटर) या प्रोपिनेब (2 ग्राम/लीटर) का सुरक्षात्मक छिड़काव करें।"
        ],
        "hi_field_actions": [
            "संक्रमित पत्तियों को नष्ट करें और खेत में उचित जल निकासी बनाए रखें।"
        ]
    },
    "potato_late_blight": {
        "crop_en": "Potato",
        "crop_hi": "आलू",
        "hi_name": "आलू का पछेती झुलसा रोग (Potato Late Blight)",
        "hi_status": "रोगग्रस्त (पछेती झुलसा - अत्यंत घातक)",
        "hi_what_is_it": "यह आलू का सबसे विनाशकारी रोग है जो कोहरे और बारिश में पूरे खेत को 3 दिन में सड़ा देता है।",
        "hi_symptoms": "पत्तियों के किनारों पर पानी से भीगे भूरे-काले धब्बे बनते हैं जो तेजी से पूरी पत्ती और तने को सड़ा देते हैं। पत्ती के नीचे सफेद फफूंद दिखती है।",
        "hi_conditions": "बादल छाए रहना, रुक-रुक कर बारिश, 12-20°C तापमान और 90% से अधिक नमी।",
        "hi_preventive": [
            "मौसम में बदलाव और कोहरे की चेतावनी पर नजर रखें।",
            "रोग प्रतिरोधी किस्मों जैसे कुफरी बादशाह का चयन करें।"
        ],
        "hi_biological": [
            "शुरुआत में कॉपर ऑक्सीक्लोराइड (2.5 ग्राम/लीटर) का छिड़काव करें।"
        ],
        "hi_chemical": [
            "लक्षण दिखते ही साइमोक्सानिल + मैंकोजेब (2 ग्राम/लीटर) या मेटालैक्सिल + मैंकोजेब (रिडोमिल @ 2.5 ग्राम/लीटर) का तुरंत छिड़काव करें।"
        ],
        "hi_field_actions": [
            "कंदों को संक्रमण से बचाने के लिए खुदाई से 10-12 दिन पहले पौधों की बेल (तने) काट दें।"
        ]
    },
    "potato_healthy": {
        "crop_en": "Potato",
        "crop_hi": "आलू",
        "hi_name": "आलू की स्वस्थ पत्ती (Healthy Potato)",
        "hi_status": "पूरी तरह स्वस्थ (निरोगी पौधा)",
        "hi_what_is_it": "पौधे की पत्तियां पूरी तरह निरोगी हैं और कंद बनने की प्रक्रिया सामान्य है।",
        "hi_symptoms": "पत्तियां पूरी तरह हरी, मजबूत और सामान्य हैं। कोई बीमारी या फफूंद नहीं है।",
        "hi_conditions": "उचित धूप, संतुलित नमी और पर्याप्त पोषण।",
        "hi_preventive": [
            "संतुलित सिंचाई और मिट्टी चढ़ाने का कार्य समय पर करें।"
        ],
        "hi_biological": [
            "नियमित जैव-उर्वरक का प्रयोग जारी रखें।"
        ],
        "hi_chemical": [
            "किसी भी रासायनिक दवा की आवश्यकता नहीं है।"
        ],
        "hi_field_actions": [
            "सामान्य फसल प्रबंधन जारी रखें।"
        ]
    },
    "corn_leaf_blight": {
        "crop_en": "Corn (Maize)",
        "crop_hi": "मक्का (भुट्टा)",
        "hi_name": "मक्का का पत्ती झुलसा रोग (Northern Corn Leaf Blight)",
        "hi_status": "रोगग्रस्त (मक्का पत्ती झुलसा)",
        "hi_what_is_it": "यह मक्का की पत्तियों पर लंबे सिगार जैसे धब्बे बनाकर प्रकाश संश्लेषण रोक देता है।",
        "hi_symptoms": "पत्तियों पर नाव या सिगार के आकार के लंबे (2.5 से 15 सेमी) भूरे-धूसर रंग के बड़े धब्बे बनते हैं। पूरी पत्ती झुलस जाती है।",
        "hi_conditions": "मध्यम तापमान (18-27°C) और भारी ओस या लगातार बारिश।",
        "hi_preventive": [
            "मक्का की फसल के बाद गहरी जुताई करें ताकि पुराने अवशेष मिट्टी में दब जाएं।",
            "संकर प्रतिरोधी बीजों की बुवाई करें।"
        ],
        "hi_biological": [
            "ट्राइकोडर्मा हरजिएनम (5 ग्राम/लीटर) का पत्तियों पर छिड़काव करें।"
        ],
        "hi_chemical": [
            "एजोक्सीस्ट्रोबिन + डाइफेनोकोनाजोल (1 मिली/लीटर) या मैंकोजेब 75% WP (2.5 ग्राम/लीटर) का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "निचली अत्यधिक संक्रमित पत्तियों को खेत से बाहर निकालें।"
        ]
    },
    "corn_common_rust": {
        "crop_en": "Corn (Maize)",
        "crop_hi": "मक्का (भुट्टा)",
        "hi_name": "मक्का का रतुआ/गेरुआ रोग (Corn Common Rust)",
        "hi_status": "रोगग्रस्त (रतुआ फफूंद)",
        "hi_what_is_it": "यह पत्तियों पर जंग (रतुआ) जैसे लाल-भूरे दाने बनाकर पत्तियों को सुखा देता है।",
        "hi_symptoms": "पत्ती की दोनों सतहों पर सुनहरे भूरे से लाल-भूरे रंग के उभरे हुए दाने (फुंसियां/Pustules) बन जाते हैं। हाथ लगाने पर पाउडर जैसा रतुआ लगता है।",
        "hi_conditions": "ठंडा और नम मौसम (16-25°C) और उच्च सापेक्ष आर्द्रता।",
        "hi_preventive": [
            "समय पर बुवाई करें (देर से बुवाई करने पर रतुआ अधिक आता है)।",
            "फसल में जरूरत से ज्यादा यूरिया (नाइट्रोजन) न डालें।"
        ],
        "hi_biological": [
            "घुलनशील गंधक (सल्फर 80% WDG @ 3 ग्राम/लीटर) का छिड़काव करें।"
        ],
        "hi_chemical": [
            "प्रोपिकोनाजोल 25% EC (टिल्ट @ 1 मिली/लीटर) या टेबुकोनाजोल का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "रोग के शुरुआती फुंसियां दिखते ही तुरंत छिड़काव करें।"
        ]
    },
    "corn_gray_leaf_spot": {
        "crop_en": "Corn (Maize)",
        "crop_hi": "मक्का (भुट्टा)",
        "hi_name": "मक्का का धूसर पत्ती धब्बा रोग (Gray Leaf Spot)",
        "hi_status": "रोगग्रस्त (पत्ती धब्बा)",
        "hi_what_is_it": "यह मक्का की पत्तियों की नसों के बीच आयताकार धब्बे बनाकर पत्तियों को समय से पहले मार देता है।",
        "hi_symptoms": "पत्तियों की नसों के समानांतर आयताकार, लंबे, भूरे-धूसर रंग के धब्बे बनते हैं जो बाद में आपस में मिलकर पूरी पत्ती को सुखा देते हैं।",
        "hi_conditions": "गर्म और अत्यधिक आर्द्र मौसम (25-30°C) और लगातार नमी।",
        "hi_preventive": [
            "फसल चक्र अपनाएं, लगातार उसी खेत में मक्का न बोएं।",
            "पौधों के बीच पर्याप्त दूरी रखें।"
        ],
        "hi_biological": [
            "स्यूडोमोनास फ्लूरोसेन्स (5 ग्राम/लीटर) का सुरक्षात्मक स्प्रे करें।"
        ],
        "hi_chemical": [
            "एजोक्सीस्ट्रोबिन (1 मिली/लीटर) या पायराक्लोस्ट्रोबिन का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "संक्रमित अवशेषों को जलाएं या गहरी जुताई से दबाएं।"
        ]
    },
    "apple_scab": {
        "crop_en": "Apple",
        "crop_hi": "सेब",
        "hi_name": "सेब का स्कैब (दाग) रोग (Apple Scab)",
        "hi_status": "रोगग्रस्त (फलों और पत्तियों का दाग)",
        "hi_what_is_it": "यह सेब के फलों और पत्तियों पर काले खुरदरे दाग बनाकर फल की गुणवत्ता खराब कर देता है।",
        "hi_symptoms": "पत्तियों और फलों पर जैतूनी-हरे से काले रंग के गोल, मखमली धब्बे बनते हैं। फल विकृत हो जाते हैं और उन पर दरारें पड़ जाती हैं।",
        "hi_conditions": "वसंत ऋतु में ठंडा, नम मौसम और लगातार बारिश।",
        "hi_preventive": [
            "सर्दियों में पेड़ों से गिरी सभी सूखी पत्तियों को इकट्ठा करके नष्ट करें।",
            "बगीचे में हवा और धूप के लिए पेड़ों की उचित छंटाई करें।"
        ],
        "hi_biological": [
            "सर्दियों में पेड़ पर कॉपर सल्फेट / बोर्डो मिश्रण का छिड़काव करें।"
        ],
        "hi_chemical": [
            "कैप्टन 50% WP (2.5 ग्राम/लीटर) या डाइफेनोकोनाजोल (0.5 मिली/लीटर) का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "गिरे हुए संक्रमित फलों को तुरंत बगीचे से हटाएं।"
        ]
    },
    "bell_pepper_bacterial_spot": {
        "crop_en": "Bell Pepper",
        "crop_hi": "शिमला मिर्च",
        "hi_name": "शिमला मिर्च का जीवाणु धब्बा रोग (Bacterial Spot)",
        "hi_status": "रोगग्रस्त (जीवाणु धब्बा)",
        "hi_what_is_it": "यह जीवाणु रोग पत्तियों को पीला करके गिरा देता है और फलों पर काले चकत्ते बना देता है।",
        "hi_symptoms": "पत्तियों पर छोटे, गोल, गहरे भूरे धब्बे बनते हैं जिनका केंद्र फटा हुआ दिखता है। पत्तियां पीली होकर तेजी से झड़ जाती हैं।",
        "hi_conditions": "गर्म (25-32°C) और भारी वर्षा वाला मौसम।",
        "hi_preventive": [
            "प्रमाणित रोग-मुक्त बीजों का ही उपयोग करें।",
            "टपक सिंचाई का प्रयोग करें।"
        ],
        "hi_biological": [
            "कॉपर हाइड्रोक्साइड के साथ जैविक फफूंदनाशक का छिड़काव करें।"
        ],
        "hi_chemical": [
            "कॉपर ऑक्सीक्लोराइड (2.5 ग्राम/लीटर) + स्ट्रेप्टोसाइक्लिन (1 ग्राम प्रति 10 लीटर) का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "रोगग्रस्त पौधों की छंटाई करें और औजारों को साफ रखें।"
        ]
    },
    "rice_blast": {
        "crop_en": "Rice",
        "crop_hi": "धान (चावल)",
        "hi_name": "धान का झोंका रोग (Rice Blast)",
        "hi_status": "रोगग्रस्त (झोंका/ब्लास्ट)",
        "hi_what_is_it": "यह धान की पत्तियों और बालियों की गर्दन पर आंख जैसे धब्बे बनाकर फसल को तबाह कर देता है।",
        "hi_symptoms": "पत्तियों पर आंख या धुरी के आकार के धब्बे बनते हैं जिनका केंद्र भूरा-सफेद और किनारा गहरा कत्थई होता है। बालियों की गर्दन काली पड़कर टूट जाती है।",
        "hi_conditions": "अधिक आर्द्रता (>90%), रात का ठंडा तापमान (20°C) और अधिक यूरिया का उपयोग।",
        "hi_preventive": [
            "खेत में अत्यधिक यूरिया (नाइट्रोजन) देने से बचें; पोटाश की संतुलित मात्रा डालें।",
            "बीज को कार्बेन्डाजिम (2 ग्राम/किग्रा) से उपचारित करके बोएं।"
        ],
        "hi_biological": [
            "स्यूडोमोनास फ्लूरोसेन्स (10 ग्राम/किग्रा बीज उपचार और 5 ग्राम/लीटर फोलियर स्प्रे) करें।"
        ],
        "hi_chemical": [
            "ट्राइसाइक्लाजोल 75% WP (बाण / बीम @ 0.6 ग्राम/लीटर) या आइसोप्रोपियोलेन (1.5 मिली/लीटर) का छिड़काव करें।"
        ],
        "hi_field_actions": [
            "रोग के लक्षण दिखते ही खेत में पानी का स्तर नियंत्रित करें और तुरंत अनुशंसित कवकनाशी छिड़कें।"
        ]
    },
    "healthy_plant": {
        "crop_en": "Plant",
        "crop_hi": "पौधा",
        "hi_name": "स्वस्थ पौधा (Healthy Plant)",
        "hi_status": "पूरी तरह स्वस्थ (कोई रोग नहीं)",
        "hi_what_is_it": "पौधे की पत्तियां और शाखाएं पूरी तरह हरी, मजबूत और निरोगी हैं।",
        "hi_symptoms": "पत्तियां और पौधे पूरी तरह स्वस्थ, हरे और विकार-मुक्त हैं। किसी बीमारी या पोषक तत्व की कमी के लक्षण नहीं हैं।",
        "hi_conditions": "उत्कृष्ट कृषि वातावरण और संतुलित पोषण।",
        "hi_preventive": [
            "उचित खाद, उर्वरक और समय पर सिंचाई की वर्तमान व्यवस्था जारी रखें।",
            "समय-समय पर खेत की निगरानी करते रहें।"
        ],
        "hi_biological": [
            "जैविक खाद, वर्मीकम्पोस्ट और गो-आधारित जीवामृत का उपयोग करते रहें।"
        ],
        "hi_chemical": [
            "किसी भी रासायनिक दवा की आवश्यकता नहीं है।"
        ],
        "hi_field_actions": [
            "सामान्य कृषि कार्य जारी रखें।"
        ]
    }
}

ALIASES = {
    "northern_corn_leaf_blight": "corn_leaf_blight",
    "northern_corn_leaf_blight_(nclb)": "corn_leaf_blight",
    "corn_leaf_blight": "corn_leaf_blight",
    "nclb": "corn_leaf_blight",
    "corn_gray_leaf_spot": "corn_gray_leaf_spot",
    "corn_gray_leaf_spot_(gls)": "corn_gray_leaf_spot",
    "gls": "corn_gray_leaf_spot",
    "corn_common_rust": "corn_common_rust",
    "corn_rust": "corn_common_rust",
    "tomato_yellow_leaf_curl": "tomato_yellow_leaf_curl",
    "tomato_yellow_leaf_curl_virus_(tylcv)": "tomato_yellow_leaf_curl",
    "tylcv": "tomato_yellow_leaf_curl",
    "tomato_mosaic_virus": "tomato_mosaic_virus",
    "tomato_mosaic_virus_(tomv)": "tomato_mosaic_virus",
    "tomv": "tomato_mosaic_virus",
    "tomato_healthy_foliage": "tomato_healthy",
    "tomato_healthy": "tomato_healthy",
    "potato_healthy_foliage": "potato_healthy",
    "potato_healthy": "potato_healthy",
    "healthy_plant": "healthy_plant",
    "healthy_plant_(no_disease_detected)": "healthy_plant",
    "healthy": "healthy_plant"
}

def normalize_disease_key(raw_name: str) -> str:
    """Normalizes any disease string into one of the 18 canonical keys."""
    if not raw_name:
        return "healthy_plant"
    
    clean = raw_name.strip().lower().replace(" ", "_").replace("-", "_")
    if clean in ALIASES:
        return ALIASES[clean]
    if clean in DISEASE_TRANSLATIONS:
        return clean
        
    for alias, target in ALIASES.items():
        if alias in clean or clean in alias:
            return target
            
    for key in DISEASE_TRANSLATIONS.keys():
        if key in clean or clean in key:
            return key
            
    return "healthy_plant" if "healthy" in clean else "tomato_early_blight"

def get_farmer_summary_points(
    disease_key: str,
    disease_name: str,
    is_healthy: bool,
    severity_level: str,
    severity_pct: float,
    advisory: Dict[str, Any],
    lang: str = "English"
) -> Dict[str, str]:
    """
    Returns concise answers to the 5 critical farmer questions:
    A. What is the disease?
    B. What problem was seen?
    C. How severe is it?
    D. What should farmer do right now?
    E. How to prevent in future?
    """
    key = normalize_disease_key(disease_key)
    trans = DISEASE_TRANSLATIONS.get(key, {})
    
    if lang == "Hindi":
        if is_healthy or "healthy" in key:
            return {
                "what": "पौधा पूरी तरह स्वस्थ है (निरोगी फसल)।",
                "problem": "पत्तियों की जांच में किसी भी बीमारी या कीट के लक्षण नहीं मिले हैं।",
                "severity": "उत्कृष्ट स्वास्थ्य (0% नुकसान)।",
                "immediate": "पौधों में सामान्य सिंचाई और पोषण जारी रखें; किसी दवा की आवश्यकता नहीं है।",
                "prevention": "फसल का साप्ताहिक निरीक्षण जारी रखें और खेत में स्वच्छता बनाए रखें।"
            }
        
        hi_name = trans.get("hi_name", disease_name)
        what_is_it = trans.get("hi_what_is_it", f"{hi_name} एक फंगल/बैक्टीरियल संक्रमण है।")
        symptoms = trans.get("hi_symptoms") or advisory.get("symptoms", "पत्तियों पर धब्बे और पीलापन।")
        sev_info = SEVERITY_TRANSLATIONS.get(severity_level, {})
        sev_label = sev_info.get("hi", severity_level)
        
        actions = trans.get("hi_field_actions") or advisory.get("field_actions", [])
        imm_text = actions[0] if actions else "रोगग्रस्त पत्तियों को खेत से बाहर निकालकर नष्ट करें।"
        
        prev = trans.get("hi_preventive") or advisory.get("preventive_measures", [])
        prev_text = prev[0] if prev else "उचित फसल चक्र अपनाएं और पौधों के बीच पर्याप्त दूरी रखें।"
        
        return {
            "what": f"{hi_name} — {what_is_it}",
            "problem": f"पत्तियों पर {symptoms}",
            "severity": f"{sev_label} (लगभग {severity_pct:.1f}% पत्ती क्षेत्र प्रभावित)।",
            "immediate": f"1. {imm_text} 2. गीली पत्तियों पर काम न करें और खेत में जलभराव न होने दें।",
            "prevention": f"{prev_text} जैविक उपचार के रूप में नीम तेल या ट्राइकोडर्मा का छिड़काव करें।"
        }
    else:
        if is_healthy or "healthy" in key:
            return {
                "what": "Healthy Plant (No Disease Detected).",
                "problem": "Diagnostic scan shows healthy foliage without pathogen lesions.",
                "severity": "Optimal Health (0% leaf area affected).",
                "immediate": "Continue standard irrigation and balanced fertilizer; no treatment needed.",
                "prevention": "Maintain regular weekly scouting and field hygiene."
            }
            
        sev_info = SEVERITY_TRANSLATIONS.get(severity_level, {})
        sev_label = sev_info.get("en", severity_level)
        symptoms = advisory.get("symptoms", "Discolored lesions detected on foliage.")
        actions = advisory.get("field_actions", [])
        imm_text = actions[0] if actions else "Prune and safely destroy infected foliage."
        prev = advisory.get("preventive_measures", [])
        prev_text = prev[0] if prev else "Practice crop rotation and proper plant spacing."
        
        return {
            "what": f"{disease_name} (Foliar Pathogen Infection).",
            "problem": f"{symptoms}",
            "severity": f"{sev_label} (~{severity_pct:.1f}% leaf area affected).",
            "immediate": f"1. {imm_text} 2. Ensure proper soil drainage and avoid handling wet plants.",
            "prevention": f"{prev_text} Apply preventive organic bio-fungicides if weather remains humid."
        }

def get_translated_advisory(advisory: Dict[str, Any], lang: str = "English", disease_key: str = "") -> Dict[str, Any]:
    """
    Translates raw advisory details into farmer-friendly Hindi if lang == 'Hindi'.
    Resolves N/A, Multiple, and all fallbacks seamlessly.
    """
    if lang == "English" or not advisory:
        return advisory

    key = normalize_disease_key(disease_key or advisory.get("disease_name", ""))
    matched_trans = DISEASE_TRANSLATIONS.get(key, {})

    translated = dict(advisory)
    orig_name = advisory.get("disease_name", key.replace("_", " ").title())
    hi_name = matched_trans.get("hi_name", orig_name)
    translated["disease_name"] = f"{orig_name} ({hi_name})" if orig_name != hi_name else hi_name
    
    # Symptoms
    if "hi_symptoms" in matched_trans:
        translated["symptoms"] = matched_trans["hi_symptoms"]
        
    # Environmental conditions
    if "hi_conditions" in matched_trans:
        translated["favorable_conditions"] = matched_trans["hi_conditions"]
    elif translated.get("favorable_conditions") in ["N/A", None, ""]:
        translated["favorable_conditions"] = "सामान्य मौसम"

    # Severity note translation
    orig_sev_note = advisory.get("severity_note", "")
    for lvl in ["Mild", "Moderate", "Severe"]:
        if lvl.lower() in orig_sev_note.lower():
            translated["severity_note"] = SEVERITY_TRANSLATIONS[lvl]["desc_hi"]
            break

    # Action pillars
    if "hi_preventive" in matched_trans:
        translated["preventive_measures"] = matched_trans["hi_preventive"]
    if "hi_biological" in matched_trans:
        translated["biological_organic_treatments"] = matched_trans["hi_biological"]
    if "hi_chemical" in matched_trans:
        translated["chemical_management"] = matched_trans["hi_chemical"]
    if "hi_field_actions" in matched_trans:
        translated["field_actions"] = matched_trans["hi_field_actions"]

    # Affected Crops in Hindi
    crops = advisory.get("affected_crops", [])
    if crops:
        translated["affected_crops"] = [CROP_TRANSLATIONS.get(c, c) for c in crops]
    else:
        translated["affected_crops"] = ["विभिन्न फसलें"]

    return translated

def build_voice_script(
    disease_key: str,
    disease_name: str,
    confidence: float,
    severity_level: str,
    severity_pct: float,
    advisory: Dict[str, Any],
    lang: str = "English"
) -> str:
    """
    Builds a complete, 12-point conversational speech narrative tailored for farmers.
    Covers:
    1. Healthy vs diseased status
    2. Crop name
    3. Simple disease name
    4. Confidence percentage explained simply
    5. Severity level and affected leaf area percentage
    6. Symptoms and their meaning
    7. Environmental cause / spread factor
    8. Step-by-step immediate field actions
    9. Prevention measures
    10. Biological & organic management
    11. Chemical treatment guidance (with caution)
    12. Follow-up and agriculture expert advice
    """
    key = normalize_disease_key(disease_key or disease_name)
    is_healthy = "healthy" in key or "healthy" in disease_name.lower()
    trans = DISEASE_TRANSLATIONS.get(key, {})

    if lang == "Hindi":
        if is_healthy:
            return (
                "नमस्ते किसान भाई। आपकी पत्तियों की जाँच पूरी हो गई है। "
                "जाँच में बीमारी के कोई भी स्पष्ट लक्षण नहीं मिले हैं और आपका पौधा पूरी तरह स्वस्थ दिखाई दे रहा है। "
                "पत्तियों पर किसी भी हानिकारक फफूंद, कीड़े या जीवाणु के धब्बे नहीं हैं। "
                "आप पौधों में संतुलित खाद, समय पर सिंचाई और नियमित देखभाल इसी प्रकार जारी रखें। "
                "हफ्ते में एक बार खेत की सामान्य निगरानी अवश्य करते रहें। धन्यवाद।"
            )

        crop_hi = trans.get("crop_hi", "फसल")
        hi_name = trans.get("hi_name", disease_name)
        sev_info = SEVERITY_TRANSLATIONS.get(severity_level, {})
        hi_sev = sev_info.get("hi", severity_level)
        
        # Build sentences
        sentences = []
        sentences.append("नमस्ते किसान भाई। आपकी फसल की जाँच पूरी हो गई है।")
        sentences.append(f"आपके {crop_hi} के पौधे में {hi_name} के लक्षण दिखाई दे रहे हैं।")
        sentences.append(f"एआई मॉडल लगभग {confidence:.1f} प्रतिशत सटीकता के साथ इसकी पुष्टि कर रहा है।")
        sentences.append(f"बीमारी का स्तर {hi_sev} है, और लगभग {severity_pct:.1f} प्रतिशत पत्ती क्षेत्र प्रभावित दिखाई दे रहा है।")
        
        # Symptoms
        symptoms = trans.get("hi_symptoms") or advisory.get("symptoms", "")
        if symptoms:
            sentences.append(f"पत्तियों पर दिखने वाले लक्षण: {symptoms}")
            
        # Conditions / Why affected
        conditions = trans.get("hi_conditions") or advisory.get("favorable_conditions", "")
        if conditions and conditions != "N/A":
            sentences.append(f"यह बीमारी {conditions} के कारण तेजी से पनप सकती है।")
            
        # Immediate actions
        actions = trans.get("hi_field_actions") or advisory.get("field_actions", [])
        if actions:
            action_text = " और ".join(actions[:2])
            sentences.append(f"खेत में अभी तुरंत क्या करें: सबसे पहले {action_text}।")
            
        # Prevention
        prev = trans.get("hi_preventive") or advisory.get("preventive_measures", [])
        if prev:
            sentences.append(f"आगे बचाव के लिए: {prev[0]}।")
            
        # Biological
        bio = trans.get("hi_biological") or advisory.get("biological_organic_treatments", [])
        if bio:
            sentences.append(f"जैविक उपचार में: {bio[0]}।")
            
        # Chemical guidance with caution
        chem = trans.get("hi_chemical") or advisory.get("chemical_management", [])
        if chem:
            sentences.append(f"यदि बीमारी का फैलाव अधिक हो, तो रासायनिक उपाय के रूप में {chem[0]}।")
            
        sentences.append("कृपया ध्यान दें: किसी भी रासायनिक दवा का उपयोग स्थानीय कृषि विशेषज्ञ की सलाह और दवा के लेबल के अनुसार ही करें।")
        sentences.append("फसल की नियमित निगरानी करते रहें और आवश्यकता पड़ने पर नजदीकी कृषि विज्ञान केंद्र से संपर्क करें।")
        
        return " ".join(sentences)

    else:
        # English Narrative
        if is_healthy:
            return (
                "Hello farmer friend. The plant health diagnosis is complete. "
                "Good news! The diagnostic scan shows no clear symptoms of plant disease, and your crop appears healthy. "
                "No harmful fungal spots, bacterial lesions, or pest damage were detected on the foliage. "
                "Continue balanced irrigation, proper nutrient management, and regular field scouting. Thank you."
            )

        crop_en = trans.get("crop_en", "Crop")
        sentences = []
        sentences.append("Hello farmer friend. The plant health diagnosis is complete.")
        sentences.append(f"Your {crop_en} plant shows clear symptoms of {disease_name}.")
        sentences.append(f"The AI model confirms this diagnosis with {confidence:.1f} percent confidence.")
        sentences.append(f"The disease severity is classified as {severity_level}, affecting approximately {severity_pct:.1f} percent of the foliage area.")
        
        symptoms = advisory.get("symptoms", "")
        if symptoms:
            sentences.append(f"Observed leaf symptoms: {symptoms}")
            
        conditions = advisory.get("favorable_conditions", "")
        if conditions and conditions != "N/A":
            sentences.append(f"Environmental spread factors include: {conditions}.")
            
        actions = advisory.get("field_actions", [])
        if actions:
            sentences.append(f"Immediate field actions to take right now: First, {actions[0]}.")
            
        prev = advisory.get("preventive_measures", [])
        if prev:
            sentences.append(f"Future prevention measures: {prev[0]}.")
            
        bio = advisory.get("biological_organic_treatments", [])
        if bio:
            sentences.append(f"Biological and organic management: {bio[0]}.")
            
        chem = advisory.get("chemical_management", [])
        if chem:
            sentences.append(f"For chemical intervention if the outbreak is severe: {chem[0]}.")
            
        sentences.append("Caution: Always follow chemical product labels, use protective equipment, and consult your local agricultural extension officer before spraying.")
        sentences.append("Continue regular crop monitoring for the best yield.")
        
        return " ".join(sentences)

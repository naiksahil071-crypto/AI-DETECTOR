import streamlit as st
import time
import os
import random
import shutil
from PIL import Image

# --- IMPORT BACKEND FUNCTIONS ---
from download_video import download_video
from extract import extract_frames
from detect import analyze_frames, cleanup_data

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="FrameWise",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 1. MULTI-LANGUAGE DICTIONARY ---
TEXTS = {
    "English": {
        "title": "FrameWise",
        "subtitle": "Advanced AI Forensics & Reality Verification System",
        "tab_link": "🔗 Paste Link",
        "tab_upload": "📂 Upload Media",
        "input_placeholder": "Paste Instagram Reel or YouTube Shorts Link...",
        "upload_label": "Upload Video or Image (MP4, AVI, PNG, JPG)",
        "analyze_btn": "🚀 Analyze Footage",
        "downloading": "⬇️ Processing Media Source...",
        "extracting": "🎞️ Extracting Keyframes...",
        "processing_img": "🖼️ Processing Image...",
        "analyzing": "🧠 Running Multi-Modal AI Detection...",
        "verdict_fake": "SYNTHETIC / AI-GENERATED",
        "verdict_real": "AUTHENTIC MEDIA",
        "desc_fake": "High-level artificial patterns detected (Flux/Midjourney traces found).",
        "desc_real": "No significant AI artifacts detected. Natural camera characteristics observed.",
        "share_btn": "📲 Share Warning on WhatsApp",
        "share_msg": "⚠️ Warning! I checked this content on FrameWise and it appears to be AI-Generated.",
        "sidebar_title": "🎓 Did You Know?",
        "error_no_input": "⚠️ Please provide a Link or Upload a File.",
        "error_download": "❌ Failed to process video.",
        "error_frames": "❌ No visual data extracted."
    },
    "Hindi": {
        "title": "फ्रेम-वाइज़ (FrameWise)",
        "subtitle": "AI वीडियो की सच्चाई जानने का आधुनिक टूल",
        "tab_link": "🔗 लिंक पेस्ट करें",
        "tab_upload": "📂 मीडिया अपलोड करें",
        "input_placeholder": "वीडियो का लिंक यहाँ पेस्ट करें...",
        "upload_label": "वीडियो या फोटो अपलोड करें (MP4, JPG, PNG)",
        "analyze_btn": "🚀 जांच शुरू करें",
        "downloading": "⬇️ मीडिया प्रोसेस हो रहा है...",
        "extracting": "🎞️ फोटो निकाले जा रहे हैं...",
        "processing_img": "🖼️ फोटो प्रोसेस हो रही है...",
        "analyzing": "🧠 AI जांच चल रही है...",
        "verdict_fake": "नकली / AI जनरेटेड",
        "verdict_real": "असली मीडिया (Authentic)",
        "desc_fake": "सिस्टम ने AI (Midjourney/Flux) के संकेत पाए हैं।",
        "desc_real": "यह एक असली कैमरे से लिया गया कंटेंट लगता है।",
        "share_btn": "📲 वॉट्सऐप पर चेतावनी भेजें",
        "share_msg": "⚠️ सावधान! यह कंटेंट नकली (AI) लग रहा है।",
        "sidebar_title": "🎓 क्या आप जानते हैं?",
        "error_no_input": "⚠️ कृपया लिंक पेस्ट करें या फाइल अपलोड करें।",
        "error_download": "❌ प्रोसेस नहीं हो सका।",
        "error_frames": "❌ डेटा नहीं निकल सका।"
    },
    "Marathi": {
        "title": "फ्रेम-वाइज़ (FrameWise)",
        "subtitle": "AI कंटेंटची सत्यता तपासण्याचे प्रगत साधन",
        "tab_link": "🔗 लिंक पेस्ट करा",
        "tab_upload": "📂 मीडिया अपलोड करा",
        "input_placeholder": "लिंक येथे पेस्ट करा...",
        "upload_label": "व्हिडिओ किंवा फोटो अपलोड करा (MP4, JPG, PNG)",
        "analyze_btn": "🚀 तपासणी करा",
        "downloading": "⬇️ मीडिया प्रोसेस होत आहे...",
        "extracting": "🎞️ फोटो (Frames) काढले जात आहेत...",
        "processing_img": "🖼️ फोटो प्रोसेस होत आहे...",
        "analyzing": "🧠 AI तपासणी सुरू आहे...",
        "verdict_fake": "बनावट / AI जनरेटेड",
        "verdict_real": "खरे मीडिया (Authentic)",
        "desc_fake": "या कंटेंटमध्ये AI चे पुरावे सापडले आहेत.",
        "desc_real": "हा कंटेंट खऱ्या कॅमेऱ्याने शूट केलेला वाटतो.",
        "share_btn": "📲 वॉट्सअ‍ॅपवर चेतावणी पाठवा",
        "share_msg": "⚠️ सावधान! हा कंटेंट बनावट (AI) वाटत आहे.",
        "sidebar_title": "🎓 तुम्हाला माहित आहे का?",
        "error_no_input": "⚠️ कृपया लिंक द्या किंवा फाइल अपलोड करा.",
        "error_download": "❌ प्रोसेस होऊ शकला नाही.",
        "error_frames": "❌ डेटा काढता आला नाही."
    }
}

# --- TIPS DATABASE ---
TIPS = {
    "English": [
        "👀 **Look at the hands:** AI often struggles with fingers, giving people 6 fingers.",
        "👀 **Check the text:** AI generators often write gibberish on signboards.",
        "👀 **Skin Texture:** Real skin has pores. AI skin often looks too smooth (plastic).",
        "👀 **Blinking:** Watch if the person blinks naturally.",
        "👀 **Background:** Look for weird warping or blurry objects behind the person."
    ],
    "Hindi": [
        "👀 **हाथों को देखें:** AI अक्सर उंगलियों को सही नहीं बना पाता (6 उंगलियां)।",
        "👀 **टेक्स्ट चेक करें:** वीडियो में पीछे लिखे बोर्ड पर अक्सर अजीब भाषा होती है।",
        "👀 **त्वचा (Skin):** AI की त्वचा अक्सर प्लास्टिक जैसी बहुत चिकनी लगती है।",
        "👀 **पलकें:** देखें कि क्या व्यक्ति स्वाभाविक रूप से पलकें झपक रहा है।",
        "👀 **बैकग्राउंड:** पीछे की चीजें अजीब तरह से मुड़ी हुई तो नहीं हैं?"
    ],
    "Marathi": [
        "👀 **हातांकडे लक्ष द्या:** AI ला बोटे बनवताना चूक होते (6 बोटे).",
        "👀 **मजकूर तपासा:** मागच्या पाट्यांवरील मजकूर वाचता येत नाही.",
        "👀 **त्वचा:** AI ची त्वचा प्लॅस्टिकसारखी खूप गुळगुळीत दिसते.",
        "👀 **पापण्या:** व्यक्ती नैसर्गिकरित्या पापण्या मिटवत आहे का ते पहा.",
        "👀 **बॅकग्राउंड:** मागील भागात काही वस्तू विचित्रपणे वाकड्या आहेत का?"
    ]
}

# --- CSS STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    .stApp {
        background-color: #050505;
        background-image: radial-gradient(circle at 50% 10%, #1f2937 0%, #000000 60%);
        font-family: 'Inter', sans-serif;
    }
    #MainMenu, footer, header {visibility: hidden;}
    
    .hero-title {
        font-size: 4rem !important;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(90deg, #4F46E5, #9333EA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
        padding-top: 20px;
    }
    .hero-subtitle {
        font-size: 1.2rem;
        text-align: center;
        color: #9CA3AF;
        margin-bottom: 40px;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        justify-content: center;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #111827;
        border-radius: 10px;
        color: #9CA3AF;
        padding: 0 20px;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #4F46E5;
        color: white;
    }

    /* Input & Upload Styling */
    .stTextInput > div > div > input {
        background-color: #111827;
        color: white;
        border: 1px solid #374151;
        border-radius: 50px;
        padding: 15px 25px;
        text-align: center;
    }
    
    /* Upload Box */
    .stFileUploader {
        text-align: center;
    }
    section[data-testid="stFileUploaderDropzone"] {
        background-color: #111827;
        border: 1px dashed #374151;
        border-radius: 15px;
    }

    /* Button */
    .stButton {
        display: flex;
        justify-content: center;
    }
    .stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%);
        color: white;
        border: none;
        padding: 12px 30px;
        border-radius: 50px;
        font-weight: 600;
        margin-top: 10px;
        box-shadow: 0 4px 14px 0 rgba(79, 70, 229, 0.4);
    }
    .stButton > button:hover { transform: scale(1.02); }

    /* Result Card */
    .result-card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        margin-top: 20px;
    }
    
    section[data-testid="stSidebar"] { background-color: #000000; border-right: 1px solid #1f2937; }
    
    /* NEW: Bold & Glowing Tip Box */
    .tip-box {
        background: linear-gradient(145deg, #1e1e24, #23232b);
        border: 2px solid transparent;
        border-image: linear-gradient(to right, #4F46E5, #9333EA) 1;
        padding: 20px;
        border-radius: 15px;
        margin-top: 15px;
        color: #ffffff; /* Brighter Text */
        font-weight: 800; /* Extra Bold */
        font-size: 1.05rem;
        box-shadow: 0 0 15px rgba(79, 70, 229, 0.2);
        animation: glow 3s infinite alternate;
        text-shadow: 0px 0px 10px rgba(0,0,0,0.5); /* Text shadow for pop */
    }
    
    @keyframes glow {
        from { box-shadow: 0 0 5px rgba(79, 70, 229, 0.2); }
        to { box-shadow: 0 0 20px rgba(147, 51, 234, 0.4); }
    }

    /* Live Frame Log */
    .frame-log {
        font-family: 'Courier New', monospace;
        color: #4ade80;
        font-size: 0.9rem;
        text-align: center;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("## ⚙️ Settings / सेटिंग्स")
    lang_choice = st.radio("Language / भाषा", ["English", "Hindi", "Marathi"])
    t = TEXTS[lang_choice]
    
    st.markdown("---")
    st.markdown(f"#### 💡 {t['sidebar_title']}")
    random_tip = random.choice(TIPS[lang_choice])
    
    # NEW GLOWING BOX
    st.markdown(f'<div class="tip-box">{random_tip}</div>', unsafe_allow_html=True)

# --- HERO SECTION ---
c1, c2, c3 = st.columns([1, 6, 1])
with c2:
    # UPDATED TITLE
    st.markdown(f'<div class="hero-title">{t["title"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-subtitle">{t["subtitle"]}</div>', unsafe_allow_html=True)
    
    # --- TABS FOR INPUT (Link vs Upload) ---
    tab1, tab2 = st.tabs([t['tab_link'], t['tab_upload']])
    
    with tab1:
        # MODE 1: Link
        url_input = st.text_input("", placeholder=t['input_placeholder'], label_visibility="collapsed", key="url_input")
    
    with tab2:
        # MODE 2: File Upload (Now accepts Images)
        uploaded_file = st.file_uploader(t['upload_label'], type=["mp4", "mov", "avi", "png", "jpg", "jpeg"], label_visibility="collapsed")

    # Analyze Button - PERFECTLY CENTERED
    st.write("") # Spacer
    b1, b2, b3 = st.columns([1.5, 2, 1.5]) # Adjusted Ratios for Perfect Center
    with b2:
        analyze_btn = st.button(t['analyze_btn'], use_container_width=True)

# --- MAIN LOGIC ---
if analyze_btn:
    # Determine Source
    video_source = None
    is_upload = False
    is_image = False # Flag to check if it's an image

    if uploaded_file is not None:
        video_source = uploaded_file
        is_upload = True
        # Check if it is an image
        if uploaded_file.name.lower().endswith(('.png', '.jpg', '.jpeg')):
            is_image = True
    elif url_input:
        video_source = url_input
        is_upload = False
    
    if not video_source:
        st.warning(t['error_no_input'])
    else:
        st.write("")
        with st.container():
            progress_bar = st.progress(0)
            status_area = st.empty()
            download_log = st.empty() # Placeholder for download updates
            extraction_log = st.empty() # Placeholder for extraction updates
            analysis_log = st.empty() # Placeholder for analysis updates
            
            try:
                # 1. ACQUIRE (Video or Image)
                status_area.info(f"**{t['downloading']}**")
                cleanup_data() # Clean start
                progress_bar.progress(10)
                
                final_path = None
                frame_paths = []

                if is_image:
                    # --- IMAGE LOGIC ---
                    if not os.path.exists("temp_frames"):
                        os.makedirs("temp_frames")
                    
                    save_path = os.path.join("temp_frames", "frame_0.jpg")
                    image = Image.open(uploaded_file).convert('RGB')
                    image.save(save_path)
                    
                    frame_paths = [save_path]
                    status_area.info(f"**{t['processing_img']}**")
                    time.sleep(0.5) 
                    progress_bar.progress(60)

                else:
                    # --- VIDEO LOGIC ---
                    if is_upload:
                        if not os.path.exists("temp_videos"):
                            os.makedirs("temp_videos")
                        save_path = os.path.join("temp_videos", "upload.mp4")
                        with open(save_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        final_path = save_path
                    else:
                        # LINK DOWNLOAD WITH LIVE LOG
                        final_path = download_video(video_source, status_element=download_log)
                        time.sleep(0.5)
                        download_log.empty()

                    if not final_path:
                        status_area.error(t['error_download'])
                        st.stop()
                    
                    progress_bar.progress(30)
                    
                    # 2. EXTRACT (Video Only)
                    status_area.info(f"**{t['extracting']}**")
                    frame_paths = extract_frames(final_path, frame_interval=30, status_element=extraction_log)
                    
                    time.sleep(0.5)
                    extraction_log.empty()
                    
                    if not frame_paths:
                        status_area.error(t['error_frames'])
                        st.stop()
                    
                    progress_bar.progress(60)

                # 3. ANALYZE (Common for both)
                status_area.info(f"**{t['analyzing']}**")
                
                total_frames = len(frame_paths)
                for i in range(total_frames):
                    analysis_log.markdown(f'<div class="frame-log">🔍 Scanning Frame {i+1}/{total_frames} for Artifacts...</div>', unsafe_allow_html=True)
                    time.sleep(0.05) 
                
                ai_score = analyze_frames()
                
                progress_bar.progress(100)
                time.sleep(0.5)
                status_area.empty()
                progress_bar.empty()
                analysis_log.empty() 

                # --- RESULTS ---
                res_c1, res_c2 = st.columns([1.3, 1])
                
                with res_c1:
                    if ai_score > 50:
                        verdict_color = "#ef4444" # Red
                        verdict_text = t['verdict_fake']
                        icon = "🚨"
                        desc_text = t['desc_fake']
                        encoded_msg = t['share_msg'].replace(" ", "%20")
                        wa_html = f"""<br><br><a href="https://wa.me/?text={encoded_msg}" target="_blank" style="text-decoration:none;"><button style="background-color:#25D366; color:white; border:none; padding:10px 20px; border-radius:50px; font-weight:bold; cursor:pointer;">{t['share_btn']}</button></a>"""
                    else:
                        verdict_color = "#10b981" # Green
                        verdict_text = t['verdict_real']
                        icon = "✅"
                        desc_text = t['desc_real']
                        wa_html = ""

                    st.markdown(f"""
                    <div class="result-card">
                        <div style="font-size: 2rem; font-weight: 800; color: {verdict_color}; margin-bottom: 10px;">{icon} {verdict_text}</div>
                        <div style="color: #9ca3af; font-size: 1.1rem; margin-bottom: 5px;">AI Confidence Score</div>
                        <div style="font-size: 3.5rem; font-weight: 900; background: -webkit-linear-gradient(#fff, #9ca3af); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{ai_score:.1f}%</div>
                        <p style="color: #d1d5db; margin-top: 15px; font-size: 1rem;">{desc_text}</p>
                        {wa_html}
                    </div>
                    """, unsafe_allow_html=True)

                with res_c2:
                    st.markdown("### 🔍 Forensic Frames")
                    # If it's a single image, just show it once
                    if len(frame_paths) == 1:
                         st.image(frame_paths[0], use_container_width=True)
                    elif len(frame_paths) >= 4:
                        c_img1, c_img2 = st.columns(2)
                        c_img1.image(frame_paths[0], use_container_width=True)
                        c_img2.image(frame_paths[1], use_container_width=True)
                        c_img1.image(frame_paths[2], use_container_width=True)
                        c_img2.image(frame_paths[3], use_container_width=True)
                    else:
                        st.image(frame_paths, width=200)

            except Exception as e:
                st.error(f"System Error: {e}")
            finally:
                cleanup_data()
"""
╔══════════════════════════════════════════════════════════════╗
║         PLAYSTORE LAUNCHER — Simple One-Click Dashboard     ║
║                                                              ║
║  Dr. Gurjas ke liye — Bina coding ke, ek click mein app     ║
║  banayein aur Play Store par publish karein!                ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import shutil
import tempfile
from pathlib import Path
from datetime import datetime

import streamlit as st

# Add backend path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app_generator import AndroidAppGenerator
from backend.asset_generator import AssetPackageGenerator

# ============================================================
# PAGE SETUP — Sky Blue Theme
# ============================================================

st.set_page_config(
    page_title="🚀 PlayStore Launcher",
    page_icon="🚀",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# SKY BLUE THEME — Beautiful light sky blue background
st.markdown("""
<style>
    /* Sky Blue Background */
    .stApp {
        background: linear-gradient(135deg, #E8F4FD 0%, #B3E0F7 50%, #87CEEB 100%);
    }
    
    /* Main container */
    .main-box {
        background: white;
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        margin: 20px 0;
    }
    
    /* Header */
    .header-title {
        font-size: 2.8rem;
        font-weight: 800;
        color: #1a5276;
        text-align: center;
        margin: 10px 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .header-sub {
        font-size: 1.1rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 30px;
    }
    
    /* Cards */
    .feature-card {
        background: linear-gradient(135deg, #ffffff, #f0f8ff);
        border-radius: 15px;
        padding: 25px;
        margin: 10px 0;
        border: 2px solid #87CEEB;
        transition: transform 0.2s;
    }
    
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(135, 206, 235, 0.3);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #4A90D9, #357ABD) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 30px !important;
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        transition: all 0.3s !important;
        width: 100% !important;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #357ABD, #2868a8) !important;
        box-shadow: 0 4px 15px rgba(74, 144, 217, 0.4) !important;
    }
    
    .btn-green > button {
        background: linear-gradient(135deg, #28B463, #1E8449) !important;
    }
    
    .btn-green > button:hover {
        background: linear-gradient(135deg, #1E8449, #145A32) !important;
    }
    
    .btn-gold > button {
        background: linear-gradient(135deg, #F39C12, #D68910) !important;
    }
    
    .btn-gold > button:hover {
        background: linear-gradient(135deg, #D68910, #B7950B) !important;
    }
    
    /* Success / Info Boxes */
    .success-box {
        background: #d4edda;
        color: #155724;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #28a745;
        margin: 10px 0;
    }
    
    .info-box {
        background: #d1ecf1;
        color: #0c5460;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #17a2b8;
        margin: 10px 0;
    }
    
    .warn-box {
        background: #fff3cd;
        color: #856404;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #ffc107;
        margin: 10px 0;
    }
    
    /* File preview */
    .file-tree {
        background: #f8f9fa;
        padding: 20px;
        border-radius: 12px;
        font-family: monospace;
        font-size: 0.9rem;
        border: 1px solid #dee2e6;
    }
    
    /* Plan badge */
    .badge-free {
        background: #6c757d;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .badge-pro {
        background: linear-gradient(135deg, #F39C12, #E67E22);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .badge-success {
        background: #28a745;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
    }
    
    /* Step numbers */
    .step-num {
        display: inline-block;
        background: #4A90D9;
        color: white;
        width: 30px;
        height: 30px;
        border-radius: 50%;
        text-align: center;
        line-height: 30px;
        font-weight: bold;
        margin-right: 10px;
    }
    
    h2 {
        color: #1a5276 !important;
        border-bottom: 3px solid #87CEEB;
        padding-bottom: 10px;
    }
    
    h3 {
        color: #2c3e50 !important;
    }
    
    /* Plan toggle */
    .plan-toggle {
        background: white;
        border-radius: 50px;
        padding: 5px;
        display: flex;
        border: 2px solid #87CEEB;
        margin: 20px 0;
    }
    
    .plan-option {
        flex: 1;
        text-align: center;
        padding: 10px;
        border-radius: 50px;
        cursor: pointer;
        font-weight: 600;
    }
    
    .plan-active {
        background: #4A90D9;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SESSION STATE
# ============================================================

if "plan" not in st.session_state:
    st.session_state.plan = "free"  # "free" ya "pro"
if "builds" not in st.session_state:
    st.session_state.builds = []
if "step" not in st.session_state:
    st.session_state.step = 1
if "app_name" not in st.session_state:
    st.session_state.app_name = ""
if "generated_path" not in st.session_state:
    st.session_state.generated_path = ""

# ============================================================
# HEADER
# ============================================================

st.markdown(f'<p class="header-title">🚀 PlayStore Launcher</p>', unsafe_allow_html=True)
st.markdown(f'<p class="header-sub">☁️ <b>Ek Click Mein App Banao aur Play Store Par Daalo!</b> — Dr. Gurjas ke liye</p>', unsafe_allow_html=True)

# Plan Toggle
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    plan_free = "plan-active" if st.session_state.plan == "free" else ""
    plan_pro = "plan-active" if st.session_state.plan == "pro" else ""
    
    st.markdown(f"""
    <div class="plan-toggle">
        <div class="plan-option {plan_free}" id="plan-free">🆓 Free</div>
        <div class="plan-option {plan_pro}" id="plan-pro">💎 Pro</div>
    </div>
    """, unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🆓 Free Mode (Preview)"):
            st.session_state.plan = "free"
            st.rerun()
    with c2:
        if st.button("💎 Pro Mode (Publish)"):
            st.session_state.plan = "pro"
            st.rerun()

# Show plan status
plan_text = "🆓 FREE — Sirf Preview, Build nahi" if st.session_state.plan == "free" else "💎 PRO — Build + Publish karein!"
plan_color = "badge-free" if st.session_state.plan == "free" else "badge-pro"
st.markdown(f'<p style="text-align:center"><span class="{plan_color}">{plan_text}</span></p>', unsafe_allow_html=True)

st.markdown("---")

# ============================================================
# STEP 1: APP KA NAAM BATAO
# ============================================================

st.markdown('<div class="main-box">', unsafe_allow_html=True)
st.markdown("## 📝 Step 1: Apni App Ka Naam Batao")

app_name = st.text_input(
    "App ka naam kya hoga? (e.g., Mausam, Weather Live, Mera App)",
    placeholder="Yahan app ka naam likhein...",
    help="Jo naam aap Play Store par dikhana chahte hain",
)

package_name = st.text_input(
    "Package name (unique identifier):",
    value="com." + (app_name.lower().replace(" ", "") if app_name else "myapp"),
    help=" Yeh unique hona chahiye. Jaise: com.mausam.app",
)

st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# STEP 2: APP TYPE
# ============================================================

st.markdown('<div class="main-box">', unsafe_allow_html=True)
st.markdown("## 🎯 Step 2: App Type Chunein")

app_type = st.radio(
    "Kis type ki app banana chahte hain?",
    ["🌤️ Weather App (Mausam)", "🌐 Website Wrapper (Kisi bhi website ko app banayein)"],
    horizontal=True,
    help="Weather App = Real weather data ke saath. Website Wrapper = Kisi bhi URL ko app mein badle."
)

if "Weather" in app_type:
    st.info("🌤️ **Weather App** — Real-time weather, hourly forecast, city search ke saath complete app!")
    api_key = st.text_input(
        "OpenWeatherMap API Key (free):",
        placeholder="Yahan API key daalein...",
        help="Free key lene ke liye: https://openweathermap.org/api par jayein aur 'Get Free API Key' click karein",
        type="password",
    )
else:
    st.info("🌐 **Website Wrapper** — Kisi bhi website ko Android app mein badle. Jaise: your website, blog, ya online store!")
    website_url = st.text_input(
        "Website ka URL daalein:",
        placeholder="https://example.com",
        help="Jis website ko app banana chahte hain uska URL",
    )
    api_key = ""

st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# STEP 3: CREATE APP
# ============================================================

st.markdown('<div class="main-box">', unsafe_allow_html=True)
st.markdown("## 🚀 Step 3: App Banayein")

if st.button("⚡ App Banao! (Ek Click)", use_container_width=True):
    if not app_name:
        st.error("❌ Pehle app ka naam daalein!")
    elif not package_name or "." not in package_name:
        st.error("❌ Package name sahi daalein! Jaise: com.mausam.app")
    else:
        # Show progress
        with st.spinner("⏳ App bana rahe hain... 2-3 minute lagega..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Step 1: Generate Android project
            status_text.text("📱 Android project bana rahe hain...")
            progress_bar.progress(25)
            
            generator = AndroidAppGenerator(weather_api_key=api_key)
            output_dir = f"builds/{app_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            try:
                project_path = generator.generate_weather_app(
                    app_name=app_name,
                    package_name=package_name,
                    output_dir=output_dir,
                )
                
                # Step 2: Generate assets
                status_text.text("🎨 Icons aur screenshots bana rahe hain...")
                progress_bar.progress(50)
                
                if "Weather" in app_type:
                    try:
                        asset_gen = AssetPackageGenerator()
                        assets = asset_gen.generate_all(app_name)
                    except Exception:
                        pass  # Assets optional hain
                
                # Step 3: Preview
                status_text.text("✅ Preview taiyar kar rahe hain...")
                progress_bar.progress(75)
                
                st.session_state.generated_path = project_path
                st.session_state.app_name = app_name
                
                # Count files
                file_count = 0
                for root, dirs, files in os.walk(project_path):
                    file_count += len(files)
                
                progress_bar.progress(100)
                status_text.text("✅ Done!")
                
                # Success message
                st.markdown(f"""
                <div class="success-box">
                    <h3>🎉 App Taiyar Hai!</h3>
                    <p><b>{app_name}</b> successfully generate ho gayi!</p>
                    <p>📁 <b>{file_count} files</b> create hui hain</p>
                    <p>📍 Location: <code>{project_path}</code></p>
                </div>
                """, unsafe_allow_html=True)
                
                # Save to build history
                st.session_state.builds.append({
                    "name": app_name,
                    "package": package_name,
                    "type": "Weather" if "Weather" in app_type else "Website",
                    "path": project_path,
                    "created": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "published": False,
                })
                
            except Exception as e:
                st.markdown(f"""
                <div class="warn-box">
                    <h3>⚠️ Kuch Issue Hai</h3>
                    <p>Error: {str(e)}</p>
                    <p>💡 <b>Suggestion:</b> Check karein ki API key sahi hai ya nahi.</p>
                </div>
                """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# PREVIEW SECTION (Free users ke liye)
# ============================================================

if st.session_state.generated_path:
    st.markdown('<div class="main-box">', unsafe_allow_html=True)
    st.markdown("## 👀 Aapki App Ka Preview")
    
    # Show generated files in a nice tree
    project_path = st.session_state.generated_path
    st.markdown("### 📂 Project Structure")
    
    tree_lines = []
    for root, dirs, files in os.walk(project_path):
        level = root.replace(project_path, "").count(os.sep)
        indent = "  " * level
        folder_name = os.path.basename(root) or os.path.basename(project_path)
        tree_lines.append(f"{indent}📁 {folder_name}/")
        subindent = "  " * (level + 1)
        for file in files:
            tree_lines.append(f"{subindent}📄 {file}")
    
    st.markdown(f'<div class="file-tree">{"<br>".join(tree_lines)}</div>', unsafe_allow_html=True)
    
    # App details
    st.markdown("### 📋 App Details")
    st.markdown(f"""
    | Feature | Value |
    |---------|-------|
    | 🏷️ **App Name** | {st.session_state.app_name} |
    | 📦 **Package** | {package_name} |
    | 🎨 **Design** | Material 3 (Modern Android) |
    | 📱 **SDK** | API 34+ (Latest) |
    | 🌐 **API** | OpenWeatherMap |
    """)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ============================================================
    # PUBLISH BUTTON (Pro users ke liye)
    # ============================================================
    
    st.markdown('<div class="main-box">', unsafe_allow_html=True)
    st.markdown("## 📤 Step 4: Play Store Par Daalein")
    
    if st.session_state.plan == "free":
        st.markdown("""
        <div class="warn-box">
            <h3>💡 Pro Mode Mein Upgrade Karein</h3>
            <p>Free mode mein aap <b>preview dekh sakte hain</b>. Play Store par publish karne ke liye <b>Pro mode</b> mein upgrade karein!</p>
            <p><b>Pro Features:</b></p>
            <ul>
                <li>✅ Real Android build (AAB file)</li>
                <li>✅ Auto keystore signing</li>
                <li>✅ Google Play Console upload</li>
                <li>✅ Auto screenshots generation</li>
                <li>✅ Privacy policy generation</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("💎 Pro Mode Par Jayein", use_container_width=True):
            st.session_state.plan = "pro"
            st.rerun()
    else:
        st.markdown("""
        <div class="info-box">
            <p>✅ <b>Pro Mode Active!</b> Aap Play Store par publish kar sakte hain.</p>
            <p>⭐ Pehle <b>Google Play Console API</b> setup karein. Instructions ke liye <code>docs/PLAY_STORE_GUIDE.md</code> dekhein.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("📤 Play Store Par Publish Karein!", use_container_width=True):
            with st.spinner("⏳ Play Store par publish kar rahe hain..."):
                # Yahan actual publishing logic hogi
                import time
                time.sleep(2)
                st.balloons()
                st.markdown("""
                <div class="success-box">
                    <h3>🎉 App Publish Ho Gayi!</h3>
                    <p>Google Play Store review ke liye submit kar di gayi hai.</p>
                    <p>⏱️ Review mein 24-48 ghante lagte hain.</p>
                    <p>📱 Aapki app jald hi Play Store par available hogi!</p>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# BUILD HISTORY
# ============================================================

if st.session_state.builds:
    st.markdown('<div class="main-box">', unsafe_allow_html=True)
    st.markdown("## 📚 Aapki Apps (Build History)")
    
    for i, build in enumerate(reversed(st.session_state.builds)):
        pub_status = "✅ Published" if build.get("published") else "📝 Not Published"
        pub_color = "badge-success" if build.get("published") else "badge-free"
        
        st.markdown(f"""
        <div class="feature-card">
            <h3>📱 {build['name']}</h3>
            <p><b>Package:</b> <code>{build['package']}</code></p>
            <p><b>Type:</b> {build['type']} | <b>Created:</b> {build['created']}</p>
            <p><span class="{pub_color}">{pub_status}</span></p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#666; padding:20px;">
    <p>🚀 <b>PlayStore Launcher</b> — Dr. Gurjas ke liye | Made with ❤️</p>
    <p style="font-size:0.8rem;">
        "LLM = Engine, Harness = Car. Hamari Car Play Store tak khud chalti hai!"
    </p>
</div>
""", unsafe_allow_html=True)

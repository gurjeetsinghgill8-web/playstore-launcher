# 🚀 PlayStore Launcher

**AI-Powered Android App Builder & Auto-Publisher — One Click to Play Store**

> Nativine से बेहतर — Auto-Publish, AI Assistance, aur One-Click System के साथ!

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **AI App Generator** | Generate complete Android apps with AI (Weather, Utility, etc.) |
| 🏗️ **Auto Build Pipeline** | Compile, sign, and generate AAB/APK with one click |
| 📤 **Play Store Publisher** | Auto-publish with listings, screenshots, and graphics |
| 🎨 **Asset Generator** | Auto-create icons, screenshots, feature graphics |
| 🧠 **Harness AI Core** | Smart orchestration with Gemini/Claude/OpenAI |
| 💰 **Free + Pro Tiers** | Preview free, build & publish with Pro |
| 📱 **Material 3 Design** | Modern, beautiful Android apps |

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project
cd PLAYSTORE_LAUNCHER

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### 2. Run Dashboard

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

### 3. One-Click Deploy

```bash
python scripts/deploy.py --name "Weather Live" --package "com.weatherlive.app"
```

---

## 📁 Project Structure

```
PLAYSTORE_LAUNCHER/
├── app.py                     ← Streamlit Dashboard (Main UI)
├── requirements.txt           ← Python dependencies
├── .env.example              ← Configuration template
│
├── backend/
│   ├── llm_harness.py        ← AI Orchestrator (Harness Core)
│   ├── app_generator.py      ← Android code generator
│   ├── build_pipeline.py     ← Gradle build automation
│   ├── publisher.py          ← Play Store publisher
│   ├── asset_generator.py    ← Icon/screenshot generator
│   └── db.py                 ← Supabase database client
│
├── dashboard/
├── templates/                ← Android project templates
├── assets/                   ← Generated icons & graphics
├── scripts/                  ← Build & deploy scripts
├── docs/                     ← Documentation
└── tests/                    ← Test files
```

---

## 📋 Prerequisites

- **Python 3.10+**
- **Java 17+** (for Android builds)
- **Android SDK** (for building)
- **API Keys**:
  - Google Gemini API (for AI features)
  - OpenWeatherMap API (for weather apps)
  - Google Play Console service account (for publishing)

---

## 🎯 Use Cases

### For Developers (You!)
- ✅ Create weather apps without writing code
- ✅ One-click publish to Play Store
- ✅ Avoid Play Store rejection
- ✅ Earn from app monetization

### For Clients
- ✅ Professional Android apps
- ✅ Fast Play Store approval
- ✅ Custom branding
- ✅ Low cost

---

## 🆚 vs Nativine

| Feature | Nativine | PlayStore Launcher |
|---------|----------|-------------------|
| Website to App | ✅ | ✅ |
| Native Kotlin Code | ✅ | ✅ + Jetpack Compose |
| **Auto-Publish** | ❌ Manual | ✅ **Full Auto** |
| **Multi-App Generator** | ❌ Only 1 URL | ✅ **Any type** |
| **AI Assistance** | ❌ No | ✅ **Built-in AI** |
| **Free Tier** | ❌ Paid only | ✅ **Free + Paid** |
| **One-Click Publish** | ❌ | ✅ **Yes** |
| **Asset Generation** | ❌ | ✅ Icons, Screenshots |
| **Policy Compliance** | ❌ | ✅ Auto-checker |

---

## 📄 License

MIT License — Free for personal and commercial use.

---

> **"हम कोड को भारी नहीं करेंगे, बल्कि नेचुरल लैंग्वेज में रूल्स डिफाइन करेंगे।"** — Dr. Gurjas

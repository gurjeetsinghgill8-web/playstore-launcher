# 📚 PlayStore Launcher — API Reference

## System Architecture Overview

```
User → [app.py Streamlit Dashboard] → [llm_harness.py Orchestrator]
                                              │
                        ┌─────────────────────┼─────────────────────┐
                        ▼                     ▼                     ▼
              [app_generator.py]    [build_pipeline.py]    [publisher.py]
              Android Code Factory   Gradle Build System    Play Store API
                        │                     │                     │
                        ▼                     ▼                     ▼
              Android Templates         AAB/APK Output        Store Listing
```

---

## API Endpoints

### Backend Modules (Python)

#### `backend/llm_harness.py` — AI Orchestrator

```python
class LLMHarness:
    def __init__(self, provider: LLMProvider, db_client=None)
    async def process(user_input, session_id, user_id) -> dict
    def register_tool(name, description, handler, parameters)
    def set_provider(provider: LLMProvider)
```

#### `backend/app_generator.py` — App Generator

```python
class AndroidAppGenerator:
    def __init__(self, weather_api_key="")
    def generate_weather_app(app_name, package_name, output_dir, features) -> str
```

#### `backend/build_pipeline.py` — Build System

```python
class BuildPipeline:
    def __init__(self, sdk_path, keystore_path, ...)
    def build_app(project_dir, app_name, build_type) -> dict
    def sign_apk(apk_path) -> dict

class KeystoreManager:
    def generate_keystore(alias, validity_years) -> dict
```

#### `backend/publisher.py` — Publisher

```python
class AutoPublisher:
    def __init__(self, credentials_path)
    async def publish_app(aab_path, app_name, package_name, ...) -> dict

class StoreListingGenerator:
    def generate_listing(app_name, app_type) -> dict
```

#### `backend/db.py` — Database

```python
class SupabaseClient:
    async def create_user(email, name) -> User
    async def save_message(session_id, role, content) -> bool
    async def get_chat_history(session_id) -> list
```

#### `backend/asset_generator.py` — Assets

```python
class AssetPackageGenerator:
    def generate_all(app_name, theme, tagline) -> dict
```

---

## Deployment Scripts

### `scripts/deploy.py`
```bash
python scripts/deploy.py --name "App Name" --package "com.example.app" [options]

Options:
  --type [weather|utility|web]    App type
  --build [debug|release]         Build type
  --no-publish                    Build only, don't publish
  --env-file .env                 Path to env config
```

### `scripts/build.sh`
```bash
./scripts/build.sh "App Name" "com.example.app"
```

---

## Configuration (.env)

| Variable | Description | Required |
|----------|-------------|----------|
| SUPABASE_URL | Supabase project URL | For DB features |
| SUPABASE_KEY | Supabase anon key | For DB features |
| GEMINI_API_KEY | Google Gemini API key | For AI features |
| OPENWEATHERMAP_API_KEY | Weather API key | For weather apps |
| GOOGLE_APPLICATION_CREDENTIALS | Path to service account JSON | For publishing |
| KEYSTORE_PATH | Path to keystore | For signing |
| ANDROID_SDK_PATH | Android SDK location | For building |

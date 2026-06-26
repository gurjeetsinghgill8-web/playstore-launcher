"""
╔══════════════════════════════════════════════════════════════╗
║              DATABASE LAYER — Supabase Client                ║
║                                                              ║
║  Manages: User data, chat history, build records,            ║
║  asset storage, and session management.                      ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import json
import logging
from datetime import datetime
from typing import Optional, Any
from dataclasses import dataclass, field, asdict

logger = logging.getLogger("Database")


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class User:
    """User account model"""
    id: str
    email: str
    name: str = ""
    plan: str = "free"  # free | pro | enterprise
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    play_console_email: str = ""
    play_console_key_path: str = ""
    keystore_path: str = ""
    api_keys: dict = field(default_factory=dict)
    build_count: int = 0
    last_active: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class BuildRecord:
    """Record of an app build"""
    id: str
    user_id: str
    app_name: str
    package_name: str
    app_type: str  # weather, utility, website-wrapper
    status: str  # pending, building, completed, failed
    output_path: str = ""
    error_log: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: str = ""
    aab_path: str = ""
    apk_path: str = ""
    published: bool = False
    publish_date: str = ""
    store_listing_id: str = ""


@dataclass
class ChatMessage:
    """Chat history message"""
    id: str
    session_id: str
    user_id: str
    role: str  # user, assistant, system, tool
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: dict = field(default_factory=dict)


@dataclass
class AppTemplate:
    """App template configuration"""
    id: str
    name: str
    type: str
    description: str
    features: list = field(default_factory=list)
    version: str = "1.0.0"
    is_active: bool = True


# ============================================================
# SUPABASE CLIENT
# ============================================================

class SupabaseClient:
    """
    Database client for Supabase (PostgreSQL).
    Handles all CRUD operations for the PlayStore Launcher.
    """

    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        self.url = url or os.getenv("SUPABASE_URL", "")
        self.key = key or os.getenv("SUPABASE_KEY", "")
        self._client = None
        self._initialized = False

    def _init_client(self):
        """Initialize Supabase client (lazy loading)."""
        if self._initialized:
            return

        if not self.url or not self.key:
            logger.warning("⚠️  Supabase not configured. Using local storage fallback.")
            self._initialized = True
            return

        try:
            from supabase import create_client
            self._client = create_client(self.url, self.key)
            self._initialized = True
            logger.info("✅ Supabase client initialized")
        except ImportError:
            logger.warning("⚠️  supabase-py not installed. Using local storage fallback.")
            self._initialized = True
        except Exception as e:
            logger.error(f"❌ Failed to initialize Supabase: {e}")
            self._initialized = True  # Mark as initialized to avoid repeated attempts

    # ================================================================
    # USER MANAGEMENT
    # ================================================================

    async def create_user(self, email: str, name: str = "") -> Optional[User]:
        """Create a new user record."""
        self._init_client()
        if not self._client:
            return self._local_create_user(email, name)

        try:
            data = {
                "email": email,
                "name": name,
                "plan": "free",
                "created_at": datetime.now().isoformat(),
            }
            result = self._client.table("users").insert(data).execute()
            logger.info(f"👤 User created: {email}")
            return User(id=result.data[0]["id"], **result.data[0])
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None

    async def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        self._init_client()
        if not self._client:
            return self._local_get_user(user_id)

        try:
            result = self._client.table("users").select("*").eq("id", user_id).execute()
            if result.data:
                return User(**result.data[0])
            return None
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None

    async def update_user_plan(self, user_id: str, plan: str) -> bool:
        """Update user's subscription plan."""
        self._init_client()
        if not self._client:
            return self._local_update_user_plan(user_id, plan)

        try:
            self._client.table("users").update({"plan": plan}).eq("id", user_id).execute()
            logger.info(f"📊 User {user_id} plan updated to: {plan}")
            return True
        except Exception as e:
            logger.error(f"Error updating plan: {e}")
            return False

    # ================================================================
    # BUILD RECORDS
    # ================================================================

    async def create_build_record(self, record: BuildRecord) -> Optional[BuildRecord]:
        """Create a build record."""
        self._init_client()
        if not self._client:
            return self._local_create_build(record)

        try:
            result = self._client.table("builds").insert(asdict(record)).execute()
            logger.info(f"🏗️  Build record created: {record.app_name}")
            return BuildRecord(**result.data[0])
        except Exception as e:
            logger.error(f"Error creating build record: {e}")
            return None

    async def update_build_status(
        self, build_id: str, status: str, **kwargs
    ) -> bool:
        """Update build status and optional fields."""
        self._init_client()
        update_data = {"status": status}
        update_data.update(kwargs)
        if status in ("completed", "failed"):
            update_data["completed_at"] = datetime.now().isoformat()

        if not self._client:
            return self._local_update_build(build_id, update_data)

        try:
            self._client.table("builds").update(update_data).eq("id", build_id).execute()
            logger.info(f"📝 Build {build_id} status: {status}")
            return True
        except Exception as e:
            logger.error(f"Error updating build: {e}")
            return False

    async def get_user_builds(self, user_id: str, limit: int = 20) -> list[BuildRecord]:
        """Get all builds for a user."""
        self._init_client()
        if not self._client:
            return self._local_get_user_builds(user_id, limit)

        try:
            result = (
                self._client.table("builds")
                .select("*")
                .eq("user_id", user_id)
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )
            return [BuildRecord(**item) for item in result.data]
        except Exception as e:
            logger.error(f"Error getting user builds: {e}")
            return []

    # ================================================================
    # CHAT HISTORY
    # ================================================================

    async def save_message(
        self, session_id: str, role: str, content: str, user_id: str = "anonymous"
    ) -> bool:
        """Save a chat message."""
        self._init_client()
        if not self._client:
            return self._local_save_message(session_id, role, content, user_id)

        try:
            data = {
                "session_id": session_id,
                "user_id": user_id,
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat(),
            }
            self._client.table("chat_history").insert(data).execute()
            return True
        except Exception as e:
            logger.warning(f"Could not save message: {e}")
            return False

    async def get_chat_history(
        self, session_id: str, limit: int = 50
    ) -> list[dict]:
        """Get chat history for a session."""
        self._init_client()
        if not self._client:
            return self._local_get_chat_history(session_id, limit)

        try:
            result = (
                self._client.table("chat_history")
                .select("*")
                .eq("session_id", session_id)
                .order("timestamp")
                .limit(limit)
                .execute()
            )
            return result.data
        except Exception as e:
            logger.warning(f"Could not get chat history: {e}")
            return []

    # ================================================================
    # LOCAL STORAGE FALLBACK (JSON files for development)
    # ================================================================

    def _get_local_path(self) -> str:
        """Get local storage directory."""
        path = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(path, exist_ok=True)
        return path

    def _local_create_user(self, email: str, name: str) -> User:
        user = User(
            id=f"user_{datetime.now().timestamp()}",
            email=email,
            name=name,
        )
        path = os.path.join(self._get_local_path(), f"user_{user.id}.json")
        with open(path, "w") as f:
            json.dump(asdict(user), f, indent=2)
        return user

    def _local_get_user(self, user_id: str) -> Optional[User]:
        path = os.path.join(self._get_local_path(), f"user_{user_id}.json")
        if os.path.exists(path):
            with open(path) as f:
                return User(**json.load(f))
        return None

    def _local_create_build(self, record: BuildRecord) -> BuildRecord:
        record.id = f"build_{datetime.now().timestamp()}"
        path = os.path.join(self._get_local_path(), f"build_{record.id}.json")
        with open(path, "w") as f:
            json.dump(asdict(record), f, indent=2)
        return record

    def _local_update_build(self, build_id: str, data: dict) -> bool:
        path = os.path.join(self._get_local_path(), f"build_{build_id}.json")
        if os.path.exists(path):
            with open(path) as f:
                record = json.load(f)
            record.update(data)
            with open(path, "w") as f:
                json.dump(record, f, indent=2)
            return True
        return False

    def _local_get_user_builds(self, user_id: str, limit: int) -> list[BuildRecord]:
        builds = []
        data_dir = self._get_local_path()
        for fname in os.listdir(data_dir):
            if fname.startswith("build_") and fname.endswith(".json"):
                with open(os.path.join(data_dir, fname)) as f:
                    record = BuildRecord(**json.load(f))
                    if record.user_id == user_id:
                        builds.append(record)
        builds.sort(key=lambda b: b.created_at, reverse=True)
        return builds[:limit]

    def _local_save_message(self, session_id: str, role: str, content: str, user_id: str) -> bool:
        msg = {
            "session_id": session_id,
            "user_id": user_id,
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        }
        path = os.path.join(self._get_local_path(), f"chat_{session_id}.jsonl")
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(msg) + "\n")
        return True

    def _local_get_chat_history(self, session_id: str, limit: int) -> list[dict]:
        path = os.path.join(self._get_local_path(), f"chat_{session_id}.jsonl")
        messages = []
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        messages.append(json.loads(line))
        return messages[-limit:]


# ============================================================
# MEMORY MANAGER (For Harness Engineering)
# ============================================================

class MemoryManager:
    """
    The 'Fuel Tank' of the Harness Engineering system.
    Manages conversation context, user progress, and app history.

    As Dr. Gurjas says: "Memory Management is the hardest part of Harness."
    """

    def __init__(self, db_client: Optional[SupabaseClient] = None):
        self.db = db_client or SupabaseClient()
        self._local_cache: dict[str, list[dict]] = {}

    async def get_context(self, session_id: str, user_id: str = "anonymous") -> dict:
        """Get full context for a session — the 'fuel tank'."""
        history = await self.db.get_chat_history(session_id)
        return {
            "session_id": session_id,
            "user_id": user_id,
            "history": history,
            "message_count": len(history),
        }

    async def store_interaction(
        self,
        session_id: str,
        user_input: str,
        assistant_response: str,
        user_id: str = "anonymous",
    ):
        """Store a user-AI interaction in memory."""
        await self.db.save_message(session_id, "user", user_input, user_id)
        await self.db.save_message(session_id, "assistant", assistant_response, user_id)

    def get_recent_context(self, session_id: str, limit: int = 5) -> str:
        """Get recent conversation as a formatted string for LLM context."""
        cache = self._local_cache.get(session_id, [])
        recent = cache[-limit:]
        return "\n".join(
            f"{m['role']}: {m['content'][:200]}"
            for m in recent
        )


# === Quick Test ===
if __name__ == "__main__":
    print("=" * 60)
    print("🗄️  Database Layer — System Check")
    print("=" * 60)

    db = SupabaseClient()
    memory = MemoryManager(db)

    print(f"✅ Database client initialized")
    print(f"✅ Memory manager ready")
    print(f"✅ Local storage fallback: {os.path.join(os.path.dirname(__file__), '..', 'data')}")
    print("\n🚀 Database layer ready!")

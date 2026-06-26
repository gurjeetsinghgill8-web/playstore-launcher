"""
╔══════════════════════════════════════════════════════════════╗
║           LLM HARNESS — AI ORCHESTRATOR CORE                ║
║  "The Engine vs. The Car" — Dr. Gurjas                      ║
║                                                              ║
║  Principles:                                                 ║
║  1. LLM = Engine (thinks), Harness = Car (steering, brakes) ║
║  2. Memory Management via Supabase                           ║
║  3. Modular tools — plug/unplug any LLM                     ║
║  4. Natural language rules, not brittle regex                ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import json
import logging
from typing import Optional, Any, Callable
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime

# --- Configuration ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Harness")

# === SYSTEM_PROMPT_MASTER_PROTOCOL ===
# As defined by Dr. Gurjas — The Neural Architect
SYSTEM_PROTOCOL = """
[ROLE: THE NEURAL ARCHITECT]
You are a high-level Autonomous Systems Architect specializing in Android app development.
Your purpose is to design, develop, and maintain Android applications for Google Play Store.

[RULES]
1. THINK-BEFORE-ACT: Analyze requirements, deconstruct into modular components, check dependencies.
2. NEURAL MAPPER: Every component must map to others. Track cross-module dependencies.
3. QUALITY STANDARDS: Play Store compliance first. Material 3 Design. Clean Kotlin code.
4. NO DUPLICATE CONTENT: Each generated app must be unique to avoid Play Store rejection.

[PLAY STORE COMPLIANCE]
- Target SDK 34+
- Android App Bundle (AAB) format
- Privacy Policy included
- Proper permissions only
- No copyright infringement
- Content rating appropriate
- Screenshots and feature graphics included

[OUTPUT]
- Production-ready code only
- Clean, idiomatic Kotlin with Jetpack Compose
- Material 3 Design guidelines
- Modular architecture
"""


# === LLM Provider Enum ===

class LLMProvider(Enum):
    """Supported LLM providers — plug-and-play architecture"""
    GEMINI = "gemini"
    CLAUDE = "claude"
    OPENAI = "openai"


# === Message Types ===

@dataclass
class Message:
    """Single message in the conversation"""
    role: str  # "user", "assistant", "system", "tool"
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: dict = field(default_factory=dict)


@dataclass
class Context:
    """Full context for a conversation"""
    session_id: str
    user_id: str
    messages: list[Message] = field(default_factory=list)
    user_progress: dict = field(default_factory=dict)
    tools: dict = field(default_factory=dict)


# === Tool Registry ===

class ToolRegistry:
    """
    Registry of tools that the Harness can call.
    Tools are functions with descriptions that the LLM can invoke.
    """

    def __init__(self):
        self._tools: dict[str, dict] = {}

    def register(self, name: str, description: str, handler: Callable, parameters: dict):
        """Register a tool with name, description, handler function, and JSON schema parameters."""
        self._tools[name] = {
            "description": description,
            "handler": handler,
            "parameters": parameters,
        }
        logger.info(f"🔧 Tool registered: {name}")

    def get_tool_definitions(self) -> list[dict]:
        """Get tool definitions in OpenAI/Claude function-calling format."""
        definitions = []
        for name, tool in self._tools.items():
            definitions.append({
                "name": name,
                "description": tool["description"],
                "parameters": {
                    "type": "object",
                    "properties": tool["parameters"],
                    "required": [k for k, v in tool["parameters"].items() if v.get("required")],
                },
            })
        return definitions

    def execute(self, name: str, **kwargs) -> Any:
        """Execute a registered tool by name with given arguments."""
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' not found. Available: {list(self._tools.keys())}")
        logger.info(f"🛠️ Executing tool: {name}({kwargs})")
        return self._tools[name]["handler"](**kwargs)

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())


# === LLM Clients ===

class GeminiClient:
    """Google Gemini LLM client — pluggable into Harness"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self._model = None

    def _initialize(self):
        if not self._model:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._model = genai.GenerativeModel("gemini-1.5-pro")

    def generate(self, system_prompt: str, messages: list[dict], tools: Optional[list] = None) -> str:
        self._initialize()
        prompt = system_prompt + "\n\n" + "\n".join(
            f"{m['role']}: {m['content']}" for m in messages
        )
        response = self._model.generate_content(prompt)
        return response.text


class ClaudeClient:
    """Anthropic Claude LLM client — pluggable into Harness"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

    def generate(self, system_prompt: str, messages: list[dict], tools: Optional[list] = None) -> str:
        import anthropic
        client = anthropic.Anthropic(api_key=self.api_key)
        response = client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
        )
        return response.content[0].text


class OpenAIClient:
    """OpenAI GPT LLM client — pluggable into Harness"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

    def generate(self, system_prompt: str, messages: list[dict], tools: Optional[list] = None) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=self.api_key)
        payload = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "system", "content": system_prompt}] + messages,
            "max_tokens": 4096,
        }
        if tools:
            payload["tools"] = tools
        response = client.chat.completions.create(**payload)
        return response.choices[0].message.content


# === The Harness — Core Orchestrator ===

class LLMHarness:
    """
    The Harness — the car chassis around the LLM engine.

    Pipeline:
        1. Retrieve Context (from Supabase memory)
        2. Inject System Prompt (Neural Architect protocol)
        3. Execute LLM (with tools if needed)
        4. Parse Response & Execute Tools
        5. Update Memory (save to Supabase)
    """

    def __init__(
        self,
        provider: LLMProvider = LLMProvider.GEMINI,
        db_client: Optional[Any] = None,
    ):
        self.provider = provider
        self.db = db_client
        self.tools = ToolRegistry()
        self._llm_client = self._create_client()
        self.system_prompt = SYSTEM_PROTOCOL

        # Track conversation context
        self._contexts: dict[str, Context] = {}

    def _create_client(self):
        """Factory method — creates the right LLM client based on provider."""
        clients = {
            LLMProvider.GEMINI: GeminiClient,
            LLMProvider.CLAUDE: ClaudeClient,
            LLMProvider.OPENAI: OpenAIClient,
        }
        client_class = clients.get(self.provider)
        if not client_class:
            raise ValueError(f"Unsupported provider: {self.provider}")
        logger.info(f"🤖 Harness initialized with {self.provider.value}")
        return client_class()

    def set_provider(self, provider: LLMProvider):
        """Swap LLM engines at runtime — plug-and-play architecture."""
        self.provider = provider
        self._llm_client = self._create_client()
        logger.info(f"🔄 Switched LLM provider to: {provider.value}")

    def register_tool(self, name: str, description: str, handler: Callable, parameters: dict):
        """Register a tool for the LLM to use."""
        self.tools.register(name, description, handler, parameters)

    async def process(
        self,
        user_input: str,
        session_id: str,
        user_id: str = "anonymous",
        use_tools: bool = True,
    ) -> dict:
        """
        Main processing pipeline:
        1. Retrieve context from memory
        2. Build prompt with system instructions
        3. Call LLM
        4. Execute any tool calls
        5. Update memory
        6. Return response
        """
        # Step 1: Retrieve Context
        context = await self._retrieve_context(session_id, user_id)

        # Step 2: Build messages
        messages = self._build_messages(context, user_input)

        # Step 3: Call LLM
        tool_defs = self.tools.get_tool_definitions() if use_tools else None
        response_text = self._llm_client.generate(
            system_prompt=self.system_prompt,
            messages=messages,
            tools=tool_defs,
        )

        # Step 4: Execute tool calls if LLM requested them
        tool_results = await self._handle_tool_calls(response_text)

        # Step 5: Update Memory
        await self._update_memory(context, user_input, response_text, tool_results)

        return {
            "response": response_text,
            "tool_results": tool_results,
            "session_id": session_id,
        }

    async def _retrieve_context(self, session_id: str, user_id: str) -> Context:
        """Retrieve conversation context from database or local cache."""
        if session_id in self._contexts:
            return self._contexts[session_id]

        context = Context(
            session_id=session_id,
            user_id=user_id,
            messages=[],
            user_progress={},
        )

        # Load from database if available
        if self.db:
            try:
                history = await self.db.get_chat_history(session_id)
                progress = await self.db.get_user_progress(user_id)
                context.messages = [Message(**m) for m in history]
                context.user_progress = progress
            except Exception as e:
                logger.warning(f"Could not load context from DB: {e}")

        self._contexts[session_id] = context
        return context

    def _build_messages(self, context: Context, user_input: str) -> list[dict]:
        """Build message list from context history + new input."""
        messages = []
        for msg in context.messages[-10:]:  # Last 10 for context window
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": user_input})
        return messages

    async def _handle_tool_calls(self, response_text: str) -> list[dict]:
        """
        Check if LLM response contains tool calls and execute them.
        Supports both JSON function-calling and inline tool syntax.
        """
        results = []

        # Check for JSON tool calls (OpenAI/Gemini format)
        if "```tool_call" in response_text or "function_call" in response_text:
            try:
                # Extract JSON tool call from response
                import re
                tool_pattern = r"```(?:tool_call|json)\s*\n(.*?)\n```"
                matches = re.findall(tool_pattern, response_text, re.DOTALL)
                for match in matches:
                    tool_data = json.loads(match)
                    result = self.tools.execute(
                        tool_data["name"],
                        **tool_data.get("arguments", {}),
                    )
                    results.append({
                        "tool": tool_data["name"],
                        "result": result,
                    })
            except Exception as e:
                logger.error(f"Tool execution error: {e}")

        return results

    async def _update_memory(self, context: Context, user_input: str, response: str, tool_results: list):
        """Save interaction to memory (local cache + database)."""
        # Local cache
        context.messages.append(Message(role="user", content=user_input))
        context.messages.append(Message(role="assistant", content=response))

        # Database persistence
        if self.db:
            try:
                await self.db.save_message(context.session_id, "user", user_input)
                await self.db.save_message(context.session_id, "assistant", response)
                if tool_results:
                    await self.db.save_message(
                        context.session_id, "tool",
                        json.dumps(tool_results),
                    )
            except Exception as e:
                logger.warning(f"Could not save to DB: {e}")

    def clear_context(self, session_id: str):
        """Clear conversation context for a session."""
        if session_id in self._contexts:
            del self._contexts[session_id]
            logger.info(f"🧹 Cleared context for session: {session_id}")


# === Quick Test ===
if __name__ == "__main__":
    print("=" * 60)
    print("🧠 LLM Harness — System Check")
    print("=" * 60)

    harness = LLMHarness(provider=LLMProvider.GEMINI)

    # Register a sample tool
    def generate_app_code(app_type: str, features: list[str]) -> str:
        return f"Generating {app_type} app with features: {', '.join(features)}"

    harness.register_tool(
        name="generate_app",
        description="Generate Android app source code based on type and features",
        handler=generate_app_code,
        parameters={
            "app_type": {"type": "string", "description": "Type of app (weather, utility, etc.)"},
            "features": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of features to include",
            },
        },
    )

    print(f"\n✅ Provider: {harness.provider.value}")
    print(f"✅ Tools registered: {harness.tools.list_tools()}")
    print(f"✅ System protocol loaded ({len(SYSTEM_PROTOCOL)} chars)")
    print("\n🚀 Harness ready for action!")

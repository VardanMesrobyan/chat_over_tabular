import os
from typing import Any, Optional
import pandas as pd

# Paths where we may find .env (project root = parent of src/)
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.normpath(os.path.join(_THIS_DIR, ".."))

def _load_dotenv():
    """Load .env from project root and current working directory."""
    try:
        from dotenv import load_dotenv
        for path in [
            os.path.join(_PROJECT_ROOT, ".env"),
            os.path.join(os.getcwd(), ".env"),
        ]:
            load_dotenv(path, override=True)
    except ImportError:
        pass


def _read_key_from_env_file(path: str) -> Optional[str]:
    """Read GROQ_API_KEY directly from a .env-style file (fallback if dotenv fails)."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GROQ_API_KEY="):
                    value = line.split("=", 1)[1].strip().strip('"\'')
                    return value if value else None
    except OSError:
        pass
    return None


_load_dotenv()

def _get_api_key() -> Optional[str]:
    """Get API key from env or by reading .env file."""
    key = os.getenv("GROQ_API_KEY")
    if key:
        key = key.strip()
    if not key:
        _load_dotenv()
        key = os.getenv("GROQ_API_KEY")
        if key:
            key = key.strip()
    if not key:
        for path in [
            os.path.join(_PROJECT_ROOT, ".env"),
            os.path.join(os.getcwd(), ".env"),
        ]:
            key = _read_key_from_env_file(path)
            if key:
                break
    return key or None

def _get_model() -> str:
    return os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def _get_temperature() -> float:
    try:
        return float(os.getenv("GROQ_TEMPERATURE", "0").strip().split()[0])
    except (ValueError, IndexError):
        return 0.0


def _get_client():
    """Lazy Groq client to avoid import error when key is missing."""
    api_key = _get_api_key()
    if not api_key:
        env_path = os.path.join(_PROJECT_ROOT, ".env")
        raise ValueError(
            "GROQ_API_KEY is not set. Set it in your environment or in a .env file.\n"
            f"  Checked: {env_path}\n"
            f"  And: {os.path.join(os.getcwd(), '.env')}\n"
            "  Format: GROQ_API_KEY=your_key_here (no spaces around =)"
        )
    try:
        from groq import Groq
    except ModuleNotFoundError:
        raise ModuleNotFoundError(
            "The 'groq' package is not installed in the Python environment that is running this app. "
            "Install it with: pip install groq\n"
            "If you use Streamlit, run that same command in the same terminal/venv where you run 'streamlit run'."
        ) from None
    return Groq(api_key=api_key)


def chat(
    messages: list[dict[str, Any]],
    *,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    tools: Optional[list[dict]] = None,
    tool_choice: Optional[str] = None,
    max_tokens: Optional[int] = None,
) -> dict[str, Any]:
    """
    Call Groq chat completions API.
    Returns the assistant message dict: {"role": "assistant", "content": ..., "tool_calls": ...}.
    """
    client = _get_client()
    payload = {
        "model": model or _get_model(),
        "messages": messages,
        "temperature": temperature if temperature is not None else _get_temperature(),
    }
    if tools is not None:
        payload["tools"] = tools
    if tool_choice is not None:
        payload["tool_choice"] = tool_choice
    if max_tokens is not None:
        payload["max_completion_tokens"] = max_tokens

    response = client.chat.completions.create(**payload)
    msg = response.choices[0].message

    # Convert to dict so we can append to messages and support tool_calls
    out = {
        "role": "assistant",
        "content": msg.content or "",
    }
    if getattr(msg, "tool_calls", None):
        out["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in msg.tool_calls
        ]
    return out


def format_dataframe_for_llm(df: pd.DataFrame, max_rows: int = 10) -> str:
    return df.head(max_rows).to_string(index=False)


def generate_answer(
    df_result: pd.DataFrame,
    user_question: str,
    *,
    model: Optional[str] = None,
) -> str:
    
    context_str = format_dataframe_for_llm(df_result)
    system = (
        "You are an assistant. Use ONLY the data below to answer the question. "
        "Do NOT invent or guess any numbers; use the data as-is."
    )
    user_content = f"Data:\n{context_str}\n\nQuestion:\n{user_question}"
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_content},
    ]
    reply = chat(messages, model=model)
    return (reply.get("content") or "").strip()

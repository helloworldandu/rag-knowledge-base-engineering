import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs) -> bool:
        return False


BASE_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BASE_DIR.parent

load_dotenv(PROJECT_ROOT / ".env")


def _path_from_env(name: str, default: str) -> Path:
    value = os.getenv(name, default)
    path = Path(value)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


@dataclass(frozen=True)
class Settings:
    chroma_collection_name: str = os.getenv(
        "CHROMA_COLLECTION_NAME",
        "rag_ecommerce_after_sales",
    )
    chroma_persist_dir: Path = _path_from_env("CHROMA_PERSIST_DIR", "storage/chroma_db")
    md5_store_path: Path = _path_from_env("MD5_STORE_PATH", "storage/ingested_md5.txt")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-v4")
    llm_model: str = os.getenv("LLM_MODEL", "qwen-plus")
    llm_base_url: str = os.getenv(
        "LLM_BASE_URL",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    prompt_path: Path = _path_from_env("RAG_PROMPT_PATH", "prompts/rag_qa_zh.txt")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "100"))
    min_split_char_number: int = int(os.getenv("MIN_SPLIT_CHAR_NUMBER", "10"))
    separators: tuple[str, ...] = ("\n\n", "\n", "\u3002", "\uff1b", " ", "")


settings = Settings()


def get_dashscope_api_key() -> str | None:
    return (
        os.getenv("DASHSCOPE_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or os.getenv("openai_api_key")
    )


def require_dashscope_api_key() -> str:
    api_key = get_dashscope_api_key()
    if not api_key:
        raise RuntimeError(
            "DASHSCOPE_API_KEY is not configured. Copy .env.example to .env and set your key."
        )
    return api_key


def check_runtime_readiness() -> dict:
    storage_ready = settings.chroma_persist_dir.parent.exists()
    prompt_ready = settings.prompt_path.exists()
    api_key_ready = bool(get_dashscope_api_key())

    return {
        "ready": storage_ready and prompt_ready and api_key_ready,
        "checks": {
            "storage_parent_exists": storage_ready,
            "prompt_exists": prompt_ready,
            "dashscope_api_key_configured": api_key_ready,
        },
    }

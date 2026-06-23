import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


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
    separators: tuple[str, ...] = ("\n\n", "\n", "。", "；", " ", "")


settings = Settings()


def get_dashscope_api_key() -> str | None:
    return (
        os.getenv("DASHSCOPE_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or os.getenv("openai_api_key")
    )


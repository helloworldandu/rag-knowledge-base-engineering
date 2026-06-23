import hashlib
import logging
from datetime import datetime
from pathlib import Path

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.chunking.splitters import split_text_by_strategy
from app.core.config import require_dashscope_api_key, settings

logger = logging.getLogger(__name__)


def get_string_md5(input_str: str, encoding: str = "utf-8") -> str:
    md5_obj = hashlib.md5()
    md5_obj.update(input_str.encode(encoding=encoding))
    return md5_obj.hexdigest()


def get_file_md5(file_path: str | Path) -> str:
    md5_obj = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_obj.update(chunk)
    return md5_obj.hexdigest()


class KnowledgeBaseService:
    def __init__(self):
        settings.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
        settings.md5_store_path.parent.mkdir(parents=True, exist_ok=True)
        self.chroma = Chroma(
            collection_name=settings.chroma_collection_name,
            persist_directory=str(settings.chroma_persist_dir),
            embedding_function=DashScopeEmbeddings(
                model=settings.embedding_model,
                dashscope_api_key=require_dashscope_api_key(),
            ),
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=list(settings.separators),
            length_function=len,
        )

    def check_md5(self, md5_str: str) -> bool:
        if not settings.md5_store_path.exists():
            settings.md5_store_path.write_text("", encoding="utf-8")
            return False

        for line in settings.md5_store_path.read_text(encoding="utf-8").splitlines():
            if line.strip() == md5_str:
                return True
        return False

    def save_md5(self, md5_str: str) -> None:
        with open(settings.md5_store_path, "a", encoding="utf-8") as f:
            f.write(md5_str + "\n")

    def upload_text(
        self,
        text: str,
        source: str,
        strategy: str = "recursive",
        skip_md5_check: bool = False,
    ) -> dict:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text cannot be empty")
        if not isinstance(source, str) or not source.strip():
            raise ValueError("source cannot be empty")

        md5_hex = get_string_md5(text)
        if not skip_md5_check and self.check_md5(md5_hex):
            return {
                "status": "skipped",
                "message": "content already exists in knowledge base",
                "source": source,
                "chunks": 0,
            }

        chunks = split_text_by_strategy(
            text,
            strategy=strategy,
            recursive_splitter=self.splitter,
            min_split_char_number=settings.min_split_char_number,
        )
        if not chunks:
            return {
                "status": "skipped",
                "message": "split result is empty",
                "source": source,
                "chunks": 0,
            }

        base_metadata = {
            "source": source,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        texts = [chunk["content"] for chunk in chunks]
        metadatas = [{**base_metadata, **chunk["metadata"]} for chunk in chunks]

        self.chroma.add_texts(texts, metadatas=metadatas)
        self.save_md5(md5_hex)
        logger.info(
            "text uploaded, source=%s, strategy=%s, chunks=%s",
            source,
            strategy,
            len(chunks),
        )
        return {
            "status": "uploaded",
            "message": "upload success",
            "source": source,
            "chunks": len(chunks),
        }

    def upload_pdf(self, file_path: str | Path) -> dict:
        path = Path(file_path)
        if not str(file_path).strip():
            raise ValueError("file_path cannot be empty")
        if not path.exists():
            raise FileNotFoundError(f"file not found: {path}")

        md5_hex = get_file_md5(path)
        if self.check_md5(md5_hex):
            return {
                "status": "skipped",
                "message": "content already exists in knowledge base",
                "source": path.name,
                "chunks": 0,
            }

        loader = PyPDFLoader(str(path))
        documents = loader.load()
        for doc in documents:
            doc.metadata["source"] = path.name
            doc.metadata["chunk_type"] = "pdf_recursive"

        chunks = self.splitter.split_documents(documents)
        if not chunks:
            return {
                "status": "skipped",
                "message": "pdf split result is empty",
                "source": path.name,
                "chunks": 0,
            }

        self.chroma.add_documents(chunks)
        self.save_md5(md5_hex)
        logger.info("pdf uploaded, source=%s, chunks=%s", path.name, len(chunks))
        return {
            "status": "uploaded",
            "message": "upload success",
            "source": path.name,
            "chunks": len(chunks),
        }

    def count_by_source(self, source: str) -> int:
        result = self.chroma.get(where={"source": source})
        return len(result["ids"])

    def delete_by_ids(self, ids: list[str]) -> int:
        if not ids:
            return 0
        self.chroma.delete(ids=ids)
        logger.info("chunks deleted by ids, count=%s", len(ids))
        return len(ids)

    def delete_by_source(self, source: str) -> int:
        result = self.chroma.get(where={"source": source})
        ids = result["ids"]
        if not ids:
            return 0
        self.chroma.delete(ids=ids)
        logger.info("chunks deleted by source, source=%s, count=%s", source, len(ids))
        return len(ids)

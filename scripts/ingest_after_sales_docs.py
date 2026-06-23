import argparse
import logging
from pathlib import Path

from scripts._bootstrap import PROJECT_ROOT
from app.core.logging_config import setup_logging
from app.services.knowledge_base import KnowledgeBaseService

setup_logging()
logger = logging.getLogger(__name__)


def choose_strategy(filename: str) -> str:
    if filename == "faq.md":
        return "faq_qa"
    if filename.endswith(".md"):
        return "markdown_headers"
    return "recursive"


def ingest_directory(directory: Path) -> None:
    logger.info("ingest directory start, directory=%s", directory)
    service = KnowledgeBaseService()
    for file_path in sorted(directory.rglob("*.md")):
        text = file_path.read_text(encoding="utf-8")
        strategy = choose_strategy(file_path.name)
        result = service.upload_text(text, file_path.name, strategy=strategy)
        logger.info(
            "document ingested, source=%s, status=%s, chunks=%s, strategy=%s",
            file_path.name,
            result["status"],
            result["chunks"],
            strategy,
        )
        print(
            f"{file_path.name}: status={result['status']}, chunks={result['chunks']}, strategy={strategy}"
        )


def main():
    parser = argparse.ArgumentParser(description="Ingest example after-sales documents.")
    parser.add_argument(
        "--dir",
        default="data/examples/ecommerce_after_sales",
        help="Document directory relative to project root.",
    )
    args = parser.parse_args()

    directory = PROJECT_ROOT / args.dir
    if not directory.exists():
        raise FileNotFoundError(f"directory not found: {directory}")

    ingest_directory(directory)


if __name__ == "__main__":
    main()

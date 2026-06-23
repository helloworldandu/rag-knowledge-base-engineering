import argparse

from scripts._bootstrap import PROJECT_ROOT
from scripts.ingest_after_sales_docs import choose_strategy
from app.services.knowledge_base import KnowledgeBaseService


def main():
    parser = argparse.ArgumentParser(description="Replace one document by metadata.source.")
    parser.add_argument("--filename", required=True, help="Source filename, for example faq.md")
    parser.add_argument(
        "--dir",
        default="data/examples/ecommerce_after_sales",
        help="Document directory relative to project root.",
    )
    args = parser.parse_args()

    file_path = PROJECT_ROOT / args.dir / args.filename
    if not file_path.exists():
        raise FileNotFoundError(f"file not found: {file_path}")

    service = KnowledgeBaseService()
    before_count = service.count_by_source(args.filename)
    deleted_count = service.delete_by_source(args.filename)

    text = file_path.read_text(encoding="utf-8")
    strategy = choose_strategy(args.filename)
    result = service.upload_text(
        text,
        args.filename,
        strategy=strategy,
        skip_md5_check=True,
    )
    after_count = service.count_by_source(args.filename)

    print(f"source: {args.filename}")
    print(f"before: {before_count}")
    print(f"deleted: {deleted_count}")
    print(f"strategy: {strategy}")
    print(f"upload_status: {result['status']}")
    print(f"chunks: {result['chunks']}")
    print(f"after: {after_count}")


if __name__ == "__main__":
    main()


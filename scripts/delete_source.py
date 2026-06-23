import argparse

from scripts._bootstrap import PROJECT_ROOT
from app.services.knowledge_base import KnowledgeBaseService


def main():
    parser = argparse.ArgumentParser(description="Delete chunks by metadata.source.")
    parser.add_argument("--source", required=True)
    args = parser.parse_args()

    service = KnowledgeBaseService()
    before_count = service.count_by_source(args.source)
    deleted_count = service.delete_by_source(args.source)
    after_count = service.count_by_source(args.source)

    print(f"source: {args.source}")
    print(f"before: {before_count}")
    print(f"deleted: {deleted_count}")
    print(f"after: {after_count}")


if __name__ == "__main__":
    main()


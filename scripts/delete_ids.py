import argparse

from scripts._bootstrap import PROJECT_ROOT
from app.services.knowledge_base import KnowledgeBaseService


def main():
    parser = argparse.ArgumentParser(description="Delete chunks by Chroma ids.")
    parser.add_argument("--ids", required=True, help="Comma separated ids.")
    args = parser.parse_args()

    ids = [item.strip() for item in args.ids.split(",") if item.strip()]
    service = KnowledgeBaseService()
    deleted_count = service.delete_by_ids(ids)
    print(f"deleted: {deleted_count}")


if __name__ == "__main__":
    main()


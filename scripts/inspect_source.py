import argparse

from scripts._bootstrap import PROJECT_ROOT
from app.services.knowledge_base import KnowledgeBaseService


def main():
    parser = argparse.ArgumentParser(description="Inspect chunks by metadata.source.")
    parser.add_argument("--source", required=True)
    args = parser.parse_args()

    service = KnowledgeBaseService()
    result = service.chroma.get(where={"source": args.source})

    print(f"source: {args.source}")
    print(f"count: {len(result['ids'])}")

    for index, doc_id in enumerate(result["ids"], start=1):
        metadata = result["metadatas"][index - 1]
        document = result["documents"][index - 1]
        print(f"\n--- chunk {index} ---")
        print(f"id: {doc_id}")
        print(f"metadata: {metadata}")
        print(f"content: {document[:300]}")


if __name__ == "__main__":
    main()


import argparse

from scripts._bootstrap import PROJECT_ROOT
from app.services.rag_query import KnowledgeQueryService


def main():
    parser = argparse.ArgumentParser(description="Print raw retrieval results.")
    parser.add_argument("--query", required=True)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    service = KnowledgeQueryService()
    results = service.search_with_score(args.query, top_k=args.top_k)

    for index, (doc, score) in enumerate(results, start=1):
        print(f"\n--- result {index} ---")
        print(f"source: {doc.metadata.get('source')}")
        print(f"page: {doc.metadata.get('page')}")
        print(f"section: {doc.metadata.get('section_title')}")
        print(f"chunk_type: {doc.metadata.get('chunk_type')}")
        print(f"score: {score}")
        print(f"content: {doc.page_content[:800]}")


if __name__ == "__main__":
    main()


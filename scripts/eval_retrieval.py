import argparse
import json
from datetime import datetime, timezone

from scripts._bootstrap import PROJECT_ROOT
from app.services.rag_query import KnowledgeQueryService


def load_eval_questions(file_path: str) -> list[dict]:
    path = PROJECT_ROOT / file_path
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description="Evaluate retrieval hit rate.")
    parser.add_argument("--file", default="data/eval/eval_questions.json")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--keyword-hit-rate", type=float, default=0.5)
    parser.add_argument(
        "--report",
        default="reports/retrieval_eval.json",
        help="Write evaluation report to this path. Use empty string to disable.",
    )
    args = parser.parse_args()

    service = KnowledgeQueryService()
    eval_questions = load_eval_questions(args.file)
    pass_count = 0
    case_reports = []

    for index, item in enumerate(eval_questions, start=1):
        question = item["question"]
        expected_sources = item["expected_sources"]
        expected_keywords = item["expected_keywords"]
        results = service.search_with_score(question, top_k=args.top_k)
        actual_sources = [doc.metadata.get("source") for doc, score in results]
        top3_sources = actual_sources[:3]
        top3_contents = [doc.page_content for doc, score in results[:3]]
        joined_content = "\n".join(top3_contents)

        matched_sources = [source for source in expected_sources if source in top3_sources]
        matched_keywords = [
            keyword for keyword in expected_keywords if keyword in joined_content
        ]
        keyword_rate = len(matched_keywords) / len(expected_keywords)
        case_pass = bool(matched_sources) and keyword_rate >= args.keyword_hit_rate

        print(f"\n=== case {index} ===")
        print(f"question: {question}")
        print(f"expected_sources: {expected_sources}")
        print(f"actual_sources: {actual_sources}")
        print(f"matched_sources: {matched_sources}")
        print(f"matched_keywords: {matched_keywords}")
        print("status: pass" if case_pass else "status: fail")

        for result_index, (doc, score) in enumerate(results[:3], start=1):
            print(
                f"  {result_index}. source={doc.metadata.get('source')}, score={score}"
            )

        if case_pass:
            pass_count += 1

        case_reports.append(
            {
                "index": index,
                "question": question,
                "expected_sources": expected_sources,
                "actual_sources": actual_sources,
                "matched_sources": matched_sources,
                "expected_keywords": expected_keywords,
                "matched_keywords": matched_keywords,
                "keyword_hit_rate": keyword_rate,
                "passed": case_pass,
            }
        )

    total_count = len(eval_questions)
    report = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "top_k": args.top_k,
        "keyword_hit_rate_threshold": args.keyword_hit_rate,
        "total": total_count,
        "passed": pass_count,
        "failed": total_count - pass_count,
        "pass_rate": pass_count / total_count if total_count else 0,
        "cases": case_reports,
    }

    print(f"\ntotal: {total_count}")
    print(f"pass: {pass_count}")
    print(f"fail: {total_count - pass_count}")
    print(f"pass_rate: {pass_count / total_count * 100:.2f}%")

    if args.report:
        report_path = PROJECT_ROOT / args.report
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"report: {report_path}")


if __name__ == "__main__":
    main()

import logging

from app.core.config import require_dashscope_api_key, settings

logger = logging.getLogger(__name__)


class KnowledgeQueryService:
    def __init__(self, chroma=None, llm_client=None):
        self.api_key = None
        self.chroma = chroma
        self.llm_client = llm_client

        if self.chroma is None or self.llm_client is None:
            self.api_key = require_dashscope_api_key()

        if self.chroma is None:
            from langchain_chroma import Chroma
            from langchain_community.embeddings import DashScopeEmbeddings

            self.chroma = Chroma(
                collection_name=settings.chroma_collection_name,
                persist_directory=str(settings.chroma_persist_dir),
                embedding_function=DashScopeEmbeddings(
                    model=settings.embedding_model,
                    dashscope_api_key=self.api_key,
                ),
            )

        if self.llm_client is None:
            from openai import OpenAI

            self.llm_client = OpenAI(
                api_key=self.api_key,
                base_url=settings.llm_base_url,
            )

    def search(self, query: str, top_k: int = 3):
        if not isinstance(query, str) or not query.strip():
            return []
        return self.chroma.similarity_search(query, k=top_k)

    def search_with_score(self, query: str, top_k: int = 3):
        if not isinstance(query, str) or not query.strip():
            return []
        return self.chroma.similarity_search_with_score(query, k=top_k)

    def build_context(self, results, max_score: float | None = None) -> str:
        context_parts = []
        for doc, score in results:
            if max_score is not None and score > max_score:
                continue

            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page")
            title = doc.metadata.get("section_title")

            header_parts = [f"source: {source}"]
            if page is not None:
                header_parts.append(f"page: {page}")
            if title:
                header_parts.append(f"section: {title}")

            context_parts.append(
                "\n".join(
                    [
                        " | ".join(header_parts),
                        f"content: {doc.page_content}",
                    ]
                )
            )

        return "\n\n".join(context_parts)

    def build_sources(self, results, max_score: float | None = None) -> list[dict]:
        sources = []
        for doc, score in results:
            if max_score is not None and score > max_score:
                continue

            sources.append(
                {
                    "source": doc.metadata.get("source", "unknown"),
                    "page": doc.metadata.get("page"),
                    "score": float(score),
                    "content": doc.page_content,
                }
            )
        return sources

    def build_prompt(self, query: str, context: str) -> str:
        template = settings.prompt_path.read_text(encoding="utf-8")
        return template.format(query=query, context=context).strip()

    def generate_answer(self, prompt: str) -> str:
        completion = self.llm_client.chat.completions.create(
            model=settings.llm_model,
            messages=[{"role": "user", "content": prompt}],
        )
        return completion.choices[0].message.content

    def ask(self, query: str, top_k: int = 3, max_score: float | None = None) -> dict:
        results = self.search_with_score(query, top_k=top_k)
        sources = self.build_sources(results, max_score=max_score)
        context = self.build_context(results, max_score=max_score)
        logger.info(
            "rag retrieval: query=%s, top_k=%s, max_score=%s, raw_results=%s, filtered_sources=%s",
            query,
            top_k,
            max_score,
            len(results),
            len(sources),
        )

        if not context.strip():
            return {
                "query": query,
                "context": context,
                "prompt": "",
                "answer": "根据已知资料无法回答。",
                "sources": sources,
            }

        prompt = self.build_prompt(query, context)
        answer = self.generate_answer(prompt)
        return {
            "query": query,
            "context": context,
            "prompt": prompt,
            "answer": answer,
            "sources": sources,
        }


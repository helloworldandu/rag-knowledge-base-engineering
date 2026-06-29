from dataclasses import dataclass

from app.services.rag_query import KnowledgeQueryService


@dataclass
class FakeDocument:
    page_content: str
    metadata: dict


class FakeChroma:
    def __init__(self, results):
        self.results = results
        self.last_query = None
        self.last_k = None

    def similarity_search(self, query: str, k: int = 3):
        self.last_query = query
        self.last_k = k
        return [doc for doc, _score in self.results[:k]]

    def similarity_search_with_score(self, query: str, k: int = 3):
        self.last_query = query
        self.last_k = k
        return self.results[:k]


class FakeLLMClient:
    def __init__(self, answer: str = "mock answer"):
        self.chat = self
        self.completions = self
        self.answer = answer
        self.last_model = None
        self.last_messages = None

    def create(self, model: str, messages: list[dict]):
        self.last_model = model
        self.last_messages = messages
        return FakeCompletion(self.answer)


class FakeCompletion:
    def __init__(self, answer: str):
        self.choices = [FakeChoice(answer)]


class FakeChoice:
    def __init__(self, answer: str):
        self.message = FakeMessage(answer)


class FakeMessage:
    def __init__(self, content: str):
        self.content = content


def test_ask_generates_answer_and_sources_with_mock_dependencies():
    doc = FakeDocument(
        page_content="手机激活后非质量问题不支持无理由退货。",
        metadata={"source": "category_rules.md", "page": 2, "section_title": "数码商品"},
    )
    chroma = FakeChroma(results=[(doc, 0.31)])
    llm_client = FakeLLMClient(answer="已激活手机通常不支持无理由退货。")
    service = KnowledgeQueryService(chroma=chroma, llm_client=llm_client)

    result = service.ask("手机激活了还能退吗？", top_k=5, max_score=0.8)

    assert chroma.last_query == "手机激活了还能退吗？"
    assert chroma.last_k == 5
    assert result["answer"] == "已激活手机通常不支持无理由退货。"
    assert result["sources"] == [
        {
            "source": "category_rules.md",
            "page": 2,
            "score": 0.31,
            "content": "手机激活后非质量问题不支持无理由退货。",
        }
    ]
    assert "source: category_rules.md" in result["context"]
    assert "手机激活了还能退吗？" in result["prompt"]
    assert llm_client.last_messages[0]["content"] == result["prompt"]


def test_ask_returns_fallback_when_score_filter_removes_all_context():
    doc = FakeDocument(
        page_content="与问题无关的内容。",
        metadata={"source": "faq.md"},
    )
    service = KnowledgeQueryService(
        chroma=FakeChroma(results=[(doc, 1.2)]),
        llm_client=FakeLLMClient(answer="should not be used"),
    )

    result = service.ask("手机激活了还能退吗？", top_k=3, max_score=0.8)

    assert result["answer"] == "根据已知资料无法回答。"
    assert result["context"] == ""
    assert result["prompt"] == ""
    assert result["sources"] == []


def test_empty_query_returns_no_search_results_with_mock_dependencies():
    service = KnowledgeQueryService(
        chroma=FakeChroma(results=[]),
        llm_client=FakeLLMClient(),
    )

    assert service.search("", top_k=3) == []
    assert service.search_with_score("   ", top_k=3) == []
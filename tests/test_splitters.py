from app.chunking.splitters import (
    split_faq_by_qa,
    split_markdown_by_headers,
    split_text_by_strategy,
)


class SimpleSplitter:
    def split_text(self, text: str) -> list[str]:
        return [text[:5], text[5:]]


def test_markdown_headers_split_keeps_section_title():
    text = "# Policy\n\n## A\ncontent a\n\n## B\ncontent b"

    chunks = split_markdown_by_headers(text)

    assert len(chunks) == 2
    assert chunks[0]["metadata"]["chunk_type"] == "markdown_headers"
    assert chunks[0]["metadata"]["section_title"] == "A"
    assert "content a" in chunks[0]["content"]


def test_faq_split_by_question_heading():
    text = "## Q1 question\nanswer 1\n\n## Q2 question\nanswer 2"

    chunks = split_faq_by_qa(text)

    assert len(chunks) == 2
    assert chunks[1]["metadata"]["chunk_type"] == "faq_qa"
    assert chunks[1]["metadata"]["section_title"] == "Q2 question"


def test_recursive_strategy_requires_splitter():
    chunks = split_text_by_strategy(
        "abcdefg",
        strategy="recursive",
        recursive_splitter=SimpleSplitter(),
        min_split_char_number=1,
    )

    assert len(chunks) >= 2
    assert all(chunk["metadata"]["chunk_type"] == "recursive" for chunk in chunks)

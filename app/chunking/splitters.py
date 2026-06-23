def _make_chunk(content: str, chunk_type: str, section_title: str | None = None) -> dict:
    metadata = {"chunk_type": chunk_type}
    if section_title:
        metadata["section_title"] = section_title
    return {
        "content": content,
        "metadata": metadata,
    }


def split_recursive(text: str, splitter, min_split_char_number: int) -> list[dict]:
    if len(text) > min_split_char_number:
        parts = splitter.split_text(text)
    else:
        parts = [text]

    return [
        _make_chunk(content=part, chunk_type="recursive")
        for part in parts
        if part.strip()
    ]


def split_markdown_by_headers(text: str) -> list[dict]:
    sections = []
    current = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current:
                sections.append("\n".join(current).strip())
            current = [line]
        else:
            if not current and line.strip():
                continue
            current.append(line)

    if current:
        sections.append("\n".join(current).strip())

    chunks = []
    for section in sections:
        if not section:
            continue
        first_line = section.splitlines()[0].strip()
        section_title = first_line.lstrip("#").strip()
        chunks.append(
            _make_chunk(
                content=section,
                chunk_type="markdown_headers",
                section_title=section_title,
            )
        )

    return chunks


def split_faq_by_qa(text: str) -> list[dict]:
    sections = []
    current = []

    for line in text.splitlines():
        if line.startswith("## Q") and current:
            sections.append("\n".join(current).strip())
            current = [line]
        else:
            current.append(line)

    if current:
        sections.append("\n".join(current).strip())

    chunks = []
    for section in sections:
        if not section:
            continue
        first_line = section.splitlines()[0].strip()
        section_title = first_line.lstrip("#").strip()
        chunks.append(
            _make_chunk(
                content=section,
                chunk_type="faq_qa",
                section_title=section_title,
            )
        )

    return chunks


def split_text_by_strategy(
    text: str,
    strategy: str,
    recursive_splitter=None,
    min_split_char_number: int = 10,
) -> list[dict]:
    if strategy == "recursive":
        if recursive_splitter is None:
            raise ValueError("recursive_splitter is required for recursive strategy")
        return split_recursive(text, recursive_splitter, min_split_char_number)

    if strategy == "markdown_headers":
        return split_markdown_by_headers(text)

    if strategy == "faq_qa":
        return split_faq_by_qa(text)

    raise ValueError(f"unknown split strategy: {strategy}")

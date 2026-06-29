import pytest

from app.core.config import PROJECT_ROOT, check_runtime_readiness, require_dashscope_api_key, settings


def test_require_dashscope_api_key_raises_clear_error(monkeypatch):
    monkeypatch.delenv("DASHSCOPE_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("openai_api_key", raising=False)

    with pytest.raises(RuntimeError, match="DASHSCOPE_API_KEY is not configured"):
        require_dashscope_api_key()


def test_runtime_readiness_reports_missing_api_key(monkeypatch):
    monkeypatch.delenv("DASHSCOPE_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("openai_api_key", raising=False)

    result = check_runtime_readiness()

    assert result["ready"] is False
    assert result["checks"]["dashscope_api_key_configured"] is False


def test_project_root_points_to_repository_root():
    assert (PROJECT_ROOT / "README.md").exists()
    assert settings.prompt_path == PROJECT_ROOT / "prompts" / "rag_qa_zh.txt"

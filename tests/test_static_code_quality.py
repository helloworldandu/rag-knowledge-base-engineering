import ast
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _get_function_node(file_path: Path, function_name: str) -> ast.FunctionDef:
    tree = ast.parse(file_path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == function_name:
            return node
    raise AssertionError(f"function not found: {function_name}")


def test_delete_by_ids_does_not_reference_source_variable():
    function_node = _get_function_node(
        PROJECT_ROOT / "app" / "services" / "knowledge_base.py",
        "delete_by_ids",
    )

    names = {
        node.id
        for node in ast.walk(function_node)
        if isinstance(node, ast.Name)
    }

    assert "source" not in names

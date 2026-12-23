"""The TEST edition must have no way to publish."""
import ast

import yaml

import config

ROOT = config.ROOT


def sources():
    return [p for p in ROOT.rglob("*.py") if "tests" not in p.parts]


def test_no_publishing_modules_exist():
    assert not (ROOT / "youtube").exists()
    assert not (ROOT / "core" / "orchestrator.py").exists()
    assert not (ROOT / "core" / "state_store.py").exists()


def test_no_publishing_code_or_imports():
    for path in sources():
        text = path.read_text(encoding="utf-8")
        for forbidden in ("googleapis.com/upload", "oauth2.googleapis", '"push"', "git push", "api.github.com"):
            assert forbidden not in text, (path.name, forbidden)
        for node in ast.walk(ast.parse(text)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            assert not any(n.startswith(("youtube", "googleapiclient", "requests")) for n in names), path.name


def test_workflow_has_no_secrets_or_write_access():
    text = (ROOT / ".github/workflows/test.yml").read_text(encoding="utf-8")
    assert "secrets." not in text and "git push" not in text and "release" not in text.lower()
    assert yaml.safe_load(text)["permissions"] == {"contents": "read"}

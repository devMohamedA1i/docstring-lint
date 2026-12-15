from dev_docstring_lint import lint_source
from dev_docstring_lint.cli import main

GOOD = (
    "def greet(name, loud=False):\n"
    '    """Greet someone.\n'
    "\n"
    "    Args:\n"
    "        name: person to greet.\n"
    "        loud: shout the greeting.\n"
    "\n"
    "    Returns:\n"
    "        The greeting text.\n"
    "\n"
    "    Raises:\n"
    "        ValueError: if name is empty.\n"
    '    """\n'
    "    if not name:\n"
    "        raise ValueError('empty')\n"
    "    return name.upper() if loud else name\n"
)

BAD = "def greet(name, loud=False):\n    return name\n"

PARTIAL = (
    "def f(a, b):\n"
    '    """Only documents a.\n'
    "\n"
    "    Args:\n"
    "        a: first.\n"
    '    """\n'
    "    return a\n"
)


def test_good_docstring_passes():
    assert lint_source(GOOD) == []


def test_missing_and_undocumented():
    kinds = {i["issue"] for i in lint_source(BAD)}
    assert "missing-docstring" in kinds
    kinds2 = {i["issue"] for i in lint_source(PARTIAL)}
    assert "undocumented-arg" in kinds2
    assert "missing-returns" in kinds2


def test_cli(tmp_path, capsys):
    target = tmp_path / "mod.py"
    target.write_text(GOOD)
    assert main([str(target), "--fail-on-issues"]) == 0
    target.write_text(BAD)
    assert main([str(target), "--format", "json", "--fail-on-issues"]) == 1
    assert "missing-docstring" in capsys.readouterr().out

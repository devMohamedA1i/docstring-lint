"""Google/NumPy docstring linting against function signatures."""

from __future__ import annotations

import ast
import re

ARG_SECTION = re.compile(r"^(?:Args|Arguments|Parameters):\s*$", re.M)
NUMPY_ARGS = re.compile(r"^Parameters\s*\n\s*-{3,}\s*$", re.M)
RETURN_SECTION = re.compile(r"^(?:Returns|Return):", re.M)
RAISES_SECTION = re.compile(r"^(?:Raises|Exceptions):", re.M)
DOC_ARG = re.compile(r"^\s+(\w+)\s*(?:\([^)]*\))?\s*:", re.M)


def _params(node):
    args = node.args
    names = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
    names = [n for n in names if n not in {"self", "cls"}]
    if args.vararg:
        names.append(args.vararg.arg)
    if args.kwarg:
        names.append(args.kwarg.arg)
    return names


def _doc_args(docstring):
    if not docstring:
        return []
    section = ARG_SECTION.search(docstring) or NUMPY_ARGS.search(docstring)
    if not section:
        return []
    tail = docstring[section.end() :]
    stop = re.search(r"^\S", tail[1:], re.M)
    if stop:
        tail = tail[: stop.start() + 1]
    return DOC_ARG.findall(tail)


def lint_source(source, filename="<source>"):
    tree = ast.parse(source, filename=filename)
    issues = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if node.name.startswith("_") and not node.name.startswith("__"):
            continue
        doc = ast.get_docstring(node)
        label = f"{filename}:{node.lineno} {node.name}"
        if not doc:
            issues.append(
                {
                    "where": label,
                    "issue": "missing-docstring",
                    "detail": "public definition has no docstring",
                }
            )
            continue
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            params = _params(node)
            documented = _doc_args(doc)
            missing = [p for p in params if p not in documented]
            for param in missing:
                issues.append({"where": label, "issue": "undocumented-arg", "detail": param})
            returns_value = any(
                isinstance(n, ast.Return) and n.value is not None for n in ast.walk(node)
            )
            if returns_value and not RETURN_SECTION.search(doc) and node.name != "__init__":
                issues.append(
                    {
                        "where": label,
                        "issue": "missing-returns",
                        "detail": "function returns a value but documents none",
                    }
                )
            raises = any(isinstance(n, ast.Raise) for n in ast.walk(node))
            if raises and not RAISES_SECTION.search(doc):
                issues.append(
                    {
                        "where": label,
                        "issue": "missing-raises",
                        "detail": "function raises but documents no Raises section",
                    }
                )
    return issues


def lint_file(path):
    with open(path, encoding="utf-8") as handle:
        return lint_source(handle.read(), filename=str(path))

"""Guard the on-demand project docs and the completion-report contract (ADR-0005).

Projects created from this template inherit these tests, so a project that fills
in, grows or deletes an optional document must stay green: size limits apply only
while a document still carries the ``Status: TEMPLATE`` marker.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from ml_python_base.skills_sync.config import load_registry

REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTRY = load_registry(REPO_ROOT / "adapters/registry.toml")

ROUTED_DOCS = ("docs/PRODUCT.md", "docs/DESIGN.md", "docs/SECURITY.md")
OPTIONAL_DOCS = (*ROUTED_DOCS, "docs/VERIFICATION.md")
TEMPLATE_MARKER = "Status: TEMPLATE"
MAX_TEMPLATE_BYTES = 2500

SKILL = REPO_ROOT / ".github/skills/verify_changes.md"
GUIDE = REPO_ROOT / "docs/functional-verification.md"
STATUSES = {"PASS", "FAIL", "NOT_RUN", "BLOCKED", "NOT_APPLICABLE"}
REPORT_FIELDS = (
    "Objective",
    "Changes made",
    "Checks executed",
    "Functional behavior verified",
    "Evidence",
    "Remaining risks",
    "Final verdict",
)


def generated_region(text: str) -> str:
    match = re.search(
        r"<!-- BEGIN GENERATED SKILLS.*?-->(.*?)<!-- END GENERATED SKILLS -->",
        text,
        re.DOTALL,
    )
    assert match, "adapter file has no generated skills region"
    return match.group(1)


def expected_verdict(statuses: list[str]) -> str:
    """The verdict rule stated in verify_changes, over required checks."""
    for status in ("FAIL", "BLOCKED", "NOT_RUN"):
        if status in statuses:
            return status
    return "PASS"


@pytest.mark.parametrize("doc", ROUTED_DOCS)
def test_each_context_doc_is_routed_by_exactly_one_rule(doc: str) -> None:
    rules = [r for r in REGISTRY.catalog.routing_rules if doc in r]
    assert len(rules) == 1, f"{doc} must be routed by one registry rule"


@pytest.mark.parametrize("tool", REGISTRY.tools, ids=lambda t: t.id)
def test_adapters_route_context_docs_without_loading_them(tool) -> None:
    text = (REPO_ROOT / tool.adapter_file).read_text(encoding="utf-8")
    region = generated_region(text)
    for doc in ROUTED_DOCS:
        assert doc in region, f"{tool.adapter_file} does not route {doc}"
    for doc in OPTIONAL_DOCS:
        # `@path` is an eager import in Claude Code and Antigravity.
        assert f"@{doc}" not in text, f"{tool.adapter_file} loads {doc} eagerly"


def test_template_sync_never_overwrites_project_owned_docs() -> None:
    for doc in OPTIONAL_DOCS:
        for path in REGISTRY.template_sync.governance_paths:
            assert doc != path and not doc.startswith(f"{path}/"), (
                f"governance path '{path}' would overwrite {doc}"
            )


@pytest.mark.parametrize("doc", OPTIONAL_DOCS)
def test_unfilled_templates_stay_small(doc: str) -> None:
    path = REPO_ROOT / doc
    if not path.is_file():
        pytest.skip(f"{doc} is optional and absent")
    text = path.read_text(encoding="utf-8")
    if TEMPLATE_MARKER not in text:
        pytest.skip(f"{doc} is filled in; its size is the project's choice")
    assert TEMPLATE_MARKER in "\n".join(text.splitlines()[:5]), (
        "keep the marker at the top so an agent can stop reading there"
    )
    assert len(text.encode("utf-8")) <= MAX_TEMPLATE_BYTES


def test_verify_changes_defines_the_completion_report() -> None:
    text = SKILL.read_text(encoding="utf-8")
    for status in STATUSES:
        assert f"`{status}`" in text, f"verify_changes does not define {status}"
    for field in REPORT_FIELDS:
        assert f"**{field}**" in text, f"completion report lacks '{field}'"


def test_structured_evidence_example_follows_the_contract() -> None:
    blocks = re.findall(
        r"```json\n(.*?)```", GUIDE.read_text(encoding="utf-8"), re.DOTALL
    )
    reports = [json.loads(block) for block in blocks]
    assert reports, "the guide must show one structured report"
    for report in reports:
        assert report["schema"] == "verification-report/v1"
        assert set(report) == {
            "schema",
            "objective",
            "changes",
            "checks",
            "functional",
            "risks",
            "verdict",
        }
        entries = report["checks"] + report["functional"]
        for entry in entries:
            assert set(entry) == {"name", "command", "status", "evidence"}
            assert entry["status"] in STATUSES
        assert report["verdict"] == expected_verdict([e["status"] for e in entries])

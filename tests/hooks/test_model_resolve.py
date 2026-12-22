"""Test pinned selection and separate observations using synthetic catalogs."""

import json
from pathlib import Path
from runpy import run_path

import pytest

TOOLS_DIR = Path(__file__).resolve().parents[2] / "plugins" / "common" / "tools"
POLICY = json.loads((TOOLS_DIR / "model_tiers.json").read_text(encoding="utf-8"))
RESOLVER = run_path(str(TOOLS_DIR / "model_resolve.py"))
PIN = "gpt-9.2-sol"
NEWER = "gpt-9.10-sol"


def _model(slug=PIN, **fields):
    return {
        "slug": slug,
        "visibility": "list",
        **fields,
    }


def _catalog(*rows):
    return {
        "identity": "synthetic-account",
        "fetched_at": "2029-12-31T23:59:40Z",
        "client_version": "0.123.0",
        "models": list(rows),
    }


def _resolve(**options):
    return RESOLVER["resolve_pair"](
        POLICY,
        **{
            "tier": "sonnet",
            "effort": "high",
            "pins": {"sol": PIN},
            "deny": [],
            "opt_in_codex": True,
            **options,
        },
    )


def _diagnose(*rows, pins=None):
    return RESOLVER["diagnose"](
        POLICY, pins={"sol": PIN} if pins is None else pins, catalog=_catalog(*rows)
    )


@pytest.mark.parametrize(
    ("options", "reason"),
    [
        ({"opt_in_codex": False}, "routing is disabled"),
        ({"opt_in_codex": "yes"}, "routing is disabled"),
        ({"tier": "other"}, "outside the tier policy"),
        ({"pins": {}}, "No Codex pin"),
        ({"pins": {"astra": "gpt-9-astra"}}, "No Codex pin"),
        ({"pins": {"sol": "gpt-9-astra"}}, "policy syntax and family"),
        ({"pins": {"sol": "gpt-9-sol-preview"}}, "policy syntax and family"),
        ({"pins": {"sol": "gpt-9-sol\n"}}, "policy syntax and family"),
        ({"pins": {"sol": "gpt-\uff19-sol"}}, "policy syntax and family"),
        ({"pins": {"sol": None}}, "policy syntax and family"),
        ({"deny": [PIN]}, "is excluded"),
        ({"effort": "ultra"}, "outside the Codex tier policy"),
    ],
)
def test_pair_omissions(options, reason):
    result = _resolve(**options)
    assert result.keys() == {"omit", "reason"}
    assert result["omit"] is True
    assert reason in result["reason"]


def test_pair_defers_validation_to_codex_spawn():
    assert _resolve() == {
        "model": PIN,
        "reasoning_effort": "high",
        "verified_by": "spawn",
    }


def test_diagnose_reports_absence_retirement_and_higher_generation():
    notes = _diagnose(
        _model(upgrade={"retirement_at": "private-retirement-field"}),
        _model(NEWER),
        _model("gpt-12-sol"),
        pins={"sol": PIN, "astra": "gpt-9-astra", "luna": "gpt-9-luna"},
    )
    assert [(note["family"], note["kind"]) for note in notes] == [
        ("astra", "pin_missing"),
        ("sol", "pin_retirement"),
        ("sol", "higher_generation"),
        ("luna", "pin_missing"),
    ]
    assert all(
        "Catalog source and account are unverified." in note["reason"] for note in notes
    )
    assert "synthetic-account" not in json.dumps(notes)
    assert "private-retirement-field" not in json.dumps(notes)


@pytest.mark.parametrize(
    "row",
    [
        _model("gpt-9.1-sol"),
        _model("gpt-09.02-sol"),
        _model("gpt-99-astra"),
        _model("gpt-99-sol-preview"),
        _model("gpt-99-sol", visibility="hide"),
        _model("gpt-99-sol", visibility="none"),
        _model(upgrade={"retirement_at": None}),
        None,
    ],
)
def test_diagnose_ignores_rows_without_a_matching_observation(row):
    assert _diagnose(_model(), row) == []


@pytest.mark.parametrize(
    ("pin", "listed"),
    [
        ("gpt-6-sol", "gpt-6.0-sol"),
        ("gpt-6.0-sol", "gpt-6-sol"),
        ("gpt-6-sol", "gpt-6.00.0-sol"),
    ],
)
def test_diagnose_ignores_trailing_generation_zeros(pin, listed):
    assert _diagnose(_model(pin), _model(listed), pins={"sol": pin}) == []


def test_diagnose_can_report_higher_generation_for_an_absent_pin():
    assert [note["kind"] for note in _diagnose(_model(NEWER))] == [
        "pin_missing",
        "higher_generation",
    ]


def test_diagnose_ignores_unpinned_families_and_invalid_pins():
    assert _diagnose(_model(NEWER), pins={}) == []
    assert _diagnose(_model(NEWER), pins={"luna": PIN}) == []


def test_diagnose_handles_large_generation_components():
    assert [
        note["kind"] for note in _diagnose(_model(), _model(f"gpt-{'9' * 5000}-sol"))
    ] == [
        "higher_generation",
    ]

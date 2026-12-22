"""Resolve a user-pinned Codex pair and report separate catalog observations."""

from __future__ import annotations

import re
from collections.abc import Collection, Iterator, Mapping

_GENERATION_PATTERN = re.compile(r"[0-9]+(?:\.[0-9]+)*")


class InvalidSlugCapture(ValueError):
    """A policy match failed to capture a generation and an allowed family."""


def _slug_parts(
    pattern: re.Pattern, families: Collection[str], slug: object
) -> tuple[str, str] | None:
    if not isinstance(slug, str) or (match := pattern.fullmatch(slug)) is None:
        return None
    if pattern.groups != 2:
        raise InvalidSlugCapture
    generation, family = match.groups()
    if (
        not generation
        or not _GENERATION_PATTERN.fullmatch(generation)
        or family not in families
    ):
        raise InvalidSlugCapture
    return generation, family


def _catalog_rows(catalog: Mapping | list) -> Iterator[Mapping]:
    rows = catalog.get("models") if isinstance(catalog, Mapping) else catalog
    if isinstance(rows, list):
        yield from (row for row in rows if isinstance(row, Mapping))


def resolve_pair(
    policy: Mapping,
    *,
    tier: str,
    effort: str,
    pins: Mapping[str, str],
    deny: Collection[str],
    opt_in_codex: bool,
) -> dict:
    """Return the pinned model and kit effort together, or a fixed omission reason.

    ``verified_by: "spawn"`` means the pair is pending validation. Codex validates
    it at spawn time. InvalidSlugCapture identifies a broken policy match.
    """
    if opt_in_codex is not True:
        return {"omit": True, "reason": "Codex tier routing is disabled."}
    tier_policy = policy["tiers"].get(tier)
    if tier_policy is None:
        return {"omit": True, "reason": "The agent tier is outside the tier policy."}
    family = tier_policy["codex_family"]
    if family not in pins:
        return {"omit": True, "reason": "No Codex pin is configured for this tier."}
    slug = pins[family]
    parts = _slug_parts(
        re.compile(policy["slug_pattern"], re.ASCII), policy["families"], slug
    )
    if parts is None or parts[1] != family:
        return {
            "omit": True,
            "reason": "The Codex pin does not match the policy syntax and family.",
        }
    if slug in deny:
        return {"omit": True, "reason": "The Codex pin is excluded."}
    if effort not in policy["effort"]["codex"]:
        return {
            "omit": True,
            "reason": "The requested effort is outside the Codex tier policy.",
        }

    return {
        "model": slug,
        "reasoning_effort": effort,
        "verified_by": "spawn",
    }


_OBSERVATIONS = {
    "pin_missing": "The catalog has no row for the pin.",
    "pin_retirement": "The pin row has a retirement notice.",
    "higher_generation": "The catalog lists a higher generation in the same family.",
}


def _generation(generation: str) -> tuple[tuple[int, str], ...]:
    # Compare decimal components numerically without converting arbitrary-length input.
    parts = [part.lstrip("0") for part in generation.split(".")]
    while len(parts) > 1 and not parts[-1]:
        parts.pop()
    return tuple((len(part), part) for part in parts)


def _has_retirement(row: Mapping) -> bool:
    upgrade = row.get("upgrade")
    return isinstance(upgrade, Mapping) and upgrade.get("retirement_at") is not None


def diagnose(
    policy: Mapping, *, pins: Mapping[str, str], catalog: Mapping | list
) -> list[dict]:
    """Report observations or raise InvalidSlugCapture for a broken policy match."""
    pattern = re.compile(policy["slug_pattern"], re.ASCII)
    families = policy["families"]
    by_slug: dict[str, list[Mapping]] = {}
    highest_listed: dict[str, tuple[tuple[int, str], ...]] = {}
    for row in _catalog_rows(catalog):
        slug = row.get("slug")
        parts = _slug_parts(pattern, families, slug)
        if parts is None:
            continue
        by_slug.setdefault(slug, []).append(row)
        if row.get("visibility") == "list":
            generation, family = parts
            highest_listed[family] = max(
                highest_listed.get(family, ()), _generation(generation)
            )

    observations = []
    for family in families:
        pin = pins.get(family)
        parts = _slug_parts(pattern, families, pin)
        if parts is None or parts[1] != family:
            continue
        pin_rows = by_slug.get(pin, ())
        kinds = []
        if not pin_rows:
            kinds.append("pin_missing")
        if any(_has_retirement(row) for row in pin_rows):
            kinds.append("pin_retirement")
        if highest_listed.get(family, ()) > _generation(parts[0]):
            kinds.append("higher_generation")
        observations.extend(
            {
                "kind": kind,
                "family": family,
                "reason": "Observation only. "
                + _OBSERVATIONS[kind]
                + " Catalog source and account are unverified.",
            }
            for kind in kinds
        )
    return observations

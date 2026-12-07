"""Gap to target (owner, 2026-12-07): a target mix by amount paid, the gap per part, and how the plan's
monthly investing closes it. Synthetic figures only."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from foundation.production.household_plan import HouseholdPlanError, normalize_allocation_targets

ROOT = Path(__file__).resolve().parents[2]
HOMESTEAD = ROOT / "foundation/production/dashboard_assets/homestead.js"
HARNESS = ROOT / "tests/js/allocation_harness.js"


@pytest.fixture(scope="module")
def out():
    if not shutil.which("node"):
        pytest.skip("node is not installed")
    run = subprocess.run(["node", str(HARNESS), str(HOMESTEAD)], capture_output=True, text=True, check=True, timeout=30)
    return json.loads(run.stdout)


def test_amount_paid_per_part_counts_only_what_is_held(out):
    assert out["withSingles"] == {"mtg": 4500, "pokemon": 1000, "etf": 0, "crypto": 0, "metals": 100}
    assert out["noSingles"]["mtg"] == 3500


def test_gap_is_measured_against_the_most_overweight_part(out):
    p = out["plan"]
    assert p["now"] == 5600 and p["total"] == pytest.approx(20000)          # 4,500 / 22.5%
    assert p["gaps"]["mtg"] == pytest.approx(0)
    assert p["gaps"]["pokemon"] == pytest.approx(3500)
    assert p["gaps"]["etf"] == pytest.approx(4500) and p["gaps"]["crypto"] == pytest.approx(4500)
    assert p["gaps"]["metals"] == pytest.approx(1900)
    assert p["gapTotal"] == pytest.approx(14400)


def test_monthly_money_is_split_by_the_gaps_and_the_closing_month_is_found(out):
    p = out["plan"]
    nxt = p["next"]
    assert nxt["month"] == "2027-01" and nxt["money"] == 4000              # December has no planned investing
    assert sum(nxt["split"].values()) == pytest.approx(4000)
    assert nxt["split"]["mtg"] == pytest.approx(0)
    assert nxt["split"]["etf"] == pytest.approx(4000 * 4500 / 14400)
    assert p["balanced"] == "2027-07"                                     # cumulative 15,500 >= 14,400


def test_at_target_already_follows_the_mix(out):
    b = out["balancedAlready"]
    assert b["balanced"] == "now"
    assert b["next"]["split"]["metals"] == pytest.approx(400)


def test_targets_are_validated():
    assert normalize_allocation_targets(None) is None
    t = normalize_allocation_targets({"mtg": 0.225, "pokemon": 0.225, "etf": 0.225, "crypto": 0.225, "metals": 0.1})
    assert t["metals"] == 0.1
    for bad in ({"mtg": 0.5, "etf": 0.4}, {"stocks": 1.0}, {"mtg": "x"}, {"mtg": 1.5, "etf": -0.5}):
        with pytest.raises(HouseholdPlanError):
            normalize_allocation_targets(bad)


def test_section_is_wired_into_the_page_and_the_settings_form():
    src = HOMESTEAD.read_text()
    assert "${allocationSection()}" in src
    assert 'data-home-set="allocation_mtg_singles"' in src and "target:${k}" in src
    assert all(ord(c) < 128 for c in src)

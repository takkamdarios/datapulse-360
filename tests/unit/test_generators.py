from __future__ import annotations

from data.generators.generate import DEFAULT_SEED, generate_all


def test_generate_all_is_deterministic(tmp_path):
    a = generate_all(seed=DEFAULT_SEED, output_dir=tmp_path / "a")
    b = generate_all(seed=DEFAULT_SEED, output_dir=tmp_path / "b")
    assert list(a.keys()) == list(b.keys())
    for name in a:
        assert a[name].equals(b[name])
    assert (tmp_path / "a" / "manifest.json").exists()


def test_generate_all_volumes():
    data = generate_all(seed=DEFAULT_SEED, output_dir=None)
    assert len(data["applications"]) == 150
    assert len(data["incidents"]) == 2500
    assert len(data["suppliers"]) == 8
    assert len(data["contracts"]) == 150
    assert len(data["security_risks"]) == 180
    assert data["license_capacity"]["purchased_seats"].min() >= 20
    assert set(data["license_assignments"]["status"].unique()) <= {"active", "inactive_candidate"}

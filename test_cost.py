import pytest

import cost


def test_cost_formula(tmp_path, monkeypatch):
    monkeypatch.setattr(cost, "LOG", tmp_path / "log.csv")
    total = cost.record_usage(34, 221)
    assert total == pytest.approx(0.0001139, rel=1e-3)


def test_budget_guard(tmp_path, monkeypatch):
    monkeypatch.setattr(cost, "LOG", tmp_path / "log.csv")
    monkeypatch.setattr(cost, "LIMIT_USD", 0.0001)
    cost.record_usage(34, 221)  # costs about $0.00011, over the limit
    with pytest.raises(cost.BudgetExceeded):
        cost.check_budget()

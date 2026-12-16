"""Advanced switches Stockouts, Markdowns and Anomalies: the value in the app reaches the generator."""
import pytest

from func import service
from ui import app as ui_app
from ui import runs

SIZES = (1_000, 1_000, 2_000)  # Small preset: customers, products, order lines
TABLES = {"stockouts": ["lost_demand_data"], "markdowns": ["markdown_data", "outlet_data"],
          "anomalies": ["anomaly_data"]}
START = runs.start  # the real one; the tests replace runs.start to catch what the app hands over


def run_from_app(monkeypatch, stockouts, markdowns, anomalies):
    """Click Generate with these switches and run the parameters the app hands over, in the foreground."""
    handed = {}
    monkeypatch.setattr(ui_app.runs, "start", lambda params: handed.setdefault("params", params) and "id")
    result = ui_app.start_run(1, *SIZES, 2023, 2024, 20, [1] * 12, [1] * 7, "en", 42, False, "none",
                              stockouts, markdowns, anomalies)
    assert result[2] is None, "the app reported a parameter error"
    run = runs.get(START(handed["params"], background=False))
    assert run.error is None
    return run


@pytest.fixture(scope="module")
def all_on():
    with pytest.MonkeyPatch.context() as mp:
        return run_from_app(mp, True, True, True)


@pytest.fixture(scope="module")
def all_off():
    with pytest.MonkeyPatch.context() as mp:
        return run_from_app(mp, False, False, False)


def test_switches_default_to_the_settings():
    import settings.inventory_settings as inv
    import settings.quality_settings as qs

    defaults = service.GenerationParams()
    assert (defaults.stockouts, defaults.markdowns, defaults.anomalies) == (inv.stockouts, inv.markdowns,
                                                                            qs.inject_anomalies)
    fields = ui_app.parameter_fields()
    for name, value in (("stockouts", inv.stockouts), ("markdowns", inv.markdowns), ("anomalies", qs.inject_anomalies)):
        switch = fields[name].children[1].children
        assert (switch.id, switch.checked) == (name, value)


@pytest.mark.parametrize("switch", TABLES)
def test_switch_on_fills_its_tables(all_on, switch):
    for table in TABLES[switch]:
        assert len(all_on.datasets[table]) > 0, table


@pytest.mark.parametrize("switch", TABLES)
def test_switch_off_leaves_its_tables_empty(all_off, switch):
    for table in TABLES[switch]:
        assert all_off.datasets[table].empty, table


def test_anomalies_off_means_no_fraud(all_on, all_off):
    assert all_on.datasets["order_data"]["is_fraud"].sum() > 0
    assert all_off.datasets["order_data"]["is_fraud"].sum() == 0


def test_markdowns_without_stockouts_are_rejected():
    assert any("markdowns need stockouts" in problem
               for problem in service.GenerationParams(stockouts=False, markdowns=True).errors())


def test_app_never_sends_markdowns_without_stockouts(monkeypatch):
    handed = {}
    monkeypatch.setattr(ui_app.runs, "start", lambda params: handed.setdefault("params", params) and "id")
    ui_app.start_run(1, *SIZES, 2023, 2024, 20, [1] * 12, [1] * 7, "en", 42, False, "none", False, True, True)
    assert (handed["params"].stockouts, handed["params"].markdowns) == (False, False)


def test_markdowns_switch_follows_stockouts():
    assert ui_app.markdowns_need_stockouts(False) == (True, False)
    disabled, checked = ui_app.markdowns_need_stockouts(True)
    assert disabled is False and checked is ui_app.no_update


@pytest.mark.parametrize("table, field", [("lost_demand_data", "Stockouts"), ("markdown_data", "Markdowns"),
                                          ("outlet_data", "Markdowns"), ("anomaly_data", "Anomalies"),
                                          ("quality_issue_data", "Dirty data")])
def test_empty_table_names_the_switch_that_fills_it(all_off, table, field):
    caption = ui_app.table_view(all_off.datasets[table], hint=ui_app.empty_table_hint(table, all_off.params))[1]
    assert f"Advanced → {field}" in caption.children


def test_filled_table_has_no_hint(all_on):
    assert ui_app.empty_table_hint("lost_demand_data", all_on.params) is None
    assert ui_app.empty_table_hint("sales_data", all_on.params) is None

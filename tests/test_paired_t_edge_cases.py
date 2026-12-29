"""Regression tests for degenerate paired forecast comparisons."""

from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest
from scipy import stats

from csep.core.poisson_evaluations import _t_test_ndarray, paired_t_test


pytestmark = pytest.mark.filterwarnings("error::RuntimeWarning")


@pytest.mark.parametrize("first, second, count", [
    ([], [], 0), ([], [], 2), ([], [1, 2], 2), ([1, 2], [], 2),
    ([0, 1], [1, 2], 2), ([1, 2], [-1, 1], 2),
    ([np.nan, 1], [1, 2], 2), ([1, 2], [1, np.inf], 2),
])
def test_undefined_gain(first, second, count):
    out = _t_test_ndarray(first, second, count, 2., 3.)
    assert np.isnan(list(out.values())).all()


@pytest.mark.parametrize("first, second", [
    ([0.01], [0.015]),
    ([0.01, 0.01], [0.015, 0.015]),
    ([1., 2., 4.], [2., 4., 8.]),
    ([1., 1.], [1., 1.]),
])
def test_undefined_t_preserves_gain(first, second):
    count = len(first)
    catalog = SimpleNamespace(event_count=count, name="observed")
    forecast, benchmark = Mock(magnitudes=[3.]), Mock()
    forecast.target_event_rates.return_value = first, 2.
    benchmark.target_event_rates.return_value = second, 3.
    result = paired_t_test(forecast, benchmark, catalog)
    assert result.status == "not-valid"
    assert result.observed_statistic == pytest.approx(
        np.log(first[0] / second[0]) + 1 / count)
    assert np.isnan(result.test_distribution).all()
    assert np.isnan(result.quantile[0])
    if count == 1:
        assert np.isnan(result.quantile[1])
    else:
        assert result.quantile[1] == pytest.approx(stats.t.ppf(.975, count - 1))


def test_paired_t_matches_one_sample_test():
    first = np.array([.1, .8, .3, .5])
    second = np.array([.4, .5, .2, .2])
    out = _t_test_ndarray(first, second, 4, 2., 3., alpha=.1)
    gains = np.log(first / second) + .25
    assert out["t_statistic"] == pytest.approx(stats.ttest_1samp(gains, 0).statistic)
    expected = stats.t.interval(.9, 3, loc=gains.mean(), scale=stats.sem(gains))
    np.testing.assert_allclose([out["ig_lower"], out["ig_upper"]], expected)


def test_mismatched_pairs_do_not_broadcast():
    with pytest.raises(ValueError, match="shape"):
        _t_test_ndarray([1.], [1., 2.], 2, 1., 3.)


def test_plot_marks_undefined_test():
    import matplotlib.pyplot as plt
    from csep.models import EvaluationResult
    from csep.plots import plot_comparison_test

    result = EvaluationResult(name="Paired T-Test", sim_name=("A", "B"),
                              observed_statistic=.5, status="not-valid",
                              quantile=(np.nan, np.nan, .05),
                              test_distribution=(np.nan, np.nan))
    fig, ax = plt.subplots()
    try:
        plot_comparison_test([result], ax=ax)
        assert any(text.get_text() == "N/A" for text in ax.texts)
        assert not ax.containers
    finally:
        plt.close(fig)

"""A saved negative binomial N-test carries its own plotting parameters."""

import json
from types import SimpleNamespace

import matplotlib.pyplot as plt
import numpy as np
import pytest
from scipy.stats import nbinom

from csep.core.binomial_evaluations import negative_binomial_number_test
from csep.models import EvaluationResult
from csep.utils.plots import plot_consistency_test, plot_pvalues_and_intervals


def saved_result(variance):
    forecast = SimpleNamespace(event_count=10., name="forecast", magnitudes=[3.])
    catalog = SimpleNamespace(event_count=60, name="observed")
    result = negative_binomial_number_test(forecast, catalog, variance)
    return EvaluationResult.from_dict(json.loads(json.dumps(result.to_dict())))


@pytest.fixture(params=["consistency", "pvalues"])
def plot(request):
    fig, ax = plt.subplots()

    def draw(results, variance=None):
        if request.param == "consistency":
            with pytest.warns(DeprecationWarning):
                plot_consistency_test(results, axes=ax, variance=variance)
            return ax, .95
        plot_pvalues_and_intervals(results, ax, var=variance)
        return ax, .975

    yield draw
    plt.close(fig)


def check_intervals(ax, level, variances):
    # Each row has a model interval and a separate, outlying observation.
    rows = {}
    for lines in ax.collections:
        for segment in lines.get_segments():
            rows[segment[0, 1]] = segment[:, 0]
    assert len(rows) == len(variances)
    for i, var in enumerate(reversed(variances)):
        expected = nbinom.interval(level, 100 / (var - 10), 10 / var)
        np.testing.assert_allclose(rows[i], expected)
    assert any(line.get_marker() == "o" and line.get_xdata()[0] == 60
               for line in ax.lines)


def test_saved_variance_per_result(plot):
    variances = [20., 80.]
    ax, level = plot([saved_result(v) for v in variances])
    check_intervals(ax, level, variances)


@pytest.mark.parametrize("legacy", [True, False])
def test_explicit_variance(plot, legacy):
    result = saved_result(20.)
    if legacy:
        result.test_distribution = result.test_distribution[:2]
    ax, level = plot([result], variance=80.)
    check_intervals(ax, level, [80.])


def test_missing_variance(plot):
    result = saved_result(20.)
    result.test_distribution = result.test_distribution[:2]
    with pytest.raises(ValueError, match="variance"):
        plot([result])


@pytest.mark.parametrize("variance", [10., 9., np.nan, np.inf])
def test_invalid_variance(plot, variance):
    with pytest.raises(ValueError, match="variance"):
        plot([saved_result(20.)], variance=variance)

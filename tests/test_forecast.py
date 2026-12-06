import os
import unittest
import numpy
from csep import load_catalog_forecast
from csep.core import regions
from csep.core.forecasts import GriddedForecast
from csep.models import EvaluationResult


def get_test_catalog_root():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(root_dir, 'artifacts', 'test_ascii_catalogs')
    return data_dir


class TestCatalogForecastCreation(unittest.TestCase):

    def test_all_present(self):
        fname = os.path.join(get_test_catalog_root(), 'all_present.csv')
        test_fore = load_catalog_forecast(fname)
        total_event_count = numpy.array([cat.event_count for cat in test_fore]).sum()
        self.assertEqual(10, test_fore.n_cat)
        self.assertEqual(10, total_event_count)

    def test_ascii_load_all_empty(self):
        fname = os.path.join(get_test_catalog_root(), 'all_empty.csv')
        test_fore = load_catalog_forecast(fname)
        total_event_count = numpy.array([cat.event_count for cat in test_fore]).sum()
        self.assertEqual(0, total_event_count)
        self.assertEqual(10, test_fore.n_cat)
        numpy.testing.assert_array_equal([cat.catalog_id for cat in test_fore], numpy.arange(10))

    def test_ascii_load_all_empty_verbose(self):
        fname = os.path.join(get_test_catalog_root(), 'all_empty_verbose.csv')
        test_fore = load_catalog_forecast(fname)
        total_event_count = numpy.array([cat.event_count for cat in test_fore]).sum()
        self.assertEqual(0, total_event_count)
        self.assertEqual(10, test_fore.n_cat)
        numpy.testing.assert_array_equal([cat.catalog_id for cat in test_fore], numpy.arange(10))

    def test_ascii_load_last_empty(self):
        fname = os.path.join(get_test_catalog_root(), 'last_empty.csv')
        test_fore = load_catalog_forecast(fname)
        total_event_count = numpy.array([cat.event_count for cat in test_fore]).sum()
        self.assertEqual(1, total_event_count)
        self.assertEqual(10, test_fore.n_cat)
        numpy.testing.assert_array_equal([cat.catalog_id for cat in test_fore], numpy.arange(10))

    def test_ascii_some_missing(self):
        fname = os.path.join(get_test_catalog_root(), 'some_empty.csv')
        test_fore = load_catalog_forecast(fname)
        total_event_count = numpy.array([cat.event_count for cat in test_fore]).sum()
        print([(cat.event_count, cat.catalog_id) for cat in test_fore])
        self.assertEqual(2, total_event_count)
        self.assertEqual(10, test_fore.n_cat)
        numpy.testing.assert_array_equal([cat.catalog_id for cat in test_fore], numpy.arange(10))

    def test_ascii_some_missing_verbose(self):
        fname = os.path.join(get_test_catalog_root(), 'all_present.csv')
        test_fore = load_catalog_forecast(fname)
        total_event_count = numpy.array([cat.event_count for cat in test_fore]).sum()
        print([(cat.event_count, cat.catalog_id) for cat in test_fore])
        self.assertEqual(10, total_event_count)
        self.assertEqual(10, test_fore.n_cat)
        numpy.testing.assert_array_equal([cat.catalog_id for cat in test_fore], numpy.arange(10))

    def test_get_event_counts(self):
        fname = os.path.join(get_test_catalog_root(), 'all_present.csv')
        test_fore = load_catalog_forecast(fname)
        numpy.testing.assert_array_equal(numpy.ones(10), test_fore.get_event_counts())

    def test_multiple_iterations(self):
        fname = os.path.join(get_test_catalog_root(), 'all_present.csv')
        test_fore = load_catalog_forecast(fname)
        ec1 = [cat.event_count for cat in test_fore]
        ec2 = [cat.event_count for cat in test_fore]
        numpy.testing.assert_array_equal(ec1, ec2)
    def test_event_counts_multiple_iterations(self):
        fname = os.path.join(get_test_catalog_root(), 'all_present.csv')
        test_fore = load_catalog_forecast(fname)
        for _ in test_fore:
            pass
        for _ in test_fore:
            pass
        self.assertEqual(10, len(test_fore.get_event_counts()))

    def test_expected_rates_second_call(self):
        fname = os.path.join(get_test_catalog_root(), 'all_present.csv')
        region = regions.california_relm_region(magnitudes=regions.magnitude_bins(2.5, 8.95, 0.1))
        test_fore = load_catalog_forecast(fname, region=region, filter_spatial=True,
                                          apply_filters=True)
        rates = test_fore.get_expected_rates()
        self.assertIs(rates, test_fore.get_expected_rates())


class TestGriddedForecastCreation(unittest.TestCase):

    def test_region_not_modified(self):
        region = regions.california_relm_region()
        m1 = regions.magnitude_bins(4.95, 8.95, 0.1)
        m2 = regions.magnitude_bins(5.95, 8.95, 0.1)
        f1 = GriddedForecast(data=numpy.ones((region.num_nodes, len(m1))), region=region,
                             magnitudes=m1)
        GriddedForecast(data=numpy.ones((region.num_nodes, len(m2))), region=f1.region,
                        magnitudes=m2)
        numpy.testing.assert_array_equal(f1.magnitudes, m1)
        self.assertIsNone(getattr(region, 'magnitudes', None))


class TestEvaluationResultDict(unittest.TestCase):

    def test_to_dict_distribution(self):
        for td in [None, 'normal', numpy.arange(3), [1, 2]]:
            adict = EvaluationResult(test_distribution=td).to_dict()
            new = EvaluationResult.from_dict(adict)
            if td is None or isinstance(td, str):
                self.assertEqual(new.test_distribution, td)
            else:
                numpy.testing.assert_array_equal(new.test_distribution, td)


if __name__ == '__main__':
    unittest.main()

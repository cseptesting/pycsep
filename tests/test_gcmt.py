import os.path
import unittest
from datetime import datetime, timezone
from unittest import mock
from urllib.error import HTTPError

import vcr

from csep.utils import gcmt
from csep.utils.gcmt import HOST, gcmt_search, ndk_sources, parse_ndk
from csep.utils.readers import _query_gcmt

root_dir = os.path.dirname(os.path.abspath(__file__))
FULL = f"{HOST}/jan76_dec25.ndk.gz"


def gcmt_dir():
    return os.path.join(root_dir, 'artifacts', 'gCMT')


def sample():
    with open(os.path.join(gcmt_dir(), 'sample.ndk')) as f:
        return f.read()


def blocks(text):
    lines = text.splitlines()
    return {lines[i + 1][:16].strip(): "\n".join(lines[i:i + 5]) for i in range(0, len(lines), 5)}


def ms(*args):
    return int(datetime(*args, tzinfo=timezone.utc).timestamp() * 1000)


class TestParseNdk(unittest.TestCase):

    def test_centroid_values(self):
        events = parse_ndk(sample())
        self.assertEqual(events, [
            ('M010176A', 189307793400, -29.25, -176.96, 47.8, 7.3),
            ('C201002262031A', 1267216289700, 25.86, 128.61, 18.0, 7.0),
            ('C201002270634A', 1267252514500, -35.98, -73.15, 23.2, 8.8),
            ('S201002270801A', 1267257689800, -38.09, -75.41, 19.9, 7.4),
            ('C202611301336A', 1796045767500, 16.36, -93.73, 127.5, 6.8),
        ])

    def test_time_is_hypocenter_plus_shift(self):
        maule = parse_ndk(blocks(sample())['C201002270634A'])[0]
        self.assertEqual(maule[1], ms(2010, 2, 27, 6, 35, 14) + 500)

    def test_second_60(self):
        b = blocks(sample())['C201002270634A'].replace('06:34:15.6', '06:33:60.0')
        self.assertEqual(parse_ndk(b)[0][1], ms(2010, 2, 27, 6, 34, 58) + 900)

    def test_mw_from_scalar_moment(self):
        b = blocks(sample())['C201002270634A'].splitlines()
        b[4] = b[4][:49] + ' 1.000 ' + b[4][56:]
        b[3] = '22' + b[3][2:]
        self.assertEqual(parse_ndk("\n".join(b))[0][5], round(2 / 3 * (22 - 16.1), 1))

    def test_faulty_event_skipped(self):
        b = blocks(sample())
        text = b['C201002270634A'].replace('CENTROID:', 'CENTROID: x') + "\n" + \
            b['S201002270801A'] + "\nextra line"
        with self.assertWarns(RuntimeWarning):
            events = parse_ndk(text)
        self.assertEqual([e[0] for e in events], ['S201002270801A'])


class TestNdkSources(unittest.TestCase):

    def test_monthly(self):
        src = ndk_sources(datetime(2020, 1, 15), datetime(2020, 3, 1))
        self.assertEqual([s[0] for s in src], [
            f"{HOST}/NEW_MONTHLY/2020/jan20.ndk",
            f"{HOST}/NEW_MONTHLY/2020/feb20.ndk",
            f"{HOST}/NEW_MONTHLY/2020/mar20.ndk",
        ])
        self.assertEqual(src[0][1:], (datetime(2020, 1, 1, tzinfo=timezone.utc),
                                      datetime(2020, 2, 1, tzinfo=timezone.utc)))
        self.assertEqual(src[2][1], datetime(2020, 3, 1, tzinfo=timezone.utc))

    def test_full_before_2005(self):
        src = ndk_sources(datetime(2000, 1, 1), datetime(2026, 2, 3), full_url=FULL)
        self.assertEqual(src[0], (FULL, None, datetime(2026, 1, 1, tzinfo=timezone.utc)))
        self.assertEqual([s[0] for s in src[1:]], [
            f"{HOST}/NEW_MONTHLY/2026/jan26.ndk",
            f"{HOST}/NEW_MONTHLY/2026/feb26.ndk",
        ])
        src = ndk_sources(datetime(1990, 1, 1), datetime(1991, 1, 1), full_url=FULL)
        self.assertEqual([s[0] for s in src], [FULL])

    def test_full_for_long_windows(self):
        src = ndk_sources(datetime(2010, 1, 1), datetime(2015, 1, 1), full_url=FULL)
        self.assertEqual([s[0] for s in src], [FULL])
        src = ndk_sources(datetime(2010, 1, 1), datetime(2012, 12, 31), full_url=FULL)
        self.assertEqual(len(src), 36)
        self.assertNotIn(FULL, [s[0] for s in src])

    def test_full_url_from_page(self):
        page = '<a href="x/jan76_dec24.ndk.gz">a</a> <a href="x/jan76_dec25.ndk.gz">b</a>'
        with mock.patch.object(gcmt, '_get', return_value=page):
            src = ndk_sources(datetime(2000, 1, 1), datetime(2000, 2, 1))
        self.assertEqual(src[0][0], FULL)


class TestGcmtSearch(unittest.TestCase):

    def setUp(self):
        self.b = blocks(sample())
        self.files = {
            FULL: self.b['M010176A'] + "\n" + self.b['C201002270634A'],
            f"{HOST}/NEW_MONTHLY/2010/feb10.ndk": self.b['C201002270634A'],
            f"{HOST}/NEW_MONTHLY/2026/jan26.ndk": self.b['S201002270801A'],
            f"{HOST}/NEW_QUICK/qcmt.ndk": self.b['C202611301336A'],
        }

    def get(self, url):
        if url not in self.files:
            raise HTTPError(url, 404, 'Not Found', None, None)
        return self.files[url]

    def test_sources_do_not_overlap_and_quick_fallback(self):
        with mock.patch.object(gcmt, '_get', side_effect=self.get) as m:
            events = gcmt_search(datetime(1975, 1, 1), datetime(2026, 12, 31), full_url=FULL)
        self.assertEqual([e[0] for e in events], ['M010176A', 'C201002270634A',
                                                  'C202611301336A'])
        urls = [c.args[0] for c in m.call_args_list]
        self.assertEqual(urls, [FULL, f"{HOST}/NEW_MONTHLY/2026/jan26.ndk",
                                f"{HOST}/NEW_MONTHLY/2026/feb26.ndk",
                                f"{HOST}/NEW_QUICK/qcmt.ndk"])

    def test_filters_inclusive(self):
        maule = parse_ndk(self.b['C201002270634A'])[0]
        t = datetime.fromtimestamp(maule[1] / 1000, tz=timezone.utc)
        with mock.patch.object(gcmt, '_get', side_effect=self.get):
            def names(**kw):
                return [e[0] for e in gcmt_search(t, t, full_url=FULL, **kw)]

            self.assertEqual(names(), ['C201002270634A'])
            self.assertEqual(names(min_magnitude=8.8, max_magnitude=8.8, min_latitude=-35.98,
                                   max_latitude=-35.98, min_longitude=-73.15,
                                   max_longitude=-73.15, min_depth=23.2, max_depth=23.2),
                             ['C201002270634A'])
            for kw in ({'min_magnitude': 8.9}, {'max_magnitude': 8.7}, {'max_depth': 23.1},
                       {'min_latitude': -35.9}, {'max_longitude': -73.2}):
                self.assertEqual(names(**kw), [], kw)

    def test_other_http_errors_raise(self):
        def get(url):
            raise HTTPError(url, 500, 'Server Error', None, None)

        with mock.patch.object(gcmt, '_get', side_effect=get):
            with self.assertRaises(HTTPError):
                gcmt_search(datetime(2020, 1, 1), datetime(2020, 1, 2))

    def test_query_gcmt_maule(self):
        tape_file = os.path.join(gcmt_dir(), 'vcr_search.yaml')
        with vcr.use_cassette(tape_file):
            events = _query_gcmt(start_time=datetime(2010, 2, 26),
                                 end_time=datetime(2010, 3, 2),
                                 min_magnitude=7)
        self.assertEqual(events, [
            ('C201002262031A', 1267216289700, 25.86, 128.61, 18.0, 7.0),
            ('C201002270634A', 1267252514500, -35.98, -73.15, 23.2, 8.8),
            ('S201002270801A', 1267257689800, -38.09, -75.41, 19.9, 7.4),
        ])

    def test_extra_params_deprecated(self):
        with mock.patch('csep.utils.readers.gcmt_search', return_value=[]):
            with self.assertWarns(DeprecationWarning):
                _query_gcmt(datetime(2010, 1, 1), datetime(2010, 2, 1),
                            extra_gcmt_params={'catalog': 'GCMT'})

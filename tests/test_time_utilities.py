import datetime
from unittest import TestCase
from csep.utils.time_utils import strptime_to_utc_datetime, datetime_to_utc_epoch, strptime_to_utc_epoch, \
    epoch_time_to_utc_datetime, decimal_year_to_utc_datetime, decimal_year, decimal_year_to_utc_epoch


class TestTimeUtilities(TestCase):

    def test_strptime_to_utc_datetime(self):
        timestring = '1984-04-24 21:15:18.760'
        # note, the microseconds. .760 = 760000 microseconds
        dt_test = datetime.datetime(1984,4,24,21,15,18,760000, tzinfo=datetime.timezone.utc)
        dt = strptime_to_utc_datetime(timestring)
        self.assertEqual(dt, dt_test)

    def test_datetime_to_utc_epoch(self):
        epoch = datetime.datetime(1970,1,1)
        test_time = datetime_to_utc_epoch(epoch)
        self.assertEqual(test_time, 0)

    def test_datetime_to_utc_epoch_one_year(self):
        epoch = datetime.datetime(1970,1,1,1,0,0,0)
        test_time = datetime_to_utc_epoch(epoch)
        self.assertEqual(test_time, 60*60*1000)

    def test_utc_epoch_time_from_strptime(self):
        timestring = '1970-1-1 0:0:0.0'
        test_time = strptime_to_utc_epoch(timestring)
        self.assertEqual(test_time, 0)

    def test_for_consistency_epoch_to_epoch(self):
        epoch = 709732845000.0
        test_epoch = datetime_to_utc_epoch(epoch_time_to_utc_datetime(epoch))
        self.assertEqual(epoch, test_epoch)

    def test_for_consistency_dt_to_dt(self):
        dt = datetime.datetime(1984,4,24,21,15,18,760000, tzinfo=datetime.timezone.utc)
        dt_test = epoch_time_to_utc_datetime(datetime_to_utc_epoch(dt))
        self.assertEqual(dt, dt_test)

    def test_decimal_year(self):
        year = 2015.7754538242
        dt = decimal_year_to_utc_datetime(year)
        test_year = decimal_year(dt)
        self.assertAlmostEqual(year, test_year)

    def test_decimal_year_epoch(self):
        year = 2015.7754538242
        epoch = decimal_year_to_utc_epoch(year)
        test_year = decimal_year(epoch_time_to_utc_datetime(epoch))
        self.assertAlmostEqual(year, test_year)

    def test_negative_epoch(self):
        year = 1969.12315213421321321
        epoch = decimal_year_to_utc_epoch(year)
        test_year = decimal_year(epoch_time_to_utc_datetime(epoch))
        self.assertAlmostEqual(year, test_year)


class TestIsoToUtcDatetime(TestCase):

    def test_formats(self):
        from csep.utils.time_utils import iso_to_utc_datetime
        dt = datetime.datetime
        cases = {
            '2023-02-02T13:02:43.493Z': dt(2023, 2, 2, 13, 2, 43, 493000),
            '2023-02-02T13:02:43Z': dt(2023, 2, 2, 13, 2, 43),
            '2023-02-02T13:02:43': dt(2023, 2, 2, 13, 2, 43),
            '2023-02-02 13:02:43.5': dt(2023, 2, 2, 13, 2, 43, 500000),
            '2023-02-02T13:02:43.1234567Z': dt(2023, 2, 2, 13, 2, 43, 123457),
            '2023-02-02T13:02:43.493+05:30': dt(2023, 2, 2, 7, 32, 43, 493000),
            '2023-02-02T01:02:43-0300': dt(2023, 2, 2, 4, 2, 43),
            '2023-12-31T23:59:59.9999999Z': dt(2024, 1, 1),
            '1960-01-01T00:00:00.001Z': dt(1960, 1, 1, 0, 0, 0, 1000),
        }
        for s, expected in cases.items():
            self.assertEqual(iso_to_utc_datetime(s), expected, s)
        with self.assertRaises(ValueError):
            iso_to_utc_datetime('2023/02/02 13:02')


class TestTimeOffsets(TestCase):

    def test_offset_string_converted(self):
        dt = strptime_to_utc_datetime('2020-01-01 12:00:00+02:00')
        self.assertEqual(datetime.datetime(2020, 1, 1, 10, tzinfo=datetime.timezone.utc), dt)

    def test_aware_datetime_epoch(self):
        utc = datetime.datetime(2020, 1, 1, 10, tzinfo=datetime.timezone.utc)
        plus2 = datetime.datetime(2020, 1, 1, 12, tzinfo=datetime.timezone(datetime.timedelta(hours=2)))
        self.assertEqual(datetime_to_utc_epoch(utc), datetime_to_utc_epoch(plus2))

    def test_create_utc_datetime(self):
        from csep.utils.time_utils import create_utc_datetime
        dt = create_utc_datetime(datetime.datetime(2020, 1, 1))
        self.assertEqual(datetime.timezone.utc, dt.tzinfo)

import datetime
import gzip
import math
import re
import warnings
from urllib import request
from urllib.error import HTTPError

HOST = "https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog"
FILES_PAGE = "https://www.globalcmt.org/CMTfiles.html"
TIMEOUT = 180
MONTHLY_START = datetime.datetime(2005, 1, 1, tzinfo=datetime.timezone.utc)
MAX_MONTHLY = 36
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]
EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)


def _millis(t):
    return (t - EPOCH) // datetime.timedelta(milliseconds=1)


def _utc(t):
    if t.tzinfo is None:
        return t.replace(tzinfo=datetime.timezone.utc)
    return t.astimezone(datetime.timezone.utc)


def _get(url):
    with request.urlopen(url, timeout=TIMEOUT) as fh:
        data = fh.read()
    if url.endswith(".gz"):
        data = gzip.decompress(data)
    return data.decode("ascii", errors="replace")


def _full_catalog_url():
    """ URL of the file with all events since 1976, as linked from globalcmt.org. """
    page = _get(FILES_PAGE)
    names = re.findall(r"jan76_dec(\d\d)\.ndk\.gz", page)
    if not names:
        raise IOError(f"No full GCMT catalog file found in {FILES_PAGE}")
    return f"{HOST}/jan76_dec{max(names)}.ndk.gz"


def _months(start, end):
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def parse_ndk(text):
    """
    Reads GCMT solutions from the text of an NDK file.

    The centroid time, latitude, longitude and depth are returned, with the moment magnitude
    ``Mw = 2/3 (log10(M0) - 16.1)`` (M0 in dyne-cm) rounded to 0.1 as published by the GCMT
    project. See https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/allorder.ndk_explained

    Args:
        text (str): content of an NDK file

    Returns:
        list of tuples ``(name, origin_time, latitude, longitude, depth, magnitude)``, with
        ``origin_time`` in UTC epoch milliseconds.
    """
    lines = [i for i in text.splitlines() if i.strip()]
    if len(lines) % 5:
        warnings.warn(f"Skipped last {len(lines) % 5} lines. Not a multiple of 5 lines.",
                      RuntimeWarning)
    events = []
    for i in range(0, len(lines) - len(lines) % 5, 5):
        l1, l2, l3, l4, l5 = lines[i:i + 5]
        try:
            date = datetime.datetime.strptime(l1[5:15].strip(), "%Y/%m/%d")
            hour, minute, sec = l1[16:26].split(":")
            cen = l3[9:58].split()
            time = (date.replace(tzinfo=datetime.timezone.utc)
                    + datetime.timedelta(hours=int(hour), minutes=int(minute),
                                         seconds=float(sec) + float(cen[0])))
            m0 = float(l5[49:56]) * 10 ** int(l4[:2])
            events.append((l2[:16].strip(),
                           _millis(time),
                           float(cen[2]),
                           float(cen[4]),
                           float(cen[6]),
                           round(2 / 3 * (math.log10(m0) - 16.1), 1)))
        except (ValueError, IndexError):
            warnings.warn(f"Could not parse event {i // 5 + 1} (faulty file?). Will be skipped.",
                          RuntimeWarning)
    return events


def ndk_sources(start_time, end_time, full_url=None):
    """
    GCMT NDK files covering a time window, each with the time span ``[lo, hi)`` taken from it.

    Monthly files are used since 2005. Before 2005, or for windows longer than
    ``MAX_MONTHLY`` months, the file with all events since 1976 (``full_url``, found in
    globalcmt.org if not given) is used up to its last year.

    Returns:
        list of tuples ``(url, lo, hi)``, ``lo``/``hi`` as UTC datetimes or None if unbounded
    """
    start, end = _utc(start_time), _utc(end_time)
    months = list(_months(max(start, MONTHLY_START), end)) if end >= MONTHLY_START else []
    sources = []
    if start < MONTHLY_START or len(months) > MAX_MONTHLY:
        full_url = full_url or _full_catalog_url()
        yy = int(re.search(r"jan76_dec(\d\d)", full_url).group(1))
        full_end = datetime.datetime(2001 + yy if yy < 76 else 1901 + yy, 1, 1,
                                     tzinfo=datetime.timezone.utc)
        sources.append((full_url, None, full_end))
        months = [(y, m) for y, m in months if (y, m) >= (full_end.year, 1)]
    for y, m in months:
        sources.append((f"{HOST}/NEW_MONTHLY/{y}/{MONTHS[m - 1]}{y % 100:02d}.ndk",
                        datetime.datetime(y, m, 1, tzinfo=datetime.timezone.utc),
                        datetime.datetime(y + m // 12, m % 12 + 1, 1,
                                          tzinfo=datetime.timezone.utc)))
    return sources


def gcmt_search(start_time, end_time, min_magnitude=None, max_magnitude=None,
                min_latitude=None, max_latitude=None, min_longitude=None,
                max_longitude=None, min_depth=None, max_depth=None, full_url=None):
    """
    Searches the GCMT catalog files for events within the given bounds (all inclusive).

    Monthly files not yet released are replaced by the Quick CMT file, from that month on.

    Returns:
        list of tuples ``(name, origin_time, latitude, longitude, depth, magnitude)``
    """
    start, end = _utc(start_time), _utc(end_time)
    t0, t1 = _millis(start), _millis(end)
    events = []
    for url, lo, hi in ndk_sources(start, end, full_url=full_url):
        try:
            text = _get(url)
        except HTTPError as e:
            if e.code != 404 or "NEW_MONTHLY" not in url:
                raise
            url, hi = f"{HOST}/NEW_QUICK/qcmt.ndk", None
            text = _get(url)
        lo = _millis(lo) if lo else -math.inf
        hi = _millis(hi) if hi else math.inf
        events.extend(e for e in parse_ndk(text) if lo <= e[1] < hi)
        if url.endswith("qcmt.ndk"):
            break
    bounds = [(1, t0, t1), (5, min_magnitude, max_magnitude), (2, min_latitude, max_latitude),
              (3, min_longitude, max_longitude), (4, min_depth, max_depth)]
    return [e for e in events
            if all((a is None or e[k] >= a) and (b is None or e[k] <= b) for k, a, b in bounds)]

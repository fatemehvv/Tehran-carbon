"""Daily and monthly mean concentrations per station from the AQCC hourly Excel files.

Run on your own PC (Python 3.10+, openpyxl):
    python air_means.py "C:/Users/user/Desktop/IUST/Datasets/Alayandeh"

Outputs (in a folder _air_means next to this script):
    air_daily.csv    station, jalali date, pollutant, unit, mean, valid hours
    air_monthly.csv  station, jalali year, month, pollutant, unit, mean, valid hours, month hours, coverage
    air_means_log.txt  files read and any problems
Raw files are only read, never changed. Negative values are dropped. Units are kept as in the files
(NO2/NO/NOx/O3/SO2 in ppb, CO in ppm, PM in ug/m3). A daily mean is written only with >= 18 valid hours.
"""
import csv
import math
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import date
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    raise SystemExit('Install first: python -m pip install openpyxl')

TRANS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩يك', '01234567890123456789یک')
KEEP = {'NO2', 'NO', 'NOX', 'CO', 'O3', 'SO2', 'PM10', 'PM2.5'}
MIN_DAILY_HOURS = 18


def clean(v):
    s = unicodedata.normalize('NFKC', str(v if v is not None else '')).translate(TRANS)
    return ' '.join(''.join(c for c in s if unicodedata.category(c) != 'Cf').split())


def year_start(jy):
    breaks = [-61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178]
    gy = jy + 621; leap_j = -14; jp = breaks[0]; jump = 0
    for jm in breaks[1:]:
        jump = jm - jp
        if jy < jm:
            break
        leap_j += (jump // 33) * 8 + (jump % 33) // 4; jp = jm
    n = jy - jp
    leap_j += (n // 33) * 8 + ((n % 33) + 3) // 4
    if jump % 33 == 4 and jump - n == 4:
        leap_j += 1
    leap_g = gy // 4 - ((gy // 100 + 1) * 3) // 4 - 150
    return date(gy, 3, 20 + leap_j - leap_g)


def month_days(y, m):
    if m < 7:
        return 31
    if m < 12:
        return 30
    return (year_start(y + 1) - year_start(y)).days - 336


def parse_date(d):
    m = re.fullmatch(r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})', clean(d))
    if not m:
        return None
    y, mo, day = map(int, m.groups())
    if not (1300 <= y <= 1500 and 1 <= mo <= 12 and 1 <= day <= month_days(y, mo)):
        return None
    return y, mo, day


def parse_hour(h):
    try:
        hv = float(clean(h))
    except ValueError:
        return None
    if not math.isfinite(hv) or not hv.is_integer() or not 0 <= hv <= 23:
        return None
    return int(hv)


def pollutant_header(v):
    m = re.fullmatch(r'(O3|CO|NO2|NOx|NO|SO2|PM\s*10|PM\s*2[.,]5)\s+(.+)', clean(v), re.I)
    if not m:
        return None
    return m[1].upper().replace(' ', '').replace(',', '.'), m[2].strip()


def main():
    if len(sys.argv) < 2:
        raise SystemExit('C:/Users/user/Desktop/IUST/Datasets/Alayandeh')
    src = Path(sys.argv[1])
    files = sorted(p for p in src.rglob('*.xlsx') if not p.name.startswith('~$'))
    if not files:
        raise SystemExit(f'No .xlsx files under {src}')
    out = Path(__file__).resolve().with_name('_air_means')
    out.mkdir(exist_ok=True)
    # the audit found no duplicate station-hours; within each file a repeated station-hour is still skipped
    day_acc = defaultdict(lambda: [0.0, 0])   # (station, y, m, d, pol, unit) -> [sum, n]
    log = []
    for i, path in enumerate(files, 1):
        print(f'[{i}/{len(files)}] {path.name}')
        rows = dup = bad = 0
        seen = set()
        try:
            wb = load_workbook(path, read_only=True, data_only=True)
        except Exception as exc:
            log.append(f'{path.name}: cannot open ({exc})'); continue
        for sheet in wb:
            it = sheet.iter_rows(values_only=True); head = None
            for rn, cells in enumerate(it, 1):
                labels = {clean(v): j for j, v in enumerate(cells) if v is not None}
                if all(x in labels for x in ('ایستگاه', 'تاریخ', 'ساعت')):
                    head = labels
                    pols = [(j, *ph) for j, v in enumerate(cells) if (ph := pollutant_header(v)) and ph[0] in KEEP]
                    break
                if rn >= 30:
                    break
            if head is None:
                continue
            si, di, hi = head['ایستگاه'], head['تاریخ'], head['ساعت']
            for cells in it:
                get = lambda j: cells[j] if j < len(cells) else None
                st = clean(get(si))
                if not st or st == 'ایستگاه':
                    continue
                dt = parse_date(get(di)); hr = parse_hour(get(hi))
                if dt is None or hr is None:
                    bad += 1; continue
                rows += 1
                key = (st, *dt, hr)
                if key in seen:
                    dup += 1; continue
                seen.add(key)
                for j, pol, unit in pols:
                    v = get(j)
                    try:
                        x = float(clean(v))
                    except ValueError:
                        continue
                    if not math.isfinite(x) or x < 0:
                        continue
                    a = day_acc[(st, *dt, pol, unit)]; a[0] += x; a[1] += 1
        wb.close()
        log.append(f'{path.name}: rows={rows} bad_time={bad} duplicate_values_skipped={dup}')

    mon_acc = defaultdict(lambda: [0.0, 0])
    with (out / 'air_daily.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['station', 'date_jalali', 'year', 'month', 'day', 'pollutant', 'unit', 'daily_mean', 'valid_hours'])
        for (st, y, m, d, pol, unit), (s, n) in sorted(day_acc.items()):
            ma = mon_acc[(st, y, m, pol, unit)]; ma[0] += s; ma[1] += n
            if n >= MIN_DAILY_HOURS:
                w.writerow([st, f'{y:04d}/{m:02d}/{d:02d}', y, m, d, pol, unit, round(s / n, 4), n])
    with (out / 'air_monthly.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['station', 'year', 'month', 'pollutant', 'unit', 'monthly_mean', 'valid_hours', 'month_hours', 'coverage'])
        for (st, y, m, pol, unit), (s, n) in sorted(mon_acc.items()):
            mh = month_days(y, m) * 24
            w.writerow([st, y, m, pol, unit, round(s / n, 4), n, mh, round(n / mh, 3)])
    (out / 'air_means_log.txt').write_text('\n'.join(log), encoding='utf-8')
    print(f'DONE. Send the folder: {out}')


if __name__ == '__main__':
    main()

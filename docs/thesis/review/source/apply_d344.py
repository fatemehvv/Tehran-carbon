"""d344: figure (2-1) redrawn, four text corrections after reading the papers in full, one new row in table (2-1).

    python3 docs/thesis/review/source/apply_d344.py <unpacked docx folder>

The main file gets everything; a file without chapter 2 (ch. 3-4, ch. 3-5) gets only the sentence of 4-3-2.
The figure is drawn from FIGURE_PANELS in v2_source/content_ch2.py with v2_source/make_figure.py and shot.js.
"""
import re
import shutil
import sys
from pathlib import Path

N, Z = "\u00a0", "\u200c"
HERE = Path(__file__).parent


def z(s):
    return s.replace("~", Z).replace("_", N)


CH4 = (z("در مقایسه~های مرورشده، شعاع دید دو گروه برابر نگه داشته نشده بود؛ در این پژوهش برابر شد."),
       z("در مقایسه~های مرورشده، اثر شعاع دید از اثر گراف جدا نشده بود؛ در این پژوهش جدا شد."))
CH2 = [
    # 2-3-3: OpenCarbon [24] is not a graph model
    (z("روشن نیست برتری گراف از یادگیری همسایگی است یا تنها از دیدن آن."),
     z("روشن نیست برتری این مدل~ها از شیوه یادگیری همسایگی است یا تنها از دیدن آن.")),
    # 2-3-5: the random forest of Schmidt and Ong sees the other stations
    (z("با این حال، در مقایسه~های مرورشده، همسایگی رقیب سنتی با میدان دید مدل گراف برابر نگه داشته نشده است."),
     z("با این حال، در بیشتر مقایسه~های مرورشده، رقیب سنتی همسایگی را به اندازه مدل گراف نمی~بیند. "
       "در کار اشمیت و اونگ، جنگل تصادفی میانگین وزن~دار ایستگاه~های دیگر را هم می~دید و دقت دو مدل تقریبا برابر شد_[۳۵].")),
    (z("با رقیب وقفه مکانی یا حلقه~ای با همان شعاع بسنجد یا شعاع هر دو را تغییر دهد."),
     z("با رقیب وقفه مکانی یا حلقه~ای با همان شعاع بسنجد و شعاع هر دو را تغییر دهد.")),
    # 2-4, second gap
    (z("در مقایسه~های مرورشده، شعاع دید رقیب با میدان دید مدل گراف برابر نگه داشته نشده است_[۲۳]، [۲۴]."),
     z("در مقایسه~های مرورشده، اثر شعاع دید از اثر ساختار مدل جدا نشده است_[۲۳]، [۲۴]، [۳۵].")),
    # 2-4, fifth gap
    (z("لیو و شو چنین مقایسه~ای را انجام دادند، ولی برای مسیریابی ناوگان_[۳۷]."),
     z("لیو و شو برای مسیریابی ناوگان_[۳۷] و پریشاد و همکاران برای قیمت~گذاری ازدحام_[۵۶] چنین مقایسه~ای را انجام دادند، "
       "ولی نه برای محدودیت ورود با هدف کربن.")),
]
ROW = [z(s) for s in (
    "چیو و همکاران، ۲۰۱۹ ", "[۵۲]",
    "دریافت پویای عوارض الکترونیکی با یادگیری تقویتی چندعاملی و شبکه گراف یال~محور",
    "همایش مشترک بین~المللی هوش مصنوعی", "تعیین عوارض پویای معابر سنگاپور",
    "گذردهی بیشتر ترافیک و آموزش سریع~تر", "هدف ترافیک، نه کربن")]
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")


def once(x, old, new):
    assert x.count(old) == 1, (x.count(old), old)
    return x.replace(old, new)


def table_row(x):
    """Copy the row of Jung et al. for Qiu et al. before it, then number the rows below again."""
    rows = [m for m in re.finditer(r"<w:tr[ >].*?</w:tr>", x, re.S) if z("جونگ و همکاران، ۲۰۲۵") in m.group()]
    assert len(rows) == 1
    at = rows[0].start()
    end = x.index("</w:tbl>", at)
    cells = iter(["۱۷"] + ROW)
    new = TEXT.sub(lambda m: m[1] + next(cells) + m[3], rows[0].group())
    assert next(cells, None) is None
    tail, k = x[at:end], 17
    def number(m):
        nonlocal k
        t = TEXT.search(m.group())
        assert t[2] == str(k).translate(FA), t[2]
        k += 1
        return m.group()[:t.start(2)] + str(k).translate(FA) + m.group()[t.end(2):]
    tail = re.sub(r"<w:tr[ >].*?</w:tr>", number, tail, flags=re.S)
    assert k == 26
    return x[:at] + new + tail + x[end:]


folder = Path(sys.argv[1])
path = folder / "word" / "document.xml"
x = once(path.read_text(encoding="utf-8"), *CH4)
if CH2[0][0] in x:
    for old, new in CH2:
        x = once(x, old, new)
    x = table_row(x)
    # figure (2-1): 2400 x 1874 before, 2400 x 1528 now
    assert x.count('cy="4497171"') == 2
    x = x.replace('cy="4497171"', f'cy="{round(5759450 * 1528 / 2400)}"')
    shutil.copyfile(HERE / "fig_2-1" / "fig_2-1.jpg", folder / "word" / "media" / "image8.jpeg")
path.write_text(x, encoding="utf-8")
print("applied d344")

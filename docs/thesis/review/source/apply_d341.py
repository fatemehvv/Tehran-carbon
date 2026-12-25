"""d341: the dashboard shows the restriction day by day, so 5-3 no. 5 says "برنامه روزانه" instead of "برنامه ماهانه".

    python3 docs/thesis/review/source/apply_d341.py <file.docx> [...]

One word in word/document.xml; every other part of the file is copied byte for byte, in the same order.
"""
import os
import sys
import zipfile

OLD, NEW = "نقشه مناطق و برنامه ماهانه محدودیت", "نقشه مناطق و برنامه روزانه محدودیت"

for path in sys.argv[1:]:
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as a, zipfile.ZipFile(tmp, "w") as b:
        for i in a.infolist():
            data = a.read(i)
            if i.filename == "word/document.xml":
                x = data.decode("utf-8")
                assert x.count(OLD) == 1, (path, x.count(OLD))
                data = x.replace(OLD, NEW).encode("utf-8")
            b.writestr(i, data, compress_type=i.compress_type)
    os.replace(tmp, path)
    print("applied", path)

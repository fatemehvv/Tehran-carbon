# -*- coding: utf-8 -*-
"""Two leftover sentences that still described the earlier RQ3 agent versions (found in a consistency sweep after step 12).

  python apply_consistency.py <unpacked thesis_v2_chapters_1-5.docx> <results dir>

<results dir> is docs/analysis/rq3_results; the exposure share of the return is read from its terms.csv. Run after
apply_ch5_abstracts.py; then tocfix_v2.py structure, the LibreOffice rendering and tocfix_v2.py pages (no caption or
heading changes, only page numbers can move).

  Chapter 4, 4-3-2  the GNN discussion said the exposure term is a small part of the simulator reward, so a too-local
                    response would hardly change the policy ranking. In the final design the exposure term is about a
                    third of the return and the agent's gain over its base rule comes mostly from it (4-2-10).
  Chapter 3, 3-4    the validation list named the travel-time weight and the discount factor as sensitivity analyses;
                    both were varied for the earlier agent versions (Appendix B), not for the final agent.
"""
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import body_elems, ptext  # noqa: E402
from build_rq12 import replace_text  # noqa: E402
from apply_rq34_ch4 import f  # noqa: E402

MARK = "این حساسیت آزموده نشده است"


def share(RES):
    """exposure part of the return, agent seeds and base rule, both transfers (percent, low and high)"""
    t = pd.read_csv(RES / "terms.csv")
    assert set(t.transfer) == {"1402to1403", "1403to1402"} and len(t) == 8
    assert ((t.co2 + t.travel_time + t.exposure - t.ret).abs() < 1e-6).all(), "the three terms add up to the return"
    s = 100 * t.exposure / t.ret
    lo, hi = int(s.min()), int(s.max()) + 1
    base = t[t.policy.str.startswith("hotkm")].set_index("transfer")
    rl = t[t.policy.str.startswith("rl_s")].groupby("transfer").mean(numeric_only=True)
    gain = rl.ret - base.ret
    assert ((rl.exposure - base.exposure) > 0.5 * gain).all(), "most of the agent's gain comes from the exposure term"
    return lo, hi


def main(D, RES):
    lo, hi = share(RES)
    assert (lo, hi) == (28, 34), (lo, hi)
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert MARK not in x, "already applied"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    new = {}

    def one(start):
        hits = [i for i in range(len(P)) if ptext(P[i]).startswith(start) and "TOC" not in P[i][:200]]
        assert len(hits) == 1, (start, len(hits))
        return hits[0]

    def edit(start, *pairs):
        k = one(start)
        p = new.get(k, P[k])
        for old, rep in pairs:
            p = replace_text(p, old, rep)
        new[k] = re.sub(r"<w:t>((?:\s[^<]*)|(?:[^<]*\s))</w:t>", r'<w:t xml:space="preserve">\1</w:t>', p)

    # ================================================================ chapter 4, GNN discussion (4-3-2)
    edit("در انتقال زمانی، شبکۀ گراف",
         ("چون جملۀ مواجهه بخش کوچکی از پاداش شبیه‌ساز است، احتمالاً اثر این موضوع بر رتبه‌بندی سیاست‌ها کوچک است؛ این احتمال "
          "آزموده نشده است.",
          f"این نکته برای پرسش سوم مهم است: جملۀ مواجهه حدود {f(lo, 0)} تا {f(hi, 0)} درصد بازدۀ عامل و قاعدۀ پایۀ آن است و "
          "برتری عامل بیشتر از همین جمله می‌آید (بخش ۴-۲-۱۰). اگر پاسخ واقعی به کاهش انتشار گسترده‌تر باشد، اندازۀ این برتری "
          "ممکن است تغییر کند؛ این حساسیت آزموده نشده است."))

    # ================================================================ chapter 3, validation list
    edit("تحلیل حساسیت: وزن زمان سفر در پاداش",
         # the bold label "تحلیل حساسیت:" is its own run; the replacement starts after it so the new text stays plain
         (" وزن زمان سفر در پاداش، ضریب تنزیل، تعداد لایه‌های گراف، شیوۀ تقسیم داده و شاخۀ آلودگی تغییر داده شدند.",
          " تعداد لایه‌های گراف، شیوۀ تقسیم داده و شاخۀ آلودگی تغییر داده شدند. وزن زمان سفر در پاداش و ضریب تنزیل "
          "در نسخه‌های پیشین عامل یادگیری تقویتی تغییر داده شدند (پیوست ب)."))

    # ================================================================ assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], new.get(k, P[k])]
        pos = e
    x = "".join(parts) + x[pos:]
    assert "بخش کوچکی از پاداش" not in x
    DOC.write_text(x, encoding="utf-8")
    print(f"consistency fixes: {len(new)} paragraphs")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

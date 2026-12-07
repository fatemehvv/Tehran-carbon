# Builds docs/thesis/reading_list_fa.md. Usage: python build_reading_list.py <paragraph dump of the main docx> <references_notes_v2.md> <out.md>
import re, json, sys
FA=str.maketrans("0123456789","۰۱۲۳۴۵۶۷۸۹")
EN=str.maketrans("۰۱۲۳۴۵۶۷۸۹","0123456789")
dump, notes_path, out = sys.argv[1:4]
L=open(dump,encoding="utf-8").read().splitlines()
refs={}; occ={}; sec="?"; mode="body"
for l in L:
    m=re.match(r"\[(\d+)\|([^|]*)\|fn\d+\] ?(.*)",l)
    if not m: continue
    _,st,t=m.groups()
    if st.startswith("TOC") or st=="TableofFigures": continue
    if st=="Heading1":
        mode = "refs" if t.strip()=="مراجع" else "body"
        sec = "پیوست" if t.strip()=="پیوست‌ها" else sec
        continue
    if mode=="refs":
        r=re.match(r"\[(\d+)\](.*)",t)
        if r: refs[int(r.group(1))]=r.group(2).strip()
        continue
    if st.startswith("Heading"):
        sec=t.split()[0].rstrip("-") if t and re.match(r"[۰-۹]",t) else " ".join(t.replace(":"," ").split()[:2])
        continue
    if not t: continue
    sents=re.split(r"(?<=[.؟])\s+",t)
    for s in sents:
        for c in re.finditer(r"\[([۰-۹]+)\]",s):
            n=int(c.group(1).translate(EN))
            occ.setdefault(n,[])
            snip=s.strip()
            if len(snip)>260: 
                k=c.start(); snip="…"+s[max(0,k-200):k+30].strip()+"…"
            if (sec,snip) not in occ[n]: occ[n].append((sec,snip))
# notes
why={}
cur=None
for l in open(notes_path,encoding="utf-8"):
    m=re.match(r"\*\*\[(\d+)\]\*\*",l)
    if m: cur=int(m.group(1)); continue
    m=re.match(r"- چرا: (.*)",l)
    if m and cur: why[cur]=m.group(1).strip()
C={12,26,28,34,37,41,48,49,54,58,65,78,81,87,93,129,130,133}
A={1,2,3,4,5,7,8,9,10,13,14,15,17,18,33,35,88,89,92,135,136,137,138,139,148,149,150,159,160,161,162,163,164,165,166,167,168,169,171,172,173,174,175,176,178,179,180}
def lvl(n): return "ج" if n in C else ("الف" if n in A else "ب")
def short(r):
    a=r.split(",")[0].split(" and ")[0].strip()
    y=re.findall(r"(19\d\d|20\d\d)",r)
    return f"{a}، {y[-1] if y else ''}".translate(FA)
rows=sorted(refs)
cnt={k:sum(1 for n in rows if lvl(n)==k) for k in ("ج","ب","الف")}
o=[]
o.append("# فهرست خواندن منابع پایان‌نامه\n")
o.append("این فهرست برای همه "+str(len(rows)).translate(FA)+" منبع نسخه اصلی (`thesis_v2_chapters_1-5.docx`) است و شماره‌ها همان شماره‌های آن فایل‌اند. هدفش این است که برای دفاع لازم نباشد همه مقاله‌ها را کامل بخوانی. هر منبع یکی از سه سطح را دارد:\n")
o.append(f"- **سطح ج: درست بخوان** ({str(cnt['ج']).translate(FA)} منبع). استدلال اصلی پایان‌نامه روی این‌هاست و داور به احتمال زیاد درباره‌شان می‌پرسد. چکیده، روش، نتایج و محدودیت‌ها را بخوان. حدود یک تا دو ساعت برای هر کدام.")
o.append(f"- **سطح ب: چکیده و همان ادعا** ({str(cnt['ب']).translate(FA)} منبع). فقط باید بدانی مقاله چه کرده و آن جمله‌ای که پایان‌نامه به آن تکیه دارد در مقاله هست. چکیده را بخوان و جای همان عدد یا ادعا را در مقاله پیدا کن. اگر منبع در جدول مرور ادبیات (۲-۴) آمده، روش، داده و یافته اصلی را هم بدان. حدود ۱۵ دقیقه برای هر کدام.")
o.append(f"- **سطح الف: فقط بدان چیست** ({str(cnt['الف']).translate(FA)} منبع). کتاب‌ها، راهنماها، الگوریتم‌ها و روش‌های کلاسیک، و مرورهای زمینه‌ای فصل ۲. کافی است بدانی روش یا مفهوم چیست و چرا ارجاع گرفته؛ لازم نیست مقاله را باز کنی. چند دقیقه برای هر کدام.\n")
o.append("زیر هر منبع جمله‌های پایان‌نامه که به آن تکیه دارند آمده است (حداکثر سه جمله)؛ «چرا» از `docs/thesis/references_notes_v2.md` است. سطح‌ها پیشنهاد من‌اند و می‌توانی جابه‌جا کنی. اگر متن پایان‌نامه تغییر کند، جمله‌ها و شماره‌ها باید دوباره ساخته شوند.\n")
for k,title in (("ج","سطح ج: درست بخوان"),("ب","سطح ب: چکیده و همان ادعا"),("الف","سطح الف: فقط بدان چیست")):
    o.append(f"\n## {title}\n")
    for n in rows:
        if lvl(n)!=k: continue
        secs=[]
        for s,_ in occ.get(n,[]):
            if s not in secs: secs.append(s)
        tbl=" — در جدول مرور ادبیات" if any(s.startswith("۲-۴") for s in secs) else ""
        o.append(f"**[{str(n).translate(FA)}]** {short(refs[n])}{tbl}  ")
        o.append(f"{refs[n]}  ")
        o.append(f"کجا: {'، '.join(secs) if secs else '—'}  ")
        if n in why: o.append(f"چرا: {why[n]}  ")
        sn=[x for x in occ.get(n,[]) if not x[0].startswith("۲-۴")][:3]
        for s,t in sn:
            o.append(f"> ({s}) {t}  ")
        o.append("")
open(out,"w",encoding="utf-8").write("\n".join(o)+"\n")
print(cnt, len(rows), sum(1 for n in rows if n not in occ))

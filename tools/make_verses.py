"""Makes verses.txt from the World English Bible, British Edition (public domain, https://ebible.org).
Run: python3 tools/make_verses.py eng-gb-webbe.usfx.xml
Each line is: reference|words|c   (c: only in Catholic Bibles)"""
import html, re, sys
from pathlib import Path

BOOKS = dict(x.split("=") for x in """GEN=Genesis EXO=Exodus NUM=Numbers DEU=Deuteronomy JOS=Joshua 1SA=1_Samuel 2CH=2_Chronicles NEH=Nehemiah JOB=Job PSA=Psalm PRO=Proverbs
ECC=Ecclesiastes SNG=Song_of_Songs ISA=Isaiah JER=Jeremiah LAM=Lamentations EZK=Ezekiel MIC=Micah NAM=Nahum HAB=Habakkuk ZEP=Zephaniah TOB=Tobit WIS=Wisdom SIR=Sirach
BAR=Baruch MAT=Matthew MRK=Mark LUK=Luke JHN=John ACT=Acts ROM=Romans 1CO=1_Corinthians 2CO=2_Corinthians GAL=Galatians EPH=Ephesians PHP=Philippians COL=Colossians
1TH=1_Thessalonians 2TH=2_Thessalonians 1TI=1_Timothy 2TI=2_Timothy TIT=Titus HEB=Hebrews JAS=James 1PE=1_Peter 1JN=1_John REV=Revelation""".split())
PICKS = """GEN 1:1 GEN 1:27 GEN 28:15 EXO 14:14 EXO 15:2 NUM 6:24-26 DEU 6:5 DEU 31:6 DEU 31:8 JOS 1:9 1SA 16:7 2CH 7:14 NEH 8:10
PSA 8:3-4 PSA 9:1 PSA 16:8 PSA 16:11 PSA 18:2 PSA 19:1 PSA 19:14 PSA 23:1-3 PSA 23:4 PSA 23:6 PSA 25:4-5 PSA 27:1 PSA 27:14 PSA 28:7 PSA 30:5 PSA 31:24 PSA 32:8 PSA 33:4 PSA 34:8 PSA 34:18 PSA 37:4 PSA 37:5
PSA 40:1-2 PSA 42:1 PSA 46:1 PSA 46:10 PSA 51:10 PSA 55:22 PSA 56:3 PSA 62:1-2 PSA 63:1 PSA 73:26 PSA 84:11 PSA 86:5 PSA 90:12 PSA 91:1-2 PSA 91:11 PSA 94:19 PSA 95:1 PSA 100:1-2 PSA 100:4-5 PSA 103:1-2 PSA 103:8
PSA 103:12 PSA 106:1 PSA 107:1 PSA 111:10 PSA 118:14 PSA 118:24 PSA 119:11 PSA 119:105 PSA 119:114 PSA 121:1-2 PSA 121:7-8 PSA 126:5 PSA 127:1 PSA 133:1 PSA 136:1 PSA 138:3 PSA 139:14 PSA 139:23-24 PSA 143:8 PSA 145:9 PSA 145:18 PSA 147:3 PSA 150:6
PRO 3:3-4 PRO 3:5-6 PRO 4:23 PRO 10:12 PRO 12:25 PRO 15:1 PRO 16:3 PRO 16:9 PRO 16:24 PRO 17:17 PRO 17:22 PRO 18:10 PRO 19:21 PRO 22:1 PRO 27:17 PRO 31:25 ECC 3:1 ECC 4:9-10
ISA 9:6 ISA 12:2 ISA 26:3 ISA 30:21 ISA 40:8 ISA 40:29 ISA 40:31 ISA 41:10 ISA 41:13 ISA 43:1 ISA 43:2 ISA 43:19 ISA 49:15-16 ISA 53:5 ISA 54:10 ISA 55:8-9 ISA 58:11 ISA 60:1 JER 17:7 JER 29:11 JER 31:3 JER 33:3 LAM 3:22-23 LAM 3:25 EZK 36:26 MIC 6:8 NAM 1:7 HAB 3:19 ZEP 3:17
TOB 4:7 TOB 12:8 WIS 3:1 WIS 6:12 WIS 11:24 SIR 1:1 SIR 2:6 SIR 6:14 SIR 6:16 SIR 11:27 SIR 30:22 BAR 3:34
MAT 4:4 MAT 5:3 MAT 5:4 MAT 5:6 MAT 5:7 MAT 5:8 MAT 5:9 MAT 5:14-16 MAT 5:44 MAT 6:14 MAT 6:20-21 MAT 6:26 MAT 6:33 MAT 6:34 MAT 7:7 MAT 7:12 MAT 11:28 MAT 11:29 MAT 16:18 MAT 17:20 MAT 18:20 MAT 19:14 MAT 19:26 MAT 22:37-39 MAT 28:20
MRK 9:23 MRK 10:45 MRK 11:24 MRK 12:30 LUK 1:28 LUK 1:37 LUK 1:38 LUK 1:46-47 LUK 2:10-11 LUK 2:14 LUK 6:31 LUK 6:36 LUK 6:37 LUK 11:9 LUK 11:28 LUK 12:7 LUK 15:7 LUK 18:27 LUK 22:19
JHN 1:5 JHN 1:14 JHN 3:16 JHN 3:17 JHN 4:14 JHN 6:35 JHN 6:51 JHN 8:12 JHN 8:32 JHN 10:10 JHN 10:11 JHN 11:25-26 JHN 13:34 JHN 14:1 JHN 14:6 JHN 14:27 JHN 15:5 JHN 15:9 JHN 15:12-13 JHN 16:33 JHN 20:29
ACT 1:8 ACT 20:35 ROM 5:3-5 ROM 5:8 ROM 8:1 ROM 8:18 ROM 8:28 ROM 8:31 ROM 8:37-39 ROM 10:9 ROM 12:2 ROM 12:9-10 ROM 12:12 ROM 12:15 ROM 12:21 ROM 15:13 1CO 2:9 1CO 10:13 1CO 10:31 1CO 13:4-5 1CO 13:7-8 1CO 13:13 1CO 15:57 1CO 16:13-14
2CO 4:18 2CO 5:7 2CO 5:17 2CO 9:7 2CO 12:9 GAL 2:20 GAL 5:22-23 GAL 6:2 GAL 6:9 EPH 2:8 EPH 2:10 EPH 3:20 EPH 4:2 EPH 4:32 EPH 6:10 PHP 1:6 PHP 2:3-4 PHP 4:4 PHP 4:6-7 PHP 4:8 PHP 4:13 PHP 4:19 COL 3:12 COL 3:13 COL 3:14 COL 3:23
1TH 5:11 1TH 5:16-18 2TH 3:3 1TI 4:12 2TI 1:7 2TI 3:16 2TI 4:7 TIT 3:5 HEB 4:16 HEB 10:24 HEB 11:1 HEB 12:1 HEB 13:2 HEB 13:5 HEB 13:8 JAS 1:2-3 JAS 1:5 JAS 1:17 JAS 1:19 JAS 4:8 1PE 3:4 1PE 4:8 1PE 4:10 1PE 5:7
1JN 1:9 1JN 3:1 1JN 3:18 1JN 4:7 1JN 4:8 1JN 4:12 1JN 4:19 1JN 5:14 REV 3:20 REV 21:4 REV 21:5 REV 22:13"""
SPELL = {a: b for a, b in (x.split("=") for x in """favour=favor favoured=favored labour=labor labouring=laboring honour=honor marvellous=marvelous neighbour=neighbor Counsellor=Counselor
Saviour=Savior defence=defense towards=toward amongst=among fulfil=fulfill burnt=burned grey=gray""".split())}     # as in the American edition
US = re.compile(r"\b(?:" + "|".join(SPELL) + r")\b")
ONLY = {"TOB", "WIS", "SIR", "BAR"}


def verses(text):
    out = {}
    for book in re.finditer(r'<book id="(\w+)".*?</book>', text, re.S):
        chapter = 0
        body = re.sub(r"<(f|x)\b[^>]*>.*?</\1>|<[sd]\b[^>]*>.*?</[sd]>", "", book[0], flags=re.S)
        for m in re.finditer(r'<c id="(\d+)"|<v id="(\d+)"[^>]*/>(.*?)<ve\s*/>', body, re.S):
            if m[1]:
                chapter = int(m[1])
            else:
                words = " ".join(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</?(?:p|q|b|c)\b[^>]*>", " ", m[3]))).split())
                out[book[1], chapter, int(m[2])] = re.sub(r"\s+([,.;:?!’”])", r"\1", words)
    return out


if __name__ == "__main__":
    all_of, lines, p = verses(Path(sys.argv[1]).read_text()), [], PICKS.split()
    for book, where in zip(p[::2], p[1::2]):
        ch, v = where.split(":")
        a, _, b = v.partition("-")
        said = " ".join(all_of[book, int(ch), n] for n in range(int(a), int(b or a) + 1))
        if book == "HAB":
            said = said.split(" For the music director")[0]
        said = re.sub(r"([“‘])\s+", r"\1", said).replace("of The LORD", "of the LORD").strip(" ,;:—")
        # a verse can start or stop while someone is still talking: finish the quote marks
        for a, b, end in (("‘", "’", r"(?<=[.,!?;])’"), ("“", "”", "”")):
            marks = re.findall(f"{a}|{end}", said)
            said = (a if marks and marks[0] == b else "") + said
            marks = re.findall(f"{a}|{end}", said)
            tail = b if marks and marks[-1] == a else ""
            said += tail
            if said[0] == a and said[-1] == b and re.findall(f"{a}|{end}", said) in ([a, b], [a]):
                said = said[1:-1]
        said = US.sub(lambda m: SPELL[m[0]], said).strip(" ,;:—")
        if len(said) > 250:                              # too long for a widget
            continue
        said = re.sub(r"[a-z]", lambda m: m[0].upper(), said, count=1) if not re.match(r"[“‘]?[A-Z]", said) else said
        if not re.search(r"[.!?][’”]*$", said):
            said = re.sub(r"[,;:]?([’”]*)$", r".\1", said, count=1)
        lines.append(f"{BOOKS[book].replace('_', ' ')} {where}|{said}" + ("|c" if book in ONLY else "|"))
    (Path(__file__).resolve().parent.parent / "verses.txt").write_text("\n".join(lines) + "\n")
    print(len(lines), "verses, longest", max(len(x) for x in lines))

"""Build app/bsb/*.json from the official Berean Standard Bible text file.

  python3 build_bsb.py <bsb.txt> <repo>

Get bsb.txt from https://bereanbible.com/bsb.txt (linked from https://berean.bible/downloads.htm). The BSB has been in the
public domain since April 30, 2023 (https://berean.bible/terms.htm), so it needs no license or key.
Each line is "Genesis 1:1<tab>text". Each book becomes one file: a list of chapters, each a list of verses. A verse the BSB
leaves out of its main text is an empty string. After a rebuild, raise BIBLE in app/sw.js so phones fetch the new text.
"""
import json, os, re, sys

BOOKS = '''Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth 1_Samuel 2_Samuel 1_Kings 2_Kings 1_Chronicles
2_Chronicles Ezra Nehemiah Esther Job Psalms Proverbs Ecclesiastes Song_of_Solomon Isaiah Jeremiah Lamentations Ezekiel
Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai Zechariah Malachi Matthew Mark Luke John Acts
Romans 1_Corinthians 2_Corinthians Galatians Ephesians Philippians Colossians 1_Thessalonians 2_Thessalonians 1_Timothy
2_Timothy Titus Philemon Hebrews James 1_Peter 2_Peter 1_John 2_John 3_John Jude Revelation'''.replace('_', '\0').split()
BOOKS = [b.replace('\0', ' ') for b in BOOKS]
ALIAS = {'Psalm': 'Psalms', 'Song of Songs': 'Song of Solomon'}

src, repo = sys.argv[1:3]
bible = {b: [] for b in BOOKS}
for ln in open(src, encoding='utf-8-sig'):
    m = re.match(r'^((?:[123] )?[A-Z][A-Za-z ]+?) (\d+):(\d+)\t(.*)$', ln.rstrip('\r\n'))
    if not m:
        continue
    book, c, v = ALIAS.get(m.group(1), m.group(1)), int(m.group(2)), int(m.group(3))
    chs = bible[book]
    if c == len(chs) + 1:
        chs.append([])
    if c != len(chs) or v != len(chs[-1]) + 1:
        sys.exit('Out of order: ' + ln[:60])
    chs[-1].append(re.sub(r'\s+', ' ', m.group(4)).strip())

chapters = sum(len(c) for c in bible.values())
if chapters != 1189:
    sys.exit('Expected 1189 chapters, found %d' % chapters)
out = os.path.join(repo, 'app', 'bsb')
os.makedirs(out, exist_ok=True)
for b, chs in bible.items():
    with open(os.path.join(out, b.lower().replace(' ', '-') + '.json'), 'w', encoding='utf-8') as f:
        json.dump(chs, f, ensure_ascii=False, separators=(',', ':'))
print('%d books, %d chapters, %d verses' % (len(bible), chapters, sum(len(c) for b in bible.values() for c in b)))
print('Left out of the main text:', ', '.join('%s %d:%d' % (b, i + 1, j + 1) for b, chs in bible.items() for i, c in enumerate(chs) for j, t in enumerate(c) if not t))

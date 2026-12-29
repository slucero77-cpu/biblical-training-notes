#!/usr/bin/env python3
"""Build the phone app data (app/data.js) from the course folders in the repo.
Usage: python3 -I build_app.py <repo>"""
import sys, os, re, json, html, urllib.parse

repo = sys.argv[1]

def inline(s):
    s = html.escape(s, quote=False)
    s = s.replace('\\[', '&#91;').replace('\\]', '&#93;').replace('\\*', '&#42;').replace('\\_', '_')
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',
               lambda m: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (m.group(2).replace('"', '%22'), m.group(1)), s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'\1', s)  # drop relative links
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', s)
    s = re.sub(r'(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])', r'<i>\1</i>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    return s

LI = re.compile(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$')

def md(text):
    out, para, stack = [], [], []  # stack: [indent, tag]
    def flush_para():
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>'); para.clear()
    def close_to(ind):
        while stack and stack[-1][0] > ind:
            out.append('</li></%s>' % stack.pop()[1])
    tbl = []
    def flush_tbl():
        if tbl:
            rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in tbl]
            rows = [r for r in rows if not all(set(c) <= set('-: ') for c in r)]
            h = '<div class="tw"><table><thead><tr>' + ''.join('<th>%s</th>' % inline(c) for c in rows[0]) + '</tr></thead><tbody>'
            h += ''.join('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in r) + '</tr>' for r in rows[1:])
            out.append(h + '</tbody></table></div>'); tbl.clear()
    for raw in text.split('\n'):
        line = raw.rstrip()
        if line.startswith('|'):
            flush_para(); close_to(-1); tbl.append(line); continue
        flush_tbl()
        m = LI.match(line)
        if m:
            flush_para()
            ind = len(m.group(1).replace('\t', '    '))
            tag = 'ol' if m.group(2)[0].isdigit() else 'ul'
            close_to(ind)
            if stack and stack[-1][0] == ind:
                if stack[-1][1] != tag:
                    out.append('</li></%s>' % stack.pop()[1])
                    out.append('<%s>' % tag); stack.append([ind, tag])
                else:
                    out.append('</li>')
            else:
                start = ''
                if tag == 'ol' and m.group(2)[:-1] != '1':
                    start = ' start="%s"' % m.group(2)[:-1]
                out.append('<%s%s>' % (tag, start)); stack.append([ind, tag])
            out.append('<li>' + inline(m.group(3)))
            continue
        if not line.strip():
            flush_para(); continue
        if stack and raw.startswith(' '):
            out.append(' ' + inline(line.strip())); continue
        close_to(-1)
        h = re.match(r'^(#{1,6})\s+(.*)$', line)
        if h:
            flush_para(); lv = min(len(h.group(1)) + 1, 6)
            out.append('<h%d>%s</h%d>' % (lv, inline(h.group(2)), lv)); continue
        if line.strip() == '---':
            flush_para(); continue
        para.append(line.strip())
    flush_tbl(); flush_para(); close_to(-1)
    return ''.join(out)

def plain(h):
    t = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()

def bg_link(ref):
    return 'https://www.biblegateway.com/passage/?search=%s&version=ESV' % urllib.parse.quote(ref.replace('–', '-').replace('—', '-'))

def parse_lesson(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    title, url, big, secs, cur = '', '', '', [], None
    for ln in lines:
        if 'Course home' in ln and ln.startswith('['):
            continue
        m = re.match(r'^# Lesson \d+:\s*(.*)$', ln)
        if m: title = m.group(1).strip(); continue
        m = re.match(r'^\[Lesson page(?: and transcript)?\]\((.*)\)$', ln.strip())
        if m and not url: url = m.group(1); continue
        m = re.match(r'^\*\*Big idea:\*\*\s*(.*)$', ln)
        if m and not big: big = m.group(1); continue
        m = re.match(r'^## (.*)$', ln)
        if m:
            cur = [m.group(1).strip(), []]; secs.append(cur); continue
        if cur is not None: cur[1].append(ln)
    out = []
    for name, body in secs:
        txt = '\n'.join(body).strip()
        txt = re.sub(r'\n---\s*$', '', txt).strip()
        if name.lower().startswith('scripture'):
            refs = [r.strip() for r in re.split(r'\s+·\s+|\n', txt) if r.strip()]
            h = '<p class="refs">' + ''.join(
                '<a href="%s" target="_blank" rel="noopener">%s</a>' % (bg_link(r), inline(r)) for r in refs) + '</p>'
        else:
            h = md(txt)
        out.append({'t': name, 'h': h})
    return {'title': title, 'url': url, 'big': inline(big), 'secs': out}

def parse_course(folder):
    d = os.path.join(repo, folder)
    readme = open(os.path.join(d, 'README.md'), encoding='utf-8').read().split('\n')
    title = readme[0].lstrip('# ').replace(' — Study Guide', '').strip()
    byline = readme[2].strip()
    teacher = byline.split('·')[0].strip()
    code = re.search(r'\((\w+)\)', byline).group(1)
    intro = ''
    for ln in readme[3:]:
        if ln.strip() and not ln.startswith('-') and not ln.startswith('#'):
            intro = ln.strip(); break
    dl = []
    for ln in readme:
        if ln.startswith('- Course downloads'):
            dl = [[t, u] for t, u in re.findall(r'\[([^\]]+)\]\((https?://[^)]+)\)', ln)]
    units, cur, lessons = [], None, []
    for ln in readme:
        m = re.match(r'^## (.*)$', ln)
        if m: cur = {'name': m.group(1).strip(), 'ls': []}; units.append(cur); continue
        m = re.match(r'^(\d+)\. \[(.*?)\]\((lessons/[^)]+)\)\s*—\s*(.*)$', ln)
        if m:
            n = int(m.group(1))
            les = parse_lesson(os.path.join(d, m.group(3)))
            les['n'] = n; les['one'] = inline(m.group(4))
            if not les['title']: les['title'] = m.group(2)
            lessons.append(les)
            if cur is not None: cur['ls'].append(n)
    gl = []
    for ln in open(os.path.join(d, 'glossary.md'), encoding='utf-8'):
        m = re.match(r'^[-*] \*\*(.+?):?\*\*:?\s*(.*?)\s*\\?\[([\d,\s–-]+)\\?\]\s*$', ln.strip())
        if m:
            nums = [int(x) for x in re.findall(r'\d+', m.group(3))]
            gl.append([inline(m.group(1).rstrip(':')), inline(m.group(2)), nums])
    lessons.sort(key=lambda l: l['n'])
    return {'id': code.lower(), 'folder': folder, 'title': title, 'teacher': teacher,
            'intro': inline(intro), 'dl': dl, 'units': units, 'lessons': lessons, 'gloss': gl}

root = open(os.path.join(repo, 'README.md'), encoding='utf-8').read()
cats, cat = {}, 'core'
for ln in root.split('\n'):
    m = re.match(r'^#{2,3} (.*)$', ln)
    if m:
        h = m.group(1).lower()
        if 'elective' in h: cat = 'elective'
        elif 'core' in h: cat = 'core'
        continue
    for f in re.findall(r'\]\(([\w-]+)/README\.md\)', ln): cats.setdefault(f, cat)
folders = re.findall(r'\]\(([\w-]+)/README\.md\)', root)
courses = [parse_course(f) for f in folders]
for c in courses: c['cat'] = cats.get(c['folder'], 'core')
for c in courses:
    print(c['id'], c['cat'], len(c['lessons']), 'lessons', len(c['gloss']), 'terms', len(c['units']), 'units',
          sum(1 for l in c['lessons'] if not l['big']), 'missing big idea')
os.makedirs(os.path.join(repo, 'app'), exist_ok=True)
with open(os.path.join(repo, 'app', 'data.js'), 'w', encoding='utf-8') as f:
    f.write('window.COURSES=' + json.dumps(courses, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('data.js bytes', os.path.getsize(os.path.join(repo, 'app', 'data.js')))

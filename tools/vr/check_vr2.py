#!/usr/bin/env python3
"""Rules check for one G4 SOCIAL STUDIES VR v2 week (Field Files / Desk Day v2). Must print 0 FAIL.
  python3 check_vr2.py weeks/20/week.json [built.html]
Ported from the G3 SS check_vr2.py with Grade 4 numbers. Lesson text (answer-key sources, leak check) comes from the
lesson pages (ss-4-UU?LL-*.html, Quick Self-Check = panel-check) and the unit quiz page (ss-4-assessment-uUU.html:
questions AND answer choices). Porter, 3 Dec 2026: builds are models, not labels; the no-headset path is real work
(Grade 4 minimums); 4 choices + Recheck; Copy stays locked; keys are checked against the lesson. G4 is text only:
a voice line or audio file FAILS.
"""
import csv, glob, html, json, os, re, sys

KIT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(KIT, '..', '..'))
sys.path.insert(0, KIT)
from build_vr2 import COPY_LABEL, MIN

fails, warns, info = [], [], []
F = fails.append
Wn = warns.append

wp = sys.argv[1]
wdir = os.path.dirname(os.path.abspath(wp))
W = json.load(open(wp, encoding='utf-8'))
cred = json.load(open(os.path.join(wdir, 'credits.json'), encoding='utf-8'))
rows = list(csv.DictReader(open(os.path.join(KIT, 'vr-assets.csv'), encoding='utf-8')))
maps = {r['name'] for r in rows if r['type'] == 'Location'}
models = {r['name'] for r in rows if r['type'] != 'Location'}
BANNED_MODELS = re.compile(r'Tribal Mask|Barbarian|Celtic (Running|Standing|Walking)|Cowboy|Cowgirl', re.I)
# Text pieces: models whose only job is to show text (Porter, 3 Dec 2026). Real objects with text on them (maps, globes,
# monuments, a newspaper) do not count. The virtue books count: they are used for the word on the cover.
# G4 list for this vr-assets.csv: number and letter models, every math sign (Dollar Sign too), Percent/Radical/Prime/Pi symbols,
# "(Math Symbol)", "Label - ...", every Whiteboard (weather maps on whiteboards, Conjugation Chart). Not text: Relief Globe,
# California Map, Map Piece landmarks, Folded Newspaper, monuments, dollar bills, the textbook.
TEXT_PIECE = re.compile(r'^(Number |Numbered |Capital Letter|Lowercase Letter|Greek Letter|Spanish Numbers|Book - (Community|Courage|Excellence|Integrity|Joy)|Label - |Percent Symbol|Radical Symbol|Prime Symbol|Pi symbol)'
                        r'|Sign( \(|$)|Greater Than|Less Than|\(Math Symbol\)|Whiteboard', re.I)

STOP = set('the a an and or of to in on for is are was were be it its this that with from as at by you your they their them he she his her we our i my me '
           'what which who why how when where not but if so than then there these those one two each do does did can will has have had into out up very '
           'yes no all some any more most many much'.split())


def toks(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower().replace('’', "'")) if w not in STOP and len(w) > 2]


def stem(w):
    for suf in ('ies', 'es', 's', 'ing', 'ed'):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w


def stems(s):
    return {stem(w) for w in toks(s)}


def lesson_file(code):
    u, l = code.split('.')[1:]
    fs = glob.glob(os.path.join(REPO, 'ss-4-%s[._-]%s-*.html' % (u, l)))
    return fs


def lesson_txt(code):
    fs = lesson_file(code)
    if not fs:
        return ''
    s = open(fs[0], encoding='utf-8').read()
    s = re.sub(r'(?s)<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', s)


def selfcheck_qs(code):
    """Quick Self-Check questions, their answer choices and their feedback lines (the 'Correct! ...' line restates the key)."""
    fs = lesson_file(code)
    if not fs:
        return []
    s = open(fs[0], encoding='utf-8').read()
    i = s.find('id="panel-check"')
    if i < 0:
        return []
    j = s.find('Your Score', i)
    t = html.unescape(re.sub(r'<[^>]+>', '\n', re.sub(r'(?s)<script.*?</script>|<style.*?</style>', '', s[i:j if j > i else i + 20000])))
    L = [x.strip() for x in t.split('\n') if x.strip()]
    return [re.sub(r'^\d\.\s*', '', x) for x in L if len(x.split()) >= 4 and not x.startswith('Not graded')]


def quiz_items(unit):
    """Unit quiz page: every question and answer choice (letters stripped)."""
    fs = glob.glob(os.path.join(REPO, 'ss-4-assessment-u%02d.html' % unit)) or glob.glob(os.path.join(REPO, 'ss-4-assessment-u%02d-capstone.html' % unit))
    if not fs:
        return None
    s = re.sub(r'(?s)<script.*?</script>|<style.*?</style>', '', open(fs[0], encoding='utf-8').read())
    L = [x.strip() for x in html.unescape(re.sub(r'<[^>]+>', '\n', s)).split('\n') if x.strip()]
    i = next((k for k, x in enumerate(L) if x.startswith('Section A')), 0)
    return [re.sub(r'^[A-D]\)\s*', '', x) for x in L[i:] if len(x.split()) >= 4]


# ---------------- lesson + map + build
if not re.match(r'^4\.\d\d\.\d\d$', W['lesson']): F('lesson code must look like 4.UU.LL')
if not W['canvasName'].startswith(W['lesson'] + ' VR · '): F('canvasName must be "<Lesson B code> VR · <Title>"')
if W.get('lessonA') and W['lessonA'] >= W['lesson']: F('lessonA must come before the VR lesson (VR goes with Lesson B)')
if W['map'] == 'The Everglades': F('map: The Everglades is not in the app')
if W['map'] not in maps: F('map not in vr-assets.csv: ' + W['map'])
if W['mapWord'].lower() not in W['map'].lower(): F('mapWord must be part of the map name')
pat = W.get('pattern', 'A')
if pat not in ('A', 'B'): F('pattern must be A (photo) or B (video)')
ms = [m for g in W['vr'].get('groups', []) for m in g['models']]
kinds = len(ms)
pieces = sum(m.get('count', 1) for m in ms)
text_pieces = sum(m.get('count', 1) for m in ms if TEXT_PIECE.search(m['name']))
if not 3 <= kinds <= 8: F('the build needs 3 to 8 kinds of models (has %d)' % kinds)
if pieces > 24: F('24 pieces or fewer (has %d)' % pieces)
elif pieces > 20: Wn('%d pieces: check the photo fits and the build stays near 15 minutes' % pieces)
if text_pieces > 3: F('text pieces are a label only: 3 at most (has %d)' % text_pieces)
if len(W['vr'].get('groups', [])) < 1: F('the build needs at least one model group')
for m in ms:
    if m['name'] not in models: F('model not in vr-assets.csv: ' + m['name'])
    if not m.get('word'): F('model without a search word: ' + m['name'])
    if not m.get('why'): F('model without a "why" (what it stands for in the model): ' + m['name'])
    if BANNED_MODELS.search(m['name']): F('costume/caricature model may not stand for a people: ' + m['name'])
t = json.dumps(W['vr']['steps'])
if '@MODELS@' not in t: F('step 1 must show the models (@MODELS@)')
if pat == 'B':
    if len(W['vr'].get('say', [])) != 2: F('Pattern B: exactly 2 sentences to say in the video')
    if W['vr'].get('seconds', 30) > 30: F('Pattern B: the video is 30 seconds or less')
    if 'Record video' not in t: F('Pattern B: a step must say Record video')
    if re.search(r'Take photo', t): F('Pattern B: one video only, no photo')
    if '@SAY@' not in t or '@TIMER@' not in t: F('Pattern B: Step 1 needs @SAY@ and the @TIMER@ practice')
else:
    if 'Take photo' not in t: F('Pattern A: a step must say Take photo')
    if re.search(r'Record video', t): F('Pattern A: one photo only, no video')
if re.search(r'(and|then) (upload|download) .*PDF', json.dumps(W['vr']), re.I): F('VR path turns in ONE thing (no PDF on the VR path)')
steps = W['vr']['steps']
if len(steps) != 5: F('VR path needs exactly 5 steps (has %d)' % len(steps))
if '@CANVAS@' not in t: F('a step must name the Canvas assignment (@CANVAS@)')
if not re.search(r'\d', W['vr']['full']): F('VR "Done when" needs a count students can check: ' + W['vr']['full'])
if not re.search(r'\d', W['studio']['full']): F('Desk Day "Done when" needs a count: ' + W['studio']['full'])

# G4 is text only (oao-audio-budget)
if 'voice' in W: F('G4 VR pages are text only: remove "voice"')
if os.path.isdir(os.path.join(wdir, 'audio')) and os.listdir(os.path.join(wdir, 'audio')): F('G4 VR pages are text only: audio files in weeks/%s/audio' % W['week'])
if 'clip' in json.dumps(W['vr']): F('G4 VR pages are text only: remove "clip" from steps')
for k in ('brief', 'desk'):
    if not W['opti'].get(k): F('Opti needs a "%s" line' % k)
if W.get('kit') != 2: F('v2 weeks need "kit": 2')

# ---------------- Desk Day v2
S = W['studio']; G = S['game']
for k in ('notes', 'evidence', 'reflect'):
    if not (S.get(k) or {}).get('lead') or not (S.get(k) or {}).get('starter'): F('Desk Day needs "%s" with lead and starter' % k)
if len(S['write']['frames']) != 2: F('Desk Day needs exactly 2 sentence frames')
LT = lesson_txt(W['lesson']) + ' ' + (lesson_txt(W['lessonA']) if W.get('lessonA') else '')
LTl = LT.lower().replace('’', "'")
CK = S.get('check', [])
if not 3 <= len(CK) <= 5: F('Field Check needs 3 to 5 questions (has %d)' % len(CK))
ids = [c.get('id') for c in CK]
if len(set(ids)) != len(ids): F('Field Check ids must be unique')
for c in CK:
    for k in ('id', 'q', 'choices', 'key', 'hint', 'sum', 'src'):
        if not c.get(k): F('check "%s" needs %s' % (c.get('q', '?'), k))
    ch = c.get('choices', [])
    if len(ch) != 4: F('check "%s" needs 4 choices (has %d)' % (c.get('q'), len(ch)))
    if len(set(ch)) != len(ch): F('check "%s": choices repeat' % c.get('q'))
    if c.get('key') not in ch: F('check "%s": key is not one of the choices' % c.get('q'))
    src = (c.get('src') or '').lower().replace('’', "'")
    if src and src not in LTl: F('check "%s": source line not found in the lesson text: %s' % (c.get('q'), c.get('src')))
    kt = stems(c.get('key', '')) - stems(c.get('q', ''))
    if kt and src and not (kt & stems(src)): Wn('check "%s": the key shares no word with its source line' % c.get('q'))

# game rules (v1 types) + v2: 4 choices for single-answer lists, no same-word giveaways
def need_(*ks):
    for k in ks:
        if k not in G: F('%s game needs "%s"' % (G['type'], k))
def pic(o, what):
    if not (o.get('img') or o.get('icon')): F('%s needs img or icon: %s' % (what, o.get('name', '?')))
def four(lst, what):
    if len(lst) != 4: F('%s needs 4 choices (has %d)' % (what, len(lst)))
def giveaway(a, b, what):
    common = {w for w in stems(a) & stems(b) if not w.isdigit() or len(w) > 2}
    if common: F('%s: the same word on both sides gives the answer away (%s): %s / %s' % (what, ', '.join(sorted(common)), a, b))
MONTHS = 'january february march april may june july august september october november december'.split()
gt = G['type']
if gt == 'timeline':
    need_('slots', 'cards', 'miss', 'done'); sk = {s['key']: s for s in G['slots']}
    for c in G['cards']:
        if c['slot'] not in sk: F('card slot missing: ' + c['name'])
        else:
            nums = re.findall(r'\d{3,4}', sk[c['slot']]['when'])
            if any(n in (c.get('clue', '') + c.get('what', '')) for n in nums): F('timeline card shows its own date: ' + c['name'])
elif gt == 'match':
    need_('pairs', 'miss', 'done')
    for p in G['pairs']:
        pic(p['left'], 'match left'); giveaway(p['left']['name'], p['right'], 'match pair')
elif gt == 'sort':
    need_('bins', 'cards', 'miss', 'done'); bk = {b['key']: b for b in G['bins']}
    for c in G['cards']:
        pic(c, 'sort card')
        if c['bin'] not in bk: F('sort card bin missing: ' + c['name'])
        else: giveaway(c['name'] + ' ' + c.get('what', ''), bk[c['bin']]['name'], 'sort card')
    if len(G['bins']) < 3: Wn('sort: only %d bins' % len(G['bins']))
elif gt == 'order':
    need_('steps', 'miss', 'done')
    if 'show' in G and sorted(G['show']) != list(range(len(G['steps']))): F('order show must list every step once')
    if G.get('show') == list(range(len(G['steps']))): F('order: the steps start already in order')
elif gt == 'odd':
    need_('rounds', 'miss', 'done')
    for r in G['rounds']:
        four(r['items'], 'odd round "%s"' % r['q'])
        if not 0 <= r['odd'] < len(r['items']): F('odd index out of range: ' + r['q'])
elif gt == 'clue':
    need_('people', 'rounds', 'miss', 'done')
    if sorted(r['answer'] for r in G['rounds']) != sorted(set(r['answer'] for r in G['rounds'])): F('clue: each person is the answer once')
    for r in G['rounds']:
        if len(r['clues']) < 2: F('clue: give 2 or 3 clues per round')
        giveaway(G['people'][r['answer']]['name'], ' '.join(r['clues']), 'clue round')
elif gt == 'regionmap':
    need_('regions', 'cards', 'miss', 'done')
    names = {'w': 'West', 'sw': 'Southwest', 'mw': 'Midwest', 'se': 'Southeast', 'ne': 'Northeast'}
    if [r['key'] for r in G['regions']] != ['w', 'sw', 'mw', 'se', 'ne']: F('regionmap regions must be w, sw, mw, se, ne in that order')
    for c in G['cards']:
        if c['region'] not in names: F('bad region: ' + c['name'])
        elif re.search(r'\b(west|southwest|midwest|southeast|northeast)\b', (c['name'] + ' ' + c.get('what', '')).lower()): F('regionmap card names a region: ' + c['name'])
elif gt == 'trade':
    need_('rounds', 'done')
    for r in G['rounds']:
        for sd in ('a', 'b'):
            four(r[sd]['goods'], 'trade side "%s"' % r[sd]['name'])
            if not 0 <= r[sd]['give'] < len(r[sd]['goods']): F('trade give out of range')
            if not r[sd].get('miss'): F('trade side needs a miss line')
elif gt == 'checks':
    need_('tests', 'things', 'miss', 'done'); tk = {x['key'] for x in G['tests']}
    for k in G['things']:
        if not set(k['pass']) <= tk: F('checks: unknown test in ' + k['name'])
elif gt == 'route':
    need_('places', 'cargo', 'miss', 'done'); pk = {p['key']: p for p in G['places']}
    for c in G['cargo']:
        if c['from'] not in pk or c['to'] not in pk or c['from'] == c['to']: F('route cargo places wrong: ' + c['name'])
        else: giveaway(c['name'] + ' ' + c.get('what', ''), pk[c['to']]['name'], 'route cargo')
    for p in G['places']:
        if not (8 <= p['x'] <= 92 and 6 <= p['y'] <= 64): F('route place too close to the edge: ' + p['name'])
elif gt == 'dilemma':
    need_('rounds', 'miss', 'done')
    for r in G['rounds']:
        four(r['options'], 'dilemma "%s"' % r['who'])
        if not 0 <= r['right'] < len(r['options']): F('dilemma right out of range')
elif gt == 'fill':
    need_('sentences', 'words', 'miss', 'done')
    for x in G['sentences']:
        if x['text'].count('___') != 1: F('fill sentence needs exactly one ___')
        if x['answer'] not in G['words']: F('fill answer not in words: ' + x['answer'])
elif gt == 'memory':
    need_('pairs', 'layout', 'miss', 'done')
    L = G['layout']
    if sorted((c['p'], c['s']) for c in L) != sorted([(i, s) for i in range(len(G['pairs'])) for s in 'ab']): F('memory layout must hold each pair once as a and b')
    for p in G['pairs']: giveaway(p['a'].get('cap', ''), p['b'], 'memory pair')
elif gt == 'calendar':
    need_('cards', 'kinds', 'months', 'miss', 'done'); kk = {k['key'] for k in G['kinds']}
    if len(G['months']) != 12: F('calendar needs 12 months')
    for c in G['cards']:
        if c['kind'] not in kk or not 1 <= c['month'] <= 12: F('calendar card wrong: ' + c['name'])
        if any(m in (c['name'] + ' ' + c.get('when', '')).lower() for m in MONTHS): F('calendar card shows its month: ' + c['name'])
        if c.get('honors') and not re.search(r'[.!?]$', c['honors'].strip()): F('calendar "honors" line is cut off: ' + c['honors'])
        if c.get('honors') and re.search(r'\b(Dr|Mr|Mrs|U\.S)\.$', c['honors'].strip()): F('calendar "honors" line is cut off: ' + c['honors'])
elif gt == 'reveal':
    need_('rounds', 'miss', 'done')
    for r in G['rounds']:
        four(r['options'], 'reveal round')
        if not r.get('img'): F('reveal rounds need a photo')
elif gt == 'panel':
    need_('parts', 'done')
    for p in G['parts']:
        four(p['choices'], 'panel part ' + p['name'])
        if sum(1 for c in p['choices'] if c.get('good')) != 1: F('panel: exactly one good choice per part: ' + p['name'])
elif gt == 'wheel':
    need_('slices', 'miss', 'done')
    if len(G['slices']) != 6: F('wheel needs 6 slices')
    for s in G['slices']: four(s['options'], 'wheel slice ' + s['name'])
else:
    F('unknown Desk Day game type: ' + gt)

# variety: not the same game type or the same build as the week before
prev = os.path.join(os.path.dirname(wdir), str(W['week'] - 1), 'week.json')
if os.path.exists(prev):
    P = json.load(open(prev, encoding='utf-8'))
    if P['studio']['game']['type'] == gt: F('same game type as last week: ' + gt)
    pm = sorted(m['name'] for g in P['vr'].get('groups', []) for m in g['models'])
    if pm and pm == sorted(m['name'] for m in ms): F('same build models as last week')

# ---------------- leaks: no Unit quiz item or lesson Self-Check question reused
def strs(o, out, skip=('img', 'alt', 'key', 'icon', 'type', 'id', 'src', 'x', 'y', 'slot', 'bin', 'region', 'from', 'to', 'kind', 'month', 'pass', 'layout', 'show', 'order', 'cols', 'labels')):
    if isinstance(o, str): out.append(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in skip: strs(v, out, skip)
    elif isinstance(o, list):
        for v in o: strs(v, out, skip)
    return out
items, load_strs = [], []
for k in ('cards', 'pairs', 'steps', 'rounds', 'sentences', 'things', 'cargo', 'parts', 'slices', 'people', 'places', 'bins', 'tests', 'kinds', 'words', 'slots'):
    for c in G.get(k, []):
        items += strs(c, [])
        load_strs += strs(c, [], skip=('img', 'alt', 'key', 'icon', 'type', 'id', 'src', 'x', 'y', 'slot', 'bin', 'region', 'from', 'to', 'kind', 'month', 'pass',
                                       'layout', 'show', 'order', 'cols', 'labels', 'miss', 'hint', 'why'))
for c in CK:
    items.append(c['q'] + ' ' + c['key'])
    load_strs += [c['q']] + c['choices']
for k in ('done',):
    if G.get(k): load_strs.append(G[k])
unit = int(W['lesson'].split('.')[1])
pool = quiz_items(unit)
if pool is None:
    Wn('unit quiz page not found for the leak check: ss-4-assessment-u%02d.html' % unit); pool = []
for code in (W['lesson'], W.get('lessonA')):
    if code: pool += selfcheck_qs(code)
# a leak = one string on the page that carries most of one quiz or Self-Check item (question, choice or feedback line):
# 3+ shared content words that make up 60% of that item AND half of the page string. The second half keeps topic
# words alone ("Florida", "Britain", "1763") from counting as a leak. Very short items ("What is a trade?") are too small.
for it in items:
    a = stems(it)
    if len(a) < 4: continue
    for p in pool:
        b = stems(p)
        if len(b) >= 4 and len(a & b) >= 3 and len(a & b) / len(b) >= 0.6 and len(a & b) / len(a) >= 0.5:
            F('leak: "%s" reuses a quiz or Self-Check item: "%s"' % (it[:70], p[:90]))
            break

# ---------------- images + credits + alt text
imgs = set()
def walk(o):
    if isinstance(o, dict):
        if isinstance(o.get('img'), str):
            imgs.add(o['img'])
            if not o.get('alt'): F('image without alt text: ' + o['img'])
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(W)
for k in imgs:
    if not os.path.exists(os.path.join(wdir, 'img', k + '.jpg')): F('image file missing: ' + k)
    if k not in cred: F('no credit for image: ' + k)

# ---------------- words: banned, dashes, flags, spelling, idioms
txt = json.dumps({k: v for k, v in W.items() if k not in ('id',)}, ensure_ascii=False)
for bad in ['bonus', 'notebook', 'go back']:
    if re.search(bad, txt, re.I): F('banned word: ' + bad)
if re.search(r' [—–] |—', txt): F('dash in student text')
if re.search('[\U0001F1E6-\U0001F1FF]', txt): F('flag emoji (Windows shows letters)')
BRIT = r'\b(colour|centre|practise|favourite|behaviour|organis|realis|recognis|labour|honour|neighbour|grey|metre|theatre|travelled|catalogue|programme|harbour|armour|defence|licence|jewellery|mum)\w*'
m = re.search(BRIT, txt, re.I)
if m: F('British spelling: ' + m.group(0))
IDIOM = r'piece of cake|break a leg|on the same page|in a nutshell|under the weather|tip of the iceberg|ballpark|hang in there|ring a bell|cherry on top|in the bag|a breeze|heads up|on the fence|cost an arm|hit the books|bite the bullet|by the skin|spill the beans|let the cat'
m = re.search(IDIOM, txt, re.I)
if m: F('idiom: ' + m.group(0))
# cut-off text: a string that ends on an abbreviation ("Dr.", "U.S.") lost the rest of its sentence
for s_ in strs(W, []):
    if re.search(r'\b(Dr|Mr|Mrs|Ms|St|U\.S)\.$', s_.strip()): F('line is cut off: ' + s_[-60:])

# ---------------- built page
if len(sys.argv) > 2:
    s = open(sys.argv[2], encoding='utf-8').read()
    if 'id="cd-copy"' not in s or COPY_LABEL not in s: F('Copy button "%s" missing' % COPY_LABEL)
    if 'VR v2' not in s: F('page was not built with build_vr2.py')
    if not re.search(r'id="cd-copy"\s+disabled', s): F('Copy button must start locked (disabled)')
    for w_ in ('Start Assignment', 'Text Entry', 'Submit Assignment'):
        if w_ not in s: F('Desk Day turn-in must name ' + w_)
    for k in ('vr-donewhen', 'vr-today', 'vr-turnin', 'vr-donewhen2'):
        if 'id="%s"' % k not in s: F('missing %s line' % k)
    s2 = re.sub(r'(?s)<details class="vr-help".*?</details>', '', s)
    s2 = re.sub(r'(?s)<div id="optima-read-aloud">.*?<!-- END OPTIMA READ-ALOUD PLAYER -->|<style.*?</style>|<script.*?</script>|<footer.*?</footer>|<textarea.*?</textarea>|<span class="vr-word">.*?</span>|<div class="vr-video".*?</video></div></div>|<div class="wl-details".*?</div>', '', s2)
    bubbles = re.findall(r'(?s)<div class="bub">(.*?)</div>', s2)
    s3 = re.sub(r'(?s)<div class="bub">.*?</div>|<div class="vr-badge".*?</div></div>', '', s2)
    if 'id="vr-pdf"' in s3: F('no PDF button in v2 (turn-in is Copy + Text Entry)')
    # labels are not sentences: drop them before counting sentences and paragraphs
    s4 = re.sub(r'<b>👀 What am I looking at\?</b>|<span class="vr-tag">.*?</span>|<b>Extra, if you have time</b>|✅ <b>Done when:</b>|<b>Done when:</b>|<b>Today you will:</b>|<b>Turn in:</b>|<b>What to do:</b>|<div class="vr-gstep">.*?</div>|<div class="sn">.*?</div>', ' ', s3)

    def plain(x):
        x = re.sub(r'<(br|/p|/li|/div|/h\d|/tr|/td|/button|/small|/h4|/figcaption)[^>]*>', '\n', x)
        return html.unescape(re.sub(r'<[^>]+>', ' ', x))

    def wc(x): return len(re.findall(r"[A-Za-z0-9’']+", x))
    a = s3.find('<section class="vr-pane on"'); b = s3.find('<section class="vr-pane" id="vr-studio"')
    top, vr_, st_ = plain(s3[:a]), plain(s3[a:b]), plain(s3[b:])
    gw = sum(wc(x) for x in load_strs)
    load_vr, load_cd = wc(top) + wc(vr_), wc(top) + wc(st_) + gw
    info.append('reading load: Field File %d words, Desk Day %d words (game + check %d)' % (load_vr, load_cd, gw))
    for name, n in (('Field File', load_vr), ('Desk Day', load_cd)):
        if n >= 650: F('%s reading load %d words (Grade 4: under 650)' % (name, n))
        elif n > 600: Wn('%s reading load %d words (limit: under 650)' % (name, n))
    # sentences: student text, game + check strings, Opti bubbles
    lines = [l.strip() for l in (plain(s4) + '\n' + '\n'.join(plain(x) for x in bubbles) + '\n' + '\n'.join(load_strs)).split('\n') if l.strip()]
    sl = []
    for l in lines:
        for x in re.split(r'(?<=[.!?])["”]?\s+(?=["“]?[A-Z0-9])', l):
            n = wc(x)
            if n >= 3: sl.append((n, x))
    avg = sum(n for n, _ in sl) / max(1, len(sl))
    info.append('sentences: %d, average %.1f words, longest %d' % (len(sl), avg, max(n for n, _ in sl)))
    if avg > 14: F('average sentence %.1f words (Grade 4: 14 or fewer)' % avg)
    for n, x in sl:
        if n > 20: F('sentence over 20 words (%d): %s' % (n, x[:90]))
    for p in re.findall(r'(?s)<p[^>]*>(.*?)</p>', s4) + re.findall(r'(?s)<div class="wl-look">(.*?)</div>', s4):
        ps = [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z])', plain(p).strip()) if wc(x) >= 2]
        if len(ps) > 3: F('paragraph over 3 sentences: ' + plain(p).strip()[:90])

for m_ in info: print('info:', m_)
print('week %s · %s · %s · pattern %s · %d kinds, %d pieces, %d text · game %s · check %d' % (W['week'], W['lesson'], W['map'], pat, kinds, pieces, text_pieces, gt, len(CK)))
for m_ in warns: print('warn:', m_)
for m_ in fails: print('FAIL:', m_)
print('%d FAIL, %d warn' % (len(fails), len(warns)))
sys.exit(1 if fails else 0)

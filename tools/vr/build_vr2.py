#!/usr/bin/env python3
"""G4 Social Studies VR kit v2 (Field Files / Desk Day v2), ported from the G3 v2 kit: weeks/<WW>/week.json -> one page.

  python3 build_vr2.py weeks/20/week.json out/G4-SS-Week-20-VR.html          (preview: everything inline)
  python3 build_vr2.py weeks/20/week.json ../../vr-20.html --repo            (repo: assets referenced)

v2 (Porter, 3 Dec 2026): every VR path is a build. Pattern A = build, ONE photo. Pattern B = build in a place map,
ONE video (30 seconds or less) explaining it with 2 sentences. Desk Day = the week's game, the Field Check
(4 choices, Recheck round), notes, 2 sentences, evidence, reflection, then Copy my page (Canvas Text Entry).
G4 pages are text only (oao-audio-budget): no voice clips. All 15 weeks (17-31) are v2; build_vr.py / vr.js stay for any
week without "kit": 2. The engine holds no week words; UI words live here.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_vr import help_drawer, kitfile, b64, E, KIT

COPY_LABEL = 'Copy my page'
MIN = {'notes': 8, 'sent': 7, 'ev': 10, 'rf': 15}   # Grade 4
UI = {
    'of': 'of', 'pile': 'Recheck pile', 'question': 'Question', 'recheck': 'Recheck round: one more try', 'ckDone': 'Field Check done!',
    'ok': 'Yes!', 'notYet': 'Not yet.', 'next': 'Next', 'backOfPile': 'Try it again later', 'wordsWord': 'words',
    'capEnd': 'start with a capital letter and end with a period', 'unlocked': 'Unlocked! Copy your page.',
    'locked': 'Copy unlocks when all 6 parts are done', 'cdLine': 'Desk Day', 'weekWord': 'Week', 'hGame': 'Game',
    'hCheck': 'Field Check', 'hNotes': 'My notes', 'hSent': 'My 2 sentences', 'hEv': 'My evidence', 'hRf': 'My reflection',
    'pressCopy': 'Press Ctrl+C (Cmd+C on a Mac) to copy.', 'copied': 'Copied! Now paste it into Canvas.'}
PARTS = ['Game', 'Field Check', 'Notes', '2 sentences', 'Evidence', 'Reflection']


def build(week_path, out_path, repo=False):
    wdir = os.path.dirname(os.path.abspath(week_path))
    W = json.load(open(week_path, encoding='utf-8'))
    wk = W['week']
    credits = json.load(open(os.path.join(wdir, 'credits.json'), encoding='utf-8'))
    used = []

    def img(key):
        if key not in used:
            used.append(key)
        if repo:
            return 'assets/sparkle/vr-%s/img/%s.jpg' % (wk, key)
        return b64(os.path.join(wdir, 'img', key + '.jpg'), 'image/jpeg')

    def shared(name):
        if name == 'opti.png':
            return 'images/opti-owl.png' if repo else b64(kitfile('opti-owl.png', '../../images/opti-owl.png'), 'image/png')
        if repo:
            return 'assets/sparkle/vr/' + name
        return b64(kitfile('engine/' + name, name), 'image/png')

    def help_img(name):
        if repo:
            return 'images/' + name
        return b64(kitfile('images/' + name, '../../images/' + name), 'image/jpeg')

    clips = {}   # G4: text only, no clips

    def play(c):
        return ''

    canvas = E(W['canvasName'])
    B_ = W.get('pattern', 'A') == 'B'

    # ---------- models block ----------
    mb = []
    for g in W['vr']['groups']:
        mb.append('<div class="vr-group"><h4>%s</h4><div class="vr-models">' % E(g['title']))
        for m in g['models']:
            pic = ('<img src="%s" alt="%s" loading="lazy">' % (img(m['img']), E(m['alt']))) if m.get('img') else ('<span class="vr-ic vr-mic" role="img" aria-label="%s">%s</span>' % (E(m.get('alt', m['name'])), m['icon']))
            cnt = (' <span class="vr-x">× %d</span>' % m['count']) if m.get('count', 1) > 1 else ''
            mb.append('<div class="vr-model">%s<div><b>%s</b>%s<span class="vr-word">%s</span>%s</div></div>'
                      % (pic, E(m['name']), cnt, E(m['word']), ('<small class="vr-why">%s</small>' % E(m['why'])) if m.get('why') else ''))
        mb.append('</div></div>')
    models_html = ''.join(mb)
    place_html = ''.join('<div class="vr-place-card"><img src="%s" alt="%s" loading="lazy"><div>%s<small>%s</small></div></div>'
                         % (img(p['img']), E(p['alt']), p['html'], E(p['cap'])) for p in W['vr'].get('place', []))
    say_html = '<ol class="vr-sayl">' + ''.join('<li><b>%d</b>%s</li>' % (i + 1, E(x)) for i, x in enumerate(W['vr'].get('say', []))) + '</ol>'
    secs = W['vr'].get('seconds', 30)
    timer_html = ('<div class="vr-timer" data-secs="%d"><button type="button">▶ Practice: %d seconds</button><span class="clock">0:%02d</span>'
                  '<span class="bar"><i></i></span></div>' % (secs, secs, secs))

    steps = []
    n = len(W['vr']['steps'])
    for i, s in enumerate(W['vr']['steps']):
        if s.get('where'):
            steps.append('<div class="vr-where">%s</div>' % E(s['where']))
        body = s['html'].replace('@MODELS@', models_html).replace('@PLACE@', place_html).replace('@SAY@', say_html).replace('@TIMER@', timer_html).replace('@CANVAS@', canvas)
        steps.append('<div class="vr-step" data-step="%d"><button class="vr-chk" type="button" aria-label="Mark step %d done" aria-pressed="false"></button>'
                     '<div><div class="sn">Step %d of %d · %s %s</div><div class="st">%s</div></div></div>'
                     % (i, i + 1, i + 1, n, E(s['title']), play(s.get('clip', '')), body))
        ex = W['vr'].get('extra')
        if ex and ex['after'] == i + 1:
            steps.append('<div class="vr-extra"><span class="vr-tag">VR only</span><b>Extra, if you have time</b> %s<div class="st">%s</div></div>'
                         % (play(ex.get('clip', '')), ex['html']))

    h = W['hook']
    rows = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (E(a), E(b)) for a, b in h['rows'])
    hook = ('<div class="wl-card"><div class="wl-look"><b>👀 What am I looking at?</b> %s</div>'
            '<div class="vr-sheet"><div class="hd"><b>%s</b><span>%s</span></div><table>%s</table>'
            '<div class="ph"><figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>'
            '<div class="vr-note"><small>%s</small>%s</div></div></div></div>'
            % (h['look'], E(h['head']), E(h['sub']), rows, img(h['img']), E(h['alt']), E(h['cap']), E(h.get('noteFrom', 'Message from inside Canvas')), E(h['note'])))
    opti_img = shared('opti.png')

    def opti(text, clip):
        return ('<div class="wl-opti"><img src="%s" alt="Opti the owl"><div class="bub"><b class="who">Opti, the team’s owl, says…</b>%s %s</div></div>'
                % (opti_img, E(text), play(clip)))

    # ---------- VR pane ----------
    B = W['badge']
    job = W['vr'].get('job') or (['Build it in VR', 'Record your video', 'Send it to Canvas'] if B_ else ['Build it in VR', 'Take one photo', 'Send it to Canvas'])
    vr = ('<section class="vr-pane on" id="vr-loc" aria-label="Field Files">'
          '<div class="wl-card"><div class="vr-kick">Field File %s · build it · about 15 minutes</div><h3 class="vr-h3">%s</h3>'
          '<div class="wl-look"><b>👀 What am I looking at?</b> %s</div>'
          '<div class="vr-job"><span><span class="n">1</span>%s</span><i>→</i><span><span class="n">2</span>%s</span><i>→</i><span><span class="n">3</span>%s</span></div>'
          '<div class="vr-prog" aria-live="polite"><span id="vr-prog-t">0 of %d steps done</span> · tap the box when you finish a step<div class="bar"><i id="vr-prog-b"></i></div></div>'
          '%s'
          '<div class="vr-full" id="vr-donewhen">✅ <b>Done when:</b> %s</div>'
          '<label class="vr-done"><input type="checkbox" id="vr-sent"> %s</label>'
          '<div class="vr-badge" id="vr-badge" role="status"><span class="em">%s</span><div><b>%s: done!</b>%s</div></div>'
          '%s</div></section>'
          % (wk, E(W['vr']['h3']), W['vr']['look'], E(job[0]), E(job[1]), E(job[2]), n, ''.join(steps), E(W['vr']['full']),
             'Video sent!' if B_ else 'Photo sent!', B['emoji'], E(B['name']), E(B['line']), help_drawer(W, help_img, B_)))

    # ---------- Desk Day v2 pane (no headset) ----------
    S = W['studio']
    wr = S['write']
    chips = ''.join('<button type="button">%s</button>' % E(c) for c in wr['chips'])

    def box(lead, starter, tid, cid):
        return ('<div class="cd-box"><div class="vr-lead">%s</div><textarea %s aria-label="%s" placeholder="%s"></textarea>'
                '<div class="vr-count" id="%s"></div></div>' % (lead, tid, E(starter), E(starter), cid))
    wboxes = (box('📝 <b>Notes</b> (%d words): %s' % (MIN['notes'], E(S['notes']['lead'])), S['notes']['starter'], 'id="cd-notes"', 'cd-n-notes')
              + ''.join(box('✏️ <b>Sentence %d</b> (%d words): %s' % (i + 1, MIN['sent'], E(f['lead'])), f['starter'], 'data-s="%d"' % i, 'cd-n-s%d' % i) for i, f in enumerate(wr['frames']))
              + box('🔎 <b>Evidence</b> (%d words): %s' % (MIN['ev'], E(S['evidence']['lead'])), S['evidence']['starter'], 'id="cd-ev"', 'cd-n-ev')
              + box('💭 <b>Reflection</b> (%d words): %s' % (MIN['rf'], E(S['reflect']['lead'])), S['reflect']['starter'], 'id="cd-rf"', 'cd-n-rf'))
    checklist = ''.join('<li><i></i>%s</li>' % p for p in PARTS)
    studio = ('<section class="vr-pane" id="vr-studio" aria-label="Desk Day">'
              '<div class="wl-card"><div class="vr-kick">Desk Day · no headset · about 15 minutes</div><h3 class="vr-h3">%s</h3>%s'
              '<div class="wl-look"><b>👀 What am I looking at?</b> %s</div>'
              '<div class="cd-plan"><p id="vr-today"><b>Today you will:</b> play the game and answer %d questions. Then write 5 short parts.</p>'
              '<p id="vr-turnin"><b>Turn in:</b> your page, in Canvas.</p>'
              '<p id="vr-donewhen2"><b>Done when:</b> %s</p></div>'
              '<ol class="cd-check" id="cd-check" aria-label="Your 6 parts">%s</ol>'
              '<div class="vr-gstep">1 · Play the game</div><div class="wl-do"><b>What to do:</b> %s</div>'
              '<div id="vr-game"></div>'
              '<div id="vr-check" hidden><div class="vr-gstep">2 · Field Check</div>'
              '<div class="wl-look">Missed one? It comes back in the Recheck round.</div><div id="vr-ck"></div></div>'
              '<div id="vr-write" hidden><div class="vr-gstep">3 · Write for your teacher</div>'
              '<div class="wl-look">Tap a word to add it.</div><div class="vr-chips">%s</div>%s</div>'
              '<div class="vr-stamp" id="vr-stamp">✔ %s</div>'
              '<div class="cd-turnin"><b>📋 Turn it in</b><ol><li>Click <b>%s</b>.</li>'
              '<li>In Canvas, open <b>%s</b>. Click <b>Start Assignment</b>, then <b>Text Entry</b>.</li>'
              '<li>Paste your page. Click <b>Submit Assignment</b>.</li></ol>'
              '<div class="cd-lock" id="cd-lock"></div><button class="cd-copy" type="button" id="cd-copy" disabled>📋 %s</button>'
              '<div class="cd-msg" id="cd-msg" aria-live="polite"></div><textarea id="cd-fallback" hidden aria-label="Your page"></textarea></div>'
              '</div></section>'
              % (E(S['title']), opti(W['opti']['desk'], 'desk'), S['look'], len(S['check']), E(S['full']), checklist, S['do'],
                 chips, wboxes, E(W['stamp']), COPY_LABEL, canvas, COPY_LABEL))

    G = S['game']

    def res(o):
        if isinstance(o, dict):
            return {k: (img(v) if k == 'img' and isinstance(v, str) else res(v)) for k, v in o.items()}
        if isinstance(o, list):
            return [res(v) for v in o]
        return o
    game = dict(res(G), title=S['title'])
    check = [{k: c[k] for k in ('id', 'q', 'choices', 'key', 'hint', 'sum') if k in c} for c in S['check']]
    cfg = {'pre': W['id'] + '-v2', 'clips': clips, 'game': game, 'check': check, 'frames': [f['lead'] for f in wr['frames']], 'min': MIN, 'ui': UI,
           'canvas': W['canvasName'], 'title': W['title'], 'week': wk, 'lesson': W['lesson'], 'stamp': W['stamp'],
           'video': 'assets/video/teacher/g4ss-vr-%s.mp4' % wk if repo else '',
           'doneKey': 'oao.g4ss.vr.', 'alt': 'Desk Day', 'gradeLine': 'Optima Academy Online · 4th Grade Social Studies'}

    paths = ('<div class="vr-paths" role="group" aria-label="Pick your path">'
             '<button class="vr-path" type="button" data-path="vr-loc" aria-pressed="true"><span class="ic">🥽</span><span><b>Field Files (VR)</b><small>Earn the %s</small></span></button>'
             '<button class="vr-path" type="button" data-path="vr-studio" aria-pressed="false"><span class="ic">🗄️</span><span><b>No headset today? Desk Day</b><small>Do it on your computer</small></span></button></div>'
             % E(B['name']))
    video = '<div class="vr-video" id="vr-video" hidden><div class="wl-card"><div class="vr-kick">From your teacher</div><video controls preload="none"></video></div></div>'

    cred = []
    for k in used:
        c = credits[k]
        if c.get('line'):
            cred.append(E(c['line'].rstrip('.')))
        else:
            cred.append('%s: <a href="%s" target="_blank" rel="noopener">%s</a>, %s (%s, Wikimedia Commons)'
                        % (E(k), E(c['url']), E(c['title'].replace('File:', '')), E(c['artist'] or 'unknown'), E(c['license'])))
    credits_html = '<footer class="vr-credits"><b>Photo credits</b>: ' + '; '.join(cred) + '. Opti the owl © Optima Academy Online.</footer>'

    header = ('<div class="header"><div class="header-brand"><div class="header-logo"><img src="%s" alt="Optima Academy"></div>'
              '<div><div class="header-org">Optima Academy Online</div><div class="header-sub">An Education Experience Company</div></div></div>'
              '<div class="header-title">%s VR: <em>%s</em></div><div class="header-badge"><span>%s</span><span>Week %s · VR</span></div></div><div class="ms-strip"></div>'
              % (shared('optima-logo.png'), E(W['lesson']), E(W['title']), W['emoji'], wk))
    details = ''.join('<span>%s</span>' % E(d) for d in W['details'])
    top = ('<div class="wl-top"><div class="wl-hdr"><button class="wl-pill" id="wl-details-btn" aria-expanded="false">Activity details ▾</button></div>'
           '<div class="wl-details" id="wl-details">%s</div></div>' % details)

    if repo:
        css = ('<link rel="stylesheet" href="assets/sparkle/vr/ff-base.css"><link rel="stylesheet" href="assets/sparkle/vr/vr.css">'
               '<link rel="stylesheet" href="assets/sparkle/vr/vr2.css">')
        js = '<script src="assets/sparkle/vr/vr2.js"></script>'
    else:
        rd = lambda f: open(os.path.join(KIT, 'engine', f), encoding='utf-8').read()
        css = '<style>%s</style><style>%s</style><style>%s</style>' % (rd('ff-base.css'), rd('vr.css'), rd('vr2.css'))
        js = '<script>%s</script>' % rd('vr2.js')

    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<!-- G4 Social Studies VR v2 (Field Files / Desk Day) · Week %s · built by tools/vr/build_vr2.py from weeks/%s/week.json. Edit the JSON, not this file. -->'
            '<title>%s VR · %s</title>%s</head><body><div class="page-wrap">%s%s<main class="vr">%s%s%s%s%s</main>%s</div>'
            '<script>window.VR=%s;</script>%s</body></html>'
            % (wk, wk, E(W['lesson']), E(W['title']), css, header, top, hook, opti(W['opti']['brief'], 'brief'), video, paths,
               vr + studio, credits_html, json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/'), js))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    # Whole-lesson read-aloud player (Course Kit rule): first thing inside the page wrap.
    _ra = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine', 'read-aloud.html')
    page = page.replace('<body><div class="page-wrap">', '<body><div class="page-wrap">' + open(_ra, encoding='utf-8').read(), 1)
    open(out_path, 'w', encoding='utf-8').write(page)
    missing = [k for k in used if k not in credits]
    print('built', out_path, '%.1f MB' % (len(page) / 1e6), 'missing credits:', missing)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    build(a[0], a[1], repo='--repo' in sys.argv)

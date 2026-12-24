import json, os, re, subprocess, sys, unicodedata, difflib
# uso: python3 final.py  (precisa de final.mp4, blocos.json, out/B0x.mp4, png/*.png, fonts/)
B = json.load(open('blocos.json'))
KEYS = sorted(B)

def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
    return r.stdout

def dur(f): return float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{f}"'))

def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', w)

DURS = [dur(f'out/{k}.mp4') for k in KEYS]
OFFS = [sum(DURS[:i]) for i in range(len(KEYS))]

try:
    from faster_whisper import WhisperModel
    MODEL = WhisperModel('base', device='cpu', compute_type='int8')
except Exception as e:
    print('sem whisper:', e); MODEL = None

WORDS = {}  # key -> list of (word, start, end) relativos ao bloco
if os.path.exists('words.json'):
    WORDS = {k:[tuple(x) for x in v] for k,v in json.load(open('words.json')).items()}
for k, d in zip(KEYS, DURS):
    if k in WORDS: continue
    toks = B[k].replace('[suavemente] ', '').split()
    st = [None] * len(toks); en = [None] * len(toks)
    if MODEL:
        sh(f'ffmpeg -v error -y -i out/{k}.mp4 -vn -ac 1 -ar 16000 -f f32le /tmp/{k}.raw'); import numpy as np; AUD=np.fromfile(f'/tmp/{k}.raw',dtype=np.float32)
        segs, _ = MODEL.transcribe(AUD, language='es', word_timestamps=True, initial_prompt=B[k][:200])
        ww = [w for s in segs for w in s.words]
        a = [norm(t) for t in toks]; b = [norm(w.word) for w in ww]
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for i in range(blk.size):
                st[blk.a + i] = ww[blk.b + i].start; en[blk.a + i] = ww[blk.b + i].end
    # mantém só âncoras em ordem crescente (maior subsequência crescente)
    idx=[i for i in range(len(toks)) if st[i] is not None and 0<=st[i]<d]
    best=[]; par={}; tails=[]
    import bisect
    for i in idx:
        p=bisect.bisect_left([st[t] for t in tails], st[i])
        if p==len(tails): tails.append(i)
        else: tails[p]=i
        par[i]=tails[p-1] if p>0 else None
    keep=set(); j=tails[-1] if tails else None
    while j is not None: keep.add(j); j=par[j]
    for i in range(len(toks)):
        if i not in keep: st[i]=None; en[i]=None
    print(k,'ancoras',len(keep),'/',len(toks))
    if len(keep) < 0.5*len(toks):
        st=[None]*len(toks); en=[None]*len(toks)
        # proporcional com pausas na pontuação
        W=[len(t)+1+(6 if re.search(r'[.?!…]$',t) else 3 if re.search(r'[,:;]$',t) else 0) for t in toks]
        T=sum(W); c=0.15; span=d-0.5
        for i,w in enumerate(W):
            st[i]=c; c+=span*w/T; en[i]=c
    # preenche faltantes por interpolação (peso = nº de letras)
    if st[0] is None: st[0] = 0.15
    if en[-1] is None: en[-1] = d - 0.25
    known = [i for i in range(len(toks)) if st[i] is not None]
    if en[-1] is not None and st[-1] is None:
        st[-1] = max(en[-1] - 0.4, 0)
        known = [i for i in range(len(toks)) if st[i] is not None]
    for x, y in zip(known, known[1:]):
        if y - x > 1:
            t0 = en[x] if en[x] is not None else st[x] + 0.3
            t1 = st[y]; L = [len(toks[i]) + 1 for i in range(x + 1, y)]; tot = sum(L); c = t0
            for i, l in zip(range(x + 1, y), L):
                st[i] = c; c += (t1 - t0) * l / tot; en[i] = c
    for i in range(len(toks)):
        if en[i] is None: en[i] = (st[i + 1] if i + 1 < len(toks) else d - 0.2)
    WORDS[k] = list(zip(toks, st, en))
    print(k, 'alinhado', sum(1 for s in st if s is not None), '/', len(toks))

json.dump(WORDS, open('words.json','w'))
if os.environ.get('PREP'): print('prep ok'); sys.exit(0)

def at(k, phrase):
    toks = [norm(w) for w, _, _ in WORDS[k]]; p = [norm(w) for w in phrase.split()]
    for i in range(len(toks) - len(p) + 1):
        if toks[i:i + len(p)] == p:
            return OFFS[KEYS.index(k)] + WORDS[k][i][1]
    raise SystemExit(f'frase não achada: {k} {phrase}')

def end(k): i = KEYS.index(k); return OFFS[i] + DURS[i] - 0.3

CUES = [
 ('ovAltar',at('C06', 'Imagina que durante treinta días'), at('C06', 'Que cada día tienes') - 0.1),
 ('ovE1',   at('C07', 'Los primeros días'),        at('C07', 'La segunda etapa') - 0.1),
 ('ovE2',   at('C07', 'La segunda etapa'),         at('C07', 'Los últimos días') - 0.1),
 ('ovE3',   at('C07', 'Los últimos días'),         at('C07', 'Y apenas confirmas') - 0.1),
 ('ovAltar',at('C07', 'Y apenas confirmas'),       at('C07', 'Y no lo digo solo yo')),
 ('depo',   at('C08', 'Piensa en la señora Sonia'),end('C09')),
 ('ovPreco',at('C11', 'Muchas veces gastamos'),    at('C11', 'Y para que entres') - 0.1),
 ('ovGar',  at('C11', 'Y para que entres'),        end('C11')),
 ('ovGar',  at('C12', 'Y recuerda: tienes'),       at('C12', 'Y recuerda: tienes') + 5),
 ('ovPreco',at('C12', 'Treinta días completos de oración'), at('C12', 'Treinta días de garantía total') - 0.1),
 ('ovGar',  at('C12', 'Treinta días de garantía total'),    at('C12', 'Da este primer paso') + 1.5),
]
for c in CUES: print('cue', c[0], round(c[1], 2), round(c[2], 2))

# legendas: blocos de até 4 palavras ou quebra em pontuação
def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
ev = []
for k, o in zip(KEYS, OFFS):
    cur = []
    chunks = []
    for w in WORDS[k]:
        cur.append(w)
        if len(cur) >= 4 or re.search(r'[.?!,:…]$', w[0]):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for i, ch in enumerate(chunks):
        a = o + ch[0][1]
        b = o + (chunks[i + 1][0][1] if i + 1 < len(chunks) else ch[-1][2] + 0.3)
        b = min(b, o + ch[-1][2] + 0.6)
        txt = ' '.join(w for w, _, _ in ch).upper()
        ev.append(f'Dialogue: 0,{ts(a)},{ts(max(b - 0.02, a + 0.2))},C,,0,0,0,,{txt}')
open('leg.ass', 'w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Montserrat ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,2,2,50,50,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n')
# SRT também, para edição manual
def srt_t(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t*1000)%1000:03d}'
with open('VSL_Jornada_v4.srt', 'w') as f:
    for n, line in enumerate(ev, 1):
        p = line.split(',', 9); a, b = p[1], p[2]
        tt = lambda s: int(s.split(':')[0])*3600 + int(s.split(':')[1])*60 + float(s.split(':')[2])
        f.write(f'{n}\n{srt_t(tt(a))} --> {srt_t(tt(b))}\n{p[9]}\n\n')

inputs = ' -i final.mp4'; fc = ''; last = '[0:v]'
for j, (img, a, b) in enumerate(CUES):
    D = b - a
    inputs += f' -loop 1 -framerate 30 -t {D:.2f} -i png/{img}.png'
    fc += (f'[{j+1}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={D-0.35:.2f}:d=0.35:alpha=1,'
           f'setpts=PTS-STARTPTS+{a:.2f}/TB[p{j}];{last}[p{j}]overlay=0:0:enable=\'between(t,{a:.2f},{b:.2f})\':eof_action=pass[o{j}];')
    last = f'[o{j}]'
fc += f'{last}ass=leg.ass:fontsdir=fonts[v]'
sh(f'ffmpeg -v error -y{inputs} -filter_complex "{fc}" -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 21 '
   f'-pix_fmt yuv420p -c:a copy -movflags +faststart VSL_Jornada_v4_legendado.mp4')
print('ok', dur('VSL_Jornada_v4_legendado.mp4'), os.path.getsize('VSL_Jornada_v4_legendado.mp4'))

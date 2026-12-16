import json, os, re, subprocess, sys
import os as _o
W, H = (1080,1920) if _o.environ.get('HQ') else (720,1280)
CRF, AB = ('20','160k') if _o.environ.get('HQ') else ('27','96k')
os.makedirs('px', exist_ok=True); os.makedirs('av', exist_ok=True); os.makedirs('out', exist_ok=True); os.makedirs('fonts', exist_ok=True)

PX = {
 '6665677':'https://videos.pexels.com/video-files/6665677/6665677-hd_720_1280_60fps.mp4',
 '7218311':'https://videos.pexels.com/video-files/7218311/7218311-hd_720_1280_25fps.mp4',
 '6266117':'https://videos.pexels.com/video-files/6266117/6266117-uhd_1440_2732_25fps.mp4',
 '17929836':'https://videos.pexels.com/video-files/17929836/17929836-hd_720_1280_30fps.mp4',
 '6658334':'https://videos.pexels.com/video-files/6658334/6658334-uhd_1440_2732_25fps.mp4',
 '7710747':'https://videos.pexels.com/video-files/7710747/7710747-uhd_1440_2732_25fps.mp4',
 '5981446':'https://videos.pexels.com/video-files/5981446/5981446-uhd_1440_2732_25fps.mp4',
 '6670423':'https://videos.pexels.com/video-files/6670423/6670423-hd_720_1280_60fps.mp4',
 '5875767':'https://videos.pexels.com/video-files/5875767/5875767-hd_720_1280_24fps.mp4',
 '7218286':'https://videos.pexels.com/video-files/7218286/7218286-hd_720_1280_25fps.mp4',
 '5366778':'https://videos.pexels.com/video-files/5366778/5366778-hd_720_1280_25fps.mp4',
 '7100960':'https://videos.pexels.com/video-files/7100960/7100960-hd_720_1280_30fps.mp4',
 '6565090':'https://videos.pexels.com/video-files/6565090/6565090-uhd_1440_2732_25fps.mp4',
 '5875584':'https://videos.pexels.com/video-files/5875584/5875584-hd_720_1280_24fps.mp4',
 '7347888':'https://videos.pexels.com/video-files/7347888/7347888-hd_720_1280_25fps.mp4',
 '6414097':'https://videos.pexels.com/video-files/6414097/6414097-hd_720_1280_24fps.mp4',
 '6624497':'https://videos.pexels.com/video-files/6624497/6624497-hd_720_1280_24fps.mp4',
 '13929582':'https://videos.pexels.com/video-files/13929582/13929582-hd_720_1280_24fps.mp4',
 '12278362':'https://videos.pexels.com/video-files/12278362/12278362-hd_720_1280_60fps.mp4',
 '6665675':'https://videos.pexels.com/video-files/6665675/6665675-hd_720_1280_60fps.mp4',
}

TXT = json.load(open('texts.json'))
URLS = dict(l.split(' ', 1) for l in open('urls.txt').read().split('\n') if l.strip())

# b-roll por trecho: (inicio, fim, id do Pexels, segundo de início no clipe de apoio)
BR = {
 'A01': [(0,5,'6266117',1),(11.5,19.5,'6665677',0)],
 'A02': [(7.5,13,'17929836',0),(13,19,'7218311',0),(28,33,'7218286',0)],
 'A03a':[(0,4,'5981446',2)],
 'A03b':[(0,4,'6565090',1)],
 'A03c':[(0,4,'6658334',4)],
 'A04': [(4.5,11,'6658334',0),(11,17,'7710747',1),(22,29,'5981446',0),(35,42,'6670423',0),(42,48,'5875767',0)],
 'A05': [(9,15,'7218286',3),(28,35,'7710747',6),(46,53,'5366778',0),(62,69,'6665675',0)],
 'A06': [(7,13,'7100960',0),(22,29,'6665677',5),(29,36,'7218311',2),(36,43,'6565090',6),(50,58,'5875584',0)],
 'A07': [(11,17,'12278362',0)],
 'A08': [(4,13,'7347888',3),(13,21,'6414097',0)],
 'A09': [(4,9,'17929836',4)],
 'A10': [(0,7,'7100960',4),(16,23,'6624497',0),(38,44,'13929582',0)],
 'A11': [(13,19,'6565090',12),(24,29,'13929582',5)],
 'A12': [(0,5,'6658334',8),(5,11,'5875584',6)],
}
GROUPS = {'s1':['A01'],'s2':['A02'],'s3a':['A03a'],'s3b':['A03b'],'s3c':['A03c'],'s4':['A04'],
          's5':['A05','A06','A07','A08'],'s6':['A09'],'s7':['A10','A11','A12']}

def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
    return r.stdout

def dur(f): return float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{f}"'))

def fetch():
    if not os.path.exists('fonts/Montserrat-ExtraBold.ttf'):
        sh('curl -sL -o fonts/Montserrat-ExtraBold.ttf https://github.com/google/fonts/raw/main/ofl/montserrat/static/Montserrat-ExtraBold.ttf || true')
    for k,u in PX.items():
        f=f'px/{k}.mp4'
        if not os.path.exists(f): sh(f'curl -sL -o {f} "{u}"')
    for k,u in URLS.items():
        f=f'av/{k}.mp4'
        if not os.path.exists(f): sh(f'curl -sL -o {f} "{u}"')

def chunks(text):
    words = text.replace('[suavemente] ','').split()
    out=[]; cur=[]
    for w in words:
        cur.append(w)
        if len(cur)>=4 or re.search(r'[.?!,:…]$|\.\.\.$', w):
            out.append(' '.join(cur)); cur=[]
    if cur: out.append(' '.join(cur))
    return out

def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f'{h}:{m:02d}:{s:05.2f}'

def ass_for(clips, offs, durs):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Montserrat ExtraBold,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,2,2,50,50,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev=[]
    for c,o,d in zip(clips,offs,durs):
        ch = chunks(TXT[c])
        weights=[len(x)+ (8 if re.search(r'(\.\.\.|[.?!])$',x) else 3 if x.endswith(',') else 0) for x in ch]
        tot=sum(weights); t=o+0.15; span=d-0.4
        for x,wt in zip(ch,weights):
            dd=span*wt/tot
            ev.append(f'Dialogue: 0,{ts(t)},{ts(t+dd-0.03)},C,,0,0,0,,{x.upper()}')
            t+=dd
    return head+'\n'.join(ev)+'\n'

def render(g):
    clips=GROUPS[g]; durs=[dur(f'av/{c}.mp4') for c in clips]
    offs=[sum(durs[:i]) for i in range(len(clips))]
    open(f'{g}.ass','w').write(ass_for(clips,offs,durs))
    inputs=''; fc=''; n=0
    for c in clips:
        inputs+=f' -i av/{c}.mp4'
    vlab=[]; alab=[]
    for i in range(len(clips)):
        fc+=f'[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1[v{i}];'
        vlab.append(f'[v{i}]'); alab.append(f'[{i}:a]')
    fc+=''.join(v+a for v,a in zip(vlab,alab))+f'concat=n={len(clips)}:v=1:a=1[base][aud];'
    k=len(clips); last='[base]'; j=0
    for c,o in zip(clips,offs):
        for (a,b,pid,ss) in BR.get(c,[]):
            inputs+=f' -ss {ss} -t {b-a:.2f} -i px/{pid}.mp4'
            st=o+a
            z=f'zoompan=z=\'min(1.0+0.0007*on,1.06)\':d=1:s={W}x{H}:fps=30,'
            fc+=(f'[{k}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,'
                 f'eq=saturation=0.9:brightness=-0.02,setpts=PTS-STARTPTS+{st:.2f}/TB[b{j}];'
                 f'{last}[b{j}]overlay=enable=\'between(t,{st:.2f},{o+b:.2f})\':eof_action=pass[o{j}];')
            last=f'[o{j}]'; k+=1; j+=1
    fc+=(f'{last}null[vout]' if _o.environ.get('SEMLEG') else f'{last}ass={g}.ass:fontsdir=fonts[vout]')
    cmd=(f'ffmpeg -v error -y{inputs} -filter_complex "{fc}" -map "[vout]" -map "[aud]" '
         f'-c:v libx264 -preset veryfast -crf {CRF} -pix_fmt yuv420p -c:a aac -b:a {AB} -ar 44100 -movflags +faststart out/{g}.mp4')
    sh(cmd)
    print(g, round(dur(f'out/{g}.mp4'),2), [round(x,2) for x in durs], os.path.getsize(f'out/{g}.mp4')//1024,'KB')

if __name__=='__main__':
    if sys.argv[1]=='fetch': fetch(); print('fetched', len(os.listdir('px')), len(os.listdir('av')))
    else:
        for g in sys.argv[1:]: render(g)

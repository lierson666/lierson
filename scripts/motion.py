"""Transforma carrossel renderizado em projeto local HyperFrames com narrador.
Sem áudio de Lierson, não há entrega final. RMS é prévia, não fonemas.
"""
import argparse, html, json, math, re, shutil, subprocess, wave
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def build(slides,audio,sprites,out,gsap,timing=None):
    report=read(slides/'report.json')
    if not report.get('approved'): raise ValueError('Carrossel reprovado no QA.')
    if report['format']!='feed' or report['size']!=[1080,1350]: raise ValueError('Use a renderização feed 1080x1350.')
    brief=read(slides/'brief.json'); count=len(brief['slides'])
    out.mkdir(parents=True,exist_ok=True); assets=out/'assets'; assets.mkdir(exist_ok=True)
    shutil.copy2(gsap,out/'gsap.min.js')
    for font in (ROOT/'assets/fonts').glob('*.woff2'): shutil.copy2(font,assets/font.name)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(audio),'-ac','1','-ar','16000','-c:a','pcm_s16le',str(assets/'narracao.wav')],check=True)
    with wave.open(str(assets/'narracao.wav')) as w: samples=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32768; rate=w.getframerate()
    duration=len(samples)/rate
    if duration<0.5: raise ValueError('Áudio muito curto.')
    plan=read(timing) if timing else {}
    scenes=plan.get('scenes') or [{'start':i*duration/count,'end':(i+1)*duration/count} for i in range(count)]
    if len(scenes)!=count or abs(scenes[0]['start'])>.01 or abs(scenes[-1]['end']-duration)>.1 or any(s['end']<=s['start'] or (i and abs(s['start']-scenes[i-1]['end'])>.02) for i,s in enumerate(scenes)): raise ValueError('Tempos das cenas devem cobrir a narração sem buracos.')
    catalog={e['id']:e for e in read(sprites/'catalog.json')}
    poses={'closed':'f1_r01_c01','small':'f1_r01_c02','medium':'f1_r02_c06','open':'f1_r02_c08','o':'f1_r01_c08','smile':'f1_r01_c06'}
    fps=12; rms=[float(np.sqrt(np.mean(x*x))) for x in np.array_split(samples,max(1,math.ceil(duration*fps)))]
    threshold=max(.012,float(np.percentile(rms,90))*.12); peak=max(threshold*2,float(np.percentile(rms,90)))
    frames=[poses['closed'] if v<threshold else poses['small'] if v<peak*.37 else poses['medium'] if v<peak*.7 else poses['open'] for v in rms]
    cues=plan.get('visemes',[])
    if any(c['id'] not in catalog or not 0<=c['start']<c['end']<=duration+.02 for c in cues): raise ValueError('Visema inválido.')
    for c in cues:
        for i in range(len(frames)):
            if c['start']<=i/fps<c['end']: frames[i]=c['id']
    ids=sorted(set(frames)); paths={}
    for ident in ids:
        e=catalog[ident]; target=assets/e['file']; shutil.copy2(sprites/e['file'],target); paths[ident]='assets/'+target.name
    # O HTML editável do carrossel é reaproveitado, com animação independente de texto e fotos.
    data=[]; parts=[]
    for i,s in enumerate(scenes,1):
        raw=(slides/f'{i:02d}.html').read_text(encoding='utf-8')
        style=re.search(r'<style[^>]*>(.*?)</style>',raw,re.S).group(1)
        article=re.search(r'(<article\b.*?</article>)',raw,re.S).group(1)
        data.append({'css':style,'article':article,'start':s['start'],'end':s['end']})
        parts.append(f'<div id="scene{i}" class="clip scene" data-start="{s["start"]:.6f}" data-duration="{s["end"]-s["start"]:.6f}" data-track-index="2"></div>')
    dump=lambda x:json.dumps(x,ensure_ascii=False).replace('</','<\\/')
    page='''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><script src="gsap.min.js"></script><style>
    @font-face{font-family:'Rethink Sans';src:url('assets/rethink-sans-latin-wght-normal.woff2') format('woff2');font-weight:400 800}
    @font-face{font-family:'Rethink Sans';src:url('assets/rethink-sans-latin-wght-italic.woff2') format('woff2');font-weight:400 800;font-style:italic}
    *{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#080808}
    #root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#080808}
    .scene{position:absolute;left:30px;top:230px;width:1080px;height:1350px;overflow:hidden;transform:scale(.86);transform-origin:top left}
    #host{position:absolute;left:80px;top:1350px;width:255px;height:255px;z-index:20}
    #caption{position:absolute;left:345px;top:1410px;width:535px;font:700 36px 'Rethink Sans',Arial,sans-serif;color:#F4F3EF;z-index:21}
    </style></head><body>'''
    page+=f'<div id="root" data-composition-id="main" data-start="0" data-duration="{duration:.6f}" data-width="1080" data-height="1920">'+''.join(parts)+f'<audio id="voice" src="assets/narracao.wav" data-start="0" data-duration="{duration:.6f}" data-track-index="1"></audio><img id="host" class="clip" src="{paths[frames[0]]}" data-start="0" data-duration="{duration:.6f}" data-track-index="3"><div id="caption"></div></div><script>'
    page+='const scenes='+dump(data)+';const frames='+dump(frames)+';const paths='+dump(paths)+';const captions='+dump(plan.get('captions',[]))+';'
    page+=r'''
    const fontStyle=document.createElement('style');fontStyle.textContent=(scenes[0].css.match(/@font-face\s*\{[^}]*\}/g)||[]).join('\n');document.head.append(fontStyle);
    const tl=gsap.timeline({paused:true}), host=document.querySelector('#host'), cap=document.querySelector('#caption');
    Object.values(paths).forEach(src=>{const img=new Image();img.src=src});
    scenes.forEach((s,i)=>{const el=document.querySelector('#scene'+(i+1));const sh=el.attachShadow({mode:'open'});sh.innerHTML='<style>'+s.css.replace(':root',':host')+'</style>'+s.article;
    const text=sh.querySelector('.text');const photos=sh.querySelectorAll('figure,.photo');const d=s.end-s.start;
    if(text)tl.fromTo(text,{opacity:0},{opacity:1,duration:Math.min(.24,d/4),ease:'power2.out'},s.start);
    if(photos.length)tl.fromTo(photos,{opacity:.72},{opacity:1,duration:Math.min(.4,d/3),ease:'none'},s.start);
    });
    const p={t:0};function seek(){const t=p.t;scenes.forEach((s,i)=>{document.querySelector('#scene'+(i+1)).style.visibility=t>=s.start&&t<s.end?'visible':'hidden'});const id=frames[Math.min(frames.length-1,Math.floor(t*12))];const src=paths[id];if(host.getAttribute('src')!==src)host.setAttribute('src',src);host.style.transform='translateY('+Math.round(Math.sin(t*3)*3)+'px)';const c=captions.find(x=>x.start<=t&&t<x.end);cap.textContent=c?c.text:'';}
    tl.to(p,{t:DURATION,duration:DURATION,ease:'none',onUpdate:seek},0);seek();window.__timelines={main:tl};
    </script></body></html>'''.replace('DURATION',str(duration))
    (out/'index.html').write_text(page,encoding='utf-8')
    write(out/'meta.json',{'id':'lierson-reel','name':brief['topic']})
    write(out/'motion-report.json',{'duration':duration,'sceneTiming':'manual' if timing else 'estimated_equal','lipSync':'viseme_cues_plus_rms' if cues else 'rms_preview_only','finalApproved':False,'characterRequired':True,'scenes':scenes,'spriteIds':ids,'captionCount':len(plan.get('captions',[])),'reviewRequired':['sincronia com narração','expressões','áreas seguras','legendas','autoria','exportação e revisão humana']})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('slides',type=Path);p.add_argument('audio',type=Path);p.add_argument('sprites',type=Path);p.add_argument('output',type=Path);p.add_argument('--timing',type=Path);p.add_argument('--gsap',type=Path,default=Path.home()/'RAIZ-STUDIO/engine/node_modules/gsap/dist/gsap.min.js');a=p.parse_args()
    build(a.slides,a.audio,a.sprites,a.output,a.gsap,a.timing)

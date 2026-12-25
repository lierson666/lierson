"""Gera prompts locais Midjourney, sem rede e sem geração paga."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PRESETS={
'bauhaus':'brutalist Bauhaus photomontage, coarse black and white halftone photographs cut by hand with scissors, hard geometric circles, bars and quarter arcs, heavy raw concrete mass, misregistered offset ink, strict asymmetric grid',
'pecas':'brutalist Bauhaus paper cut-outs, coarse black and white halftone photographs cut by hand with scissors, visible white cut edge, misregistered offset ink, every piece fully separated with wide empty space around it, nothing overlapping, nothing cropped, top view, flat plain white seamless background, no shadow',
'metafora':'conceptual editorial still life, one visual metaphor, intentional negative space',
'colagem':'analog cut-paper collage, offset ink, restrained photocopy grain',
'textura':'close-up concrete and paper material, subtle analog print texture',
'humor':'bold black ink editorial cartoon of a fictional object, vintage halftone print',
'arquitetura':'abstract Brazilian modernist concrete volumes, contemplative architectural study',
'comida':'clearly stylized editorial food illustration, not documentary photography'
}
RATIOS={'reel':'9:16','feed':'4:5','insert':'1:1','horizontal':'16:9'}
def make(subject,preset,fmt,accent=False):
    brand=json.loads((ROOT/'brand.json').read_text())
    c=brand['colors']
    color=f', one restrained burnt orange accent ({c["accent"]})' if accent else ''
    return f'{subject.strip()}, {PRESETS[preset]}, Brazilian modernist editorial art direction, São Paulo material culture, sophisticated provocative visual poetry, high contrast monochrome ink and warm paper{color}, intentional composition, no generic AI decoration --ar {RATIOS[fmt]} --no text, watermark, logo'
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('subject');p.add_argument('--preset',choices=PRESETS,default='metafora');p.add_argument('--format',choices=RATIOS,default='insert');p.add_argument('--accent',action='store_true');p.add_argument('--out',type=Path);a=p.parse_args()
    prompt=make(a.subject,a.preset,a.format,a.accent)
    if a.out:
        a.out.mkdir(parents=True,exist_ok=True)
        (a.out/'midjourney-prompt.txt').write_text(prompt+'\n')
        (a.out/'midjourney-prompt.json').write_text(json.dumps({'prompt':prompt,'preset':a.preset,'format':a.format,'status':'awaiting_manual_generation','provider':'Midjourney','generated':False},ensure_ascii=False,indent=2)+'\n')
    print(prompt)

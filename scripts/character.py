"""Extrai as 3 folhas oficiais RGB em sprites RGBA, sem alterar os originais."""
import argparse, json, re, unicodedata
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
LABELS=json.loads("[[\"neutro_serio\",\"fala_dentes_lingua\",\"neutro_desconfiado\",\"fala_o_pequeno\",\"olhar_lateral\",\"sorriso_irônico\",\"fala_e_dentes\",\"fala_o_medio\",\"surpresa_boca_aberta\",\"serio\",\"neutro_firme\",\"neutro_olhar_fixo\",\"sorriso_discreto\",\"sorriso_cumplice\",\"fala_a_medio\",\"sobrancelha_tensa\",\"fala_a_aberto\",\"fala_e_medio\",\"desconfiado\",\"fala_e_sorrindo\",\"grito\",\"sorriso_de_canto\",\"surpresa_fala\",\"gargalhada_olhos_fechados\",\"grito_surpreso\",\"fala_dentes\",\"espanto_sorrindo\",\"irritado\",\"grito_raiva\",\"fala_piscando\",\"olhar_de_canto\",\"fala_o_piscando\",\"sorriso_dentes_olhos_fechados\",\"risada\",\"espanto_o\",\"espanto_o_piscando\",\"cumplice\",\"neutro_reflexivo\",\"surpresa_alegre\",\"sorriso_satisfeito\",\"fala_o_lateral\",\"risada_dentes\",\"gargalhada\",\"irritado_fala_o\",\"choque_o\"],[\"neutro\",\"piscar\",\"fala_u\",\"serio\",\"sorriso\",\"irritado\",\"sorriso_contido\",\"fala_ch\",\"fala_e\",\"neutro_firme\",\"desconfiado\",\"sorriso_piscando\",\"tenso\",\"fala_o\",\"fala_a\",\"sorriso_cumplice\",\"sorriso_lateral\",\"irritado_fechado\",\"fala_o_irritado\",\"sorriso_irônico\",\"fala_a_olhos_fechados\",\"fala_a_dentes\",\"fala_e_aberto\",\"fala_o_estreito\",\"sorriso_de_canto\",\"espanto_a\",\"risada_olhos_fechados\",\"risada_piscando\",\"serio_lateral\",\"grito_piscando\",\"piscar_firme\",\"fala_a_forte\",\"gargalhada\",\"fala_a_piscando\",\"espanto_a_aberto\",\"grito\",\"fala_u_lateral\",\"fala_a_irritado\",\"grito_lateral\",\"grito_surpreso\",\"fala_a_piscando\",\"sorriso_dentes\",\"risada\",\"grito_dentes\",\"fala_a_aberto\"],[\"fala_e_sorrindo\",\"neutro_firme\",\"neutro\",\"sorriso_contido\",\"sorriso_cumplice\",\"fala_o_medio\",\"olhar_lateral\",\"sorriso\",\"fala_a\",\"neutro_serio\",\"irritado\",\"sorriso_piscando\",\"sorriso_lateral\",\"olhar_para_cima\",\"fala_u\",\"serio_lateral\",\"sorriso_dentes\",\"sorriso_discreto\",\"fala_a_medio\",\"fala_a_aberto\",\"fala_a_surpreso\",\"fala_a_sorrindo\",\"fala_e_dentes\",\"fala_o_pequeno\",\"fala_a_lateral\",\"fala_o_irritado\",\"risada\",\"desconfiado\",\"fala_e_piscando\",\"olhar_para_cima\",\"fala_o\",\"espanto_o\",\"fala_a_piscando\",\"gargalhada\",\"fala_e_lateral\",\"choque_o\",\"fala_o_forte\",\"grito\",\"grito_piscando\",\"grito_irritado\",\"surpresa_dentes\",\"fala_a_forte\",\"gargalhada_olhos_fechados\",\"risada_aberta\",\"surpresa_alegre\"]]")
def slug(s):
    return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def mask_for(im):
    a=np.asarray(im.convert('RGB')).astype(np.int16)
    return (a.max(2)-a.min(2)>25)|(a.max(2)<145)
def cuts(pr, count, ideal):
    out=[0]
    for x in ideal:
        lo=max(out[-1]+1,int(x-65)); hi=min(len(pr),int(x+65))
        out.append(lo+int(np.argmin(pr[lo:hi])))
    return out+[len(pr)]
def extract(src,out):
    out.mkdir(parents=True,exist_ok=True)
    files=sorted(src.glob('LIERSON-CHARCATERSHEET-*.png'))
    if len(files)!=3: raise ValueError('Esperadas 3 folhas oficiais.')
    catalog=[]
    for sheet,f in enumerate(files,1):
        im=Image.open(f).convert('RGB'); w,h=im.size; fg=mask_for(im)
        # Folhas reais: 9 colunas, 5 linhas; última coluna tem margem maior.
        ys=cuts(fg.sum(1),5,[h*x/700 for x in (139,275,412,550)])
        for row in range(5):
            band=fg[ys[row]:ys[row+1]]
            xs=cuts(band.sum(0),9,[w*x/929 for x in (108,208,308,408,508,608,708,808)])
            for col in range(9):
                box=(xs[col],ys[row],xs[col+1],ys[row+1])
                crop=im.crop(box)
                core=Image.fromarray((mask_for(crop)*255).astype('uint8'))
                core=core.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
                # Seleciona silhueta e preenche olhos/dentes e outros vazios internos.
                core=ImageOps_expand(core)
                ImageDraw.floodfill(core,(0,0),128,thresh=0)
                ar=np.asarray(core)
                filled=Image.fromarray(np.where(ar==128,0,255).astype('uint8')).crop((1,1,core.width-1,core.height-1))
                # Remove ilhas desconectadas de outras cabeças ou resíduos.
                pts=np.argwhere(np.asarray(filled)>0)
                if not len(pts): raise ValueError('Máscara vazia')
                y,x=pts[np.argmin((pts[:,0]-filled.height/2)**2+(pts[:,1]-filled.width/2)**2)]
                ImageDraw.floodfill(filled,(int(x),int(y)),128,thresh=0)
                filled=Image.fromarray(np.where(np.asarray(filled)==128,255,0).astype('uint8'))
                bbox=filled.getbbox()
                if not bbox: raise ValueError(f'Sprite vazio {sheet}/{row}/{col}')
                # Adiciona margem antes de reconstruir o contorno branco, evitando cortes.
                face=crop.convert('RGBA'); face.putalpha(filled); face=face.crop(bbox)
                factor=0.70
                face=face.resize((round(face.width*factor),round(face.height*factor)),Image.Resampling.LANCZOS)
                canvas=Image.new('RGBA',(640,640)); canvas.alpha_composite(face,((640-face.width)//2,50))
                outline=canvas.getchannel('A').filter(ImageFilter.MaxFilter(17))
                sticker=Image.new('RGBA',canvas.size,'#FFFFFF'); sticker.putalpha(outline); sticker.alpha_composite(canvas)
                label=slug(LABELS[sheet-1][row*9+col]); ident=f'f{sheet}_r{row+1:02d}_c{col+1:02d}'
                name=f'{ident}_{label}.png'; sticker.save(out/name,compress_level=2)
                catalog.append({'id':ident,'expression':label,'file':name,'sheet':sheet,'row':row+1,'column':col+1,'anchor':[320,50],'canvas':[640,640],'sourceBox':list(box),'mode':'speech' if label.startswith('fala') else 'reaction'})
    (out/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
    for sheet in range(1,4):
        preview=Image.new('RGB',(9*144,5*165),'#353535'); draw=ImageDraw.Draw(preview)
        for i,e in enumerate(x for x in catalog if x['sheet']==sheet):
            im=Image.open(out/e['file']); im.thumbnail((144,144)); x=i%9*144;y=i//9*165
            preview.paste(im,(x,y),im); draw.text((x+4,y+143),e['id'],fill='white')
        preview.save(out/f'preview-{sheet}.jpg',quality=85)
    return catalog
def ImageOps_expand(im):
    result=Image.new('L',(im.width+2,im.height+2),0); result.paste(im,(1,1)); return result
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('output',type=Path); a=p.parse_args()
    print(f'{len(extract(a.source,a.output))} sprites extraídos.')

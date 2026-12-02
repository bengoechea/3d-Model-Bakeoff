# composite + silhouette metrics (VM: numpy + PIL). usage: compose.py LANE TAG [mask_suffix]
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw
L, TAG = sys.argv[1], sys.argv[2]
PK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(L))), 'Feynman 3D Rebuild Baton')
files = {'front-classroom': '01-fitting-photos/front-classroom.png', 'profile-forest': '01-fitting-photos/profile-forest.webp',
         'profile-large': '01-fitting-photos/profile-large.webp', 'tv-threequarter-left-1983': '01-fitting-photos/tv-threequarter-left-1983.webp',
         'threequarter-classroom': '02-reserved-review-photos/threequarter-classroom.jpg', 'lecture-hall-profile': '02-reserved-review-photos/lecture-hall-profile.png',
         'tv-front-1983': '03-supplemental-photos/tv-front-1983.jpg', 'front-older-hand': '03-supplemental-photos/front-older-hand.jpg'}
ANN = json.load(open(os.path.join(L, 'data/fit_annotations.json')))
extra = os.path.join(L, 'data/review_annotations.json')
if os.path.exists(extra): ANN.update(json.load(open(extra)))
CJ = json.load(open(os.path.join(L, 'data', f'cams_{TAG}.json')))
TH = 330
rows = []; metrics = {}
for vn, c in CJ['cams'].items():
    x0, y0, x1, y1 = c['crop']; sc = c['scale']
    ph = Image.open(os.path.join(PK, files[vn])).convert('RGB').crop((x0, y0, x1, y1))
    ph = ph.resize((int((x1-x0)*sc), int((y1-y0)*sc)), Image.LANCZOS)
    rp = os.path.join(L, 'renders', f'{TAG}_{vn}.png')
    if not os.path.exists(rp): continue
    rd = Image.open(rp).convert('RGBA')
    mp = os.path.join(L, 'renders', f'{TAG}_{vn}_mask.png')
    al = np.array(Image.open(mp).convert('RGBA'))[:, :, 3] if os.path.exists(mp) else np.array(rd)[:, :, 3]
    mask = al > 127
    er = mask.copy(); er[1:] &= mask[:-1]; er[:-1] &= mask[1:]; er[:, 1:] &= mask[:, :-1]; er[:, :-1] &= mask[:, 1:]
    bd = mask & ~er; by, bx = np.nonzero(bd); B = np.stack([bx, by], 1).astype(float)
    gray = Image.new('RGBA', rd.size, (120, 120, 125, 255)); gray.alpha_composite(rd); model = gray.convert('RGB')
    ov = Image.blend(ph, model, 0.5); d = ImageDraw.Draw(ov); dp = ImageDraw.Draw(ph)
    for (u, v) in B[::2]: d.point((u, v), fill=(255, 40, 40))
    segm = {}
    for cont in ANN.get(vn, {}).get('contours', []):
        for s in cont['segments']:
            pts = (np.array(s['pixels'], float)-[x0, y0])*sc
            if len(B):
                dd = np.sqrt(((pts[:, None, :]-B[None])**2).sum(-1)).min(1)/sc
                ix = np.clip(pts.astype(int), 0, [mask.shape[1]-1, mask.shape[0]-1])
                inside = mask[ix[:, 1], ix[:, 0]]
                sd = np.where(inside, dd, -dd)
                segm[s['part']] = dict(mean_signed=round(float(sd.mean()), 2), mean_abs=round(float(dd.mean()), 2), max_abs=round(float(dd.max()), 2), n=len(pts))
            d.line([tuple(p) for p in pts], fill=(40, 255, 40), width=1)
    for k, pe in c['pins'].items():
        ox, oy = (np.array(pe['obs'])-[x0, y0])*sc; mx, my = (np.array(pe['model'])-[x0, y0])*sc
        d.line([ox-5, oy, ox+5, oy], fill=(255, 255, 0)); d.line([ox, oy-5, ox, oy+5], fill=(255, 255, 0))
        d.ellipse([mx-3, my-3, mx+3, my+3], outline=(0, 220, 255))
    metrics[vn] = dict(contours=segm, pins={k: round(v['err'], 2) for k, v in c['pins'].items()}, rms_w=round(c['rms_w'], 2),
                       crop=c['crop'], scale=sc, cam=c['params'])
    tiles = [ph, model, ov]
    tiles = [t.resize((int(t.width*TH/t.height), TH), Image.LANCZOS) for t in tiles]
    row = Image.new('RGB', (sum(t.width for t in tiles)+8, TH), (0, 0, 0)); X = 0
    for t in tiles: row.paste(t, (X, 0)); X += t.width+4
    ImageDraw.Draw(row).text((4, 4), f'{TAG} {vn}', fill=(255, 255, 0))
    rows.append(row)
Wd = max(r.width for r in rows); out = Image.new('RGB', (Wd, sum(r.height for r in rows)+4*len(rows)))
Y = 0
for r in rows: out.paste(r, (0, Y)); Y += r.height+4
if out.width > 1400: out = out.resize((1400, int(out.height*1400/out.width)), Image.LANCZOS)
out.save(os.path.join(L, 'renders', f'cycle_{TAG}_composite.jpg'), quality=86)
json.dump(metrics, open(os.path.join(L, 'data', f'metrics_{TAG}.json'), 'w'), indent=1)
for vn, m in metrics.items():
    print(vn, 'rms_w', m['rms_w'], 'pins', m['pins'])
    for k, v in m['contours'].items(): print('   ', k, v)
print('composite', out.size)

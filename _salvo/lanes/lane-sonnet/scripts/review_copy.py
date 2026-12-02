# Review Sonnet handoff: photo | opaque model | edge overlay + traced-contour silhouette distances. usage: review_sonnet.py LANE ROUND(e.g. 01)
import json, sys, os, numpy as np
from PIL import Image, ImageDraw
L, R = sys.argv[1], sys.argv[2]
S = os.path.join(os.path.dirname(L), 'lane-sonnet'); PK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(L))), 'Feynman 3D Rebuild Baton')
ph = json.load(open(os.path.join(S, 'scripts/photos.json'))); ANN = json.load(open(os.path.join(L, 'data/fit_annotations.json')))
ids = {'front': 'front-classroom', 'profile_large': 'profile-large', 'profile_forest': 'profile-forest', 'tv_left': 'tv-threequarter-left-1983'}
fd = {'front-classroom': '01-fitting-photos/front-classroom.png', 'profile-large': '01-fitting-photos/profile-large.webp', 'profile-forest': '01-fitting-photos/profile-forest.webp', 'tv-threequarter-left-1983': '01-fitting-photos/tv-threequarter-left-1983.webp'}
TH = 330; rows = []; M = {}
for v, an in ids.items():
    b = ph[v]['box']; k = ph[v]['k']
    p = Image.open(os.path.join(PK, fd[an])).convert('RGB').crop(b); p = p.resize((int((b[2]-b[0])*k), int((b[3]-b[1])*k)), Image.LANCZOS)
    rd = Image.open(os.path.join(S, f'renders/h{R}_{v}_clay.png')).convert('RGBA').resize(p.size)
    al = np.array(rd)[:, :, 3] > 127
    er = al.copy(); er[1:] &= al[:-1]; er[:-1] &= al[1:]; er[:, 1:] &= al[:, :-1]; er[:, :-1] &= al[:, 1:]
    by, bx = np.nonzero(al & ~er); B = np.stack([bx, by], 1).astype(float)
    g = Image.new('RGBA', rd.size, (120, 120, 125, 255)); g.alpha_composite(rd); mo = g.convert('RGB')
    ov = p.copy(); d = ImageDraw.Draw(ov)
    for (x, y) in B[::2]: d.point((x, y), fill=(255, 40, 40))
    seg = {}
    for c in ANN[an]['contours']:
        for s in c['segments']:
            pts = (np.array(s['pixels'], float)-b[:2])*k
            dd = np.sqrt(((pts[:, None]-B[None])**2).sum(-1)).min(1)/k
            ix = np.clip(pts.astype(int), 0, [al.shape[1]-1, al.shape[0]-1]); ins = al[ix[:, 1], ix[:, 0]]
            sd = np.where(ins, dd, -dd); n = len(sd); th = [sd[:n//3].mean(), sd[n//3:2*n//3].mean(), sd[2*n//3:].mean()]
            seg[s['part']] = dict(mean_signed=round(float(sd.mean()), 1), mean_abs=round(float(dd.mean()), 1), max=round(float(dd.max()), 1), thirds=[round(float(t), 1) for t in th])
            d.line([tuple(q) for q in pts], fill=(40, 255, 40), width=2)
    M[an] = seg
    t = [x.resize((int(x.width*TH/x.height), TH), Image.LANCZOS) for x in (p, mo, ov)]
    row = Image.new('RGB', (sum(x.width for x in t)+8, TH)); X = 0
    for x in t: row.paste(x, (X, 0)); X += x.width+4
    ImageDraw.Draw(row).text((4, 4), f'h{R} {v}', fill=(255, 255, 0)); rows.append(row)
W = max(r.width for r in rows); o = Image.new('RGB', (W, sum(r.height+4 for r in rows))); Y = 0
for r in rows: o.paste(r, (0, Y)); Y += r.height+4
o.thumbnail((1400, 1400)); o.save(os.path.join(S, 'review', f'h{R}_matched_review.jpg'), quality=86)
# standard views strip
st = [f'h{R}_std_front_clay.png', f'h{R}_std_front_smile_clay.png', f'h{R}_std_threequarter_clay.png', f'h{R}_std_profile_right_clay.png', f'h{R}_std_profile_left_clay.png']
ims = []
for f in st:
    rd = Image.open(os.path.join(S, 'renders', f)).convert('RGBA'); g = Image.new('RGBA', rd.size, (120, 120, 125, 255)); g.alpha_composite(rd); ims.append(g.convert('RGB').resize((280, 280)))
o2 = Image.new('RGB', (280*5, 280)); [o2.paste(im, (i*280, 0)) for i, im in enumerate(ims)]; o2.save(os.path.join(S, 'review', f'h{R}_std_views.jpg'), quality=86)
json.dump(M, open(os.path.join(S, 'review', f'h{R}_contour_metrics.json'), 'w'), indent=1)
for a, s in M.items():
    print(a); [print('  ', kk, vv) for kk, vv in s.items()]

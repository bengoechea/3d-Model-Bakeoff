# python3 compare.py RENDER.png OUT.jpg PHOTO
# photo: original 1560x2152 front-classroom; resized to 780x1076 to match render px grid.
import cv2, numpy as np, sys, json
render_p, out_p = sys.argv[1], sys.argv[2]
photo_p = sys.argv[3] if len(sys.argv) > 3 else "/Users/kenbengoetxea/Project Management/Core-Functions/3D-Model-Bakeoff/Feynman 3D Rebuild Baton/01-fitting-photos/front-classroom.png"
ph = cv2.imread(photo_p, cv2.IMREAD_COLOR)
ph = cv2.resize(ph, (780, 1076), interpolation=cv2.INTER_AREA)
rd = cv2.imread(render_p, cv2.IMREAD_UNCHANGED)
alpha = rd[:, :, 3]
rgb = rd[:, :, :3].astype(np.float32)
white = np.full_like(rgb, 255)
a = (alpha.astype(np.float32) / 255.0)[..., None]
model_only = (rgb * a + white * (1 - a)).astype(np.uint8)
edges = cv2.Canny((alpha > 127).astype(np.uint8) * 255, 60, 150)
ov = ph.copy().astype(np.float32)
ov = ov * 0.5 + 127 * 0.5
ov[edges > 0] = (0, 0, 255)
ov = ov.astype(np.uint8)
r0, r1, c0, c1 = 20, 420, 200, 560
crop = lambda im: cv2.resize(im[r0:r1, c0:c1], None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
panels = [crop(ph), crop(model_only), crop(ov)]
for p, t in zip(panels, ["photo", "model only", "overlay"]):
    cv2.putText(p, t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
cv2.imwrite(out_p, np.hstack(panels), [cv2.IMWRITE_JPEG_QUALITY, 88])
print("crop_px", c1 - c0, "x", r1 - r0, "(render-half px; photo px = 2x)")

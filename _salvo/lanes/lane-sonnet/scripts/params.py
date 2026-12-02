# Parameter tables for the Feynman head loft. Face frame: x (+ = character's left = image-right in front view),
# f = forward (face points -Y in Blender), z up, metres. Origin: ear-canal depth, eye-line height, midline.
import numpy as np
VERSION = "c01"
# --- midline/section tables, ascending z.  columns: z, F(front), B(back), W(half width), n(superellipse)
# cranium above Z_ELL is an ellipsoid cap using values at Z_ELL
Z_ELL = 0.060; Z_TOP = 0.125
SECT = np.array([
 # z      F       B       W       n
 [-0.400, 0.105, 0.100, 0.205, 2.6],
 [-0.330, 0.100, 0.095, 0.205, 2.5],
 [-0.280, 0.092, 0.088, 0.185, 2.4],
 [-0.240, 0.078, 0.075, 0.120, 2.3],
 [-0.210, 0.062, 0.058, 0.074, 2.2],
 [-0.170, 0.054, 0.052, 0.056, 2.1],
 [-0.130, 0.052, 0.052, 0.056, 2.1],
 [-0.112, 0.070, 0.058, 0.040, 2.2],
 [-0.1028,0.1045,0.062, 0.028, 2.3],
 [-0.0876,0.1175,0.068, 0.043, 2.4],
 [-0.0777,0.1150,0.074, 0.050, 2.5],
 [-0.0692,0.1175,0.080, 0.0525, 2.5],
 [-0.0639,0.1145,0.082, 0.0535, 2.5],
 [-0.0511,0.1259,0.086, 0.0540, 2.5],
 [-0.0447,0.1267,0.088, 0.0515, 2.5],
 [-0.020, 0.1220,0.090, 0.0515, 2.5],
 [ 0.000, 0.1235,0.092, 0.0640,2.5],
 [ 0.022, 0.1265,0.092, 0.0700, 2.4],
 [ 0.040, 0.1245,0.090, 0.0775,2.3],
 [ 0.060, 0.1210,0.087, 0.0765,2.2],
])
# --- features: dict(kind, ...). 'g' gaussian along normal (or 'f' = along forward); 'path' = polyline groove/ridge.
# centre=(x,f,z); r=(rx,rf,rz); amp metres (+ out); mirror=True duplicates at -x
FEATURES = [
 # nose: handled specially via NOSE table (absolute forward profile)
 dict(name="brow_ridge", kind="path", pts=[(0.006,0.126,0.0165),(0.025,0.1235,0.019),(0.045,0.112,0.0185),(0.062,0.095,0.0135)], r=0.0075, amp=0.0035, mirror=True),
 dict(name="orbit_L", kind="g", c=(0.0325,0.115,0.0), r=(0.024,0.02,0.016), amp=-0.0045, mirror=True),
 dict(name="eye_aperture", kind="ap", c=(0.0325,0.112,0.0), a=0.0150, b=0.0052, depth=0.011, mirror=True),
 dict(name="cheekbone", kind="g", c=(0.046,0.098,-0.022), r=(0.020,0.03,0.018), amp=0.0035, mirror=True),
 dict(name="cheek_hollow", kind="g", c=(0.043,0.095,-0.058), r=(0.018,0.03,0.016), amp=-0.0045, mirror=True),
 dict(name="upper_lip", kind="g", c=(0.0,0.1255,-0.0575), r=(0.016,0.02,0.0065), amp=0.0035, mirror=False),
 dict(name="lower_lip", kind="g", c=(0.0,0.1225,-0.0722), r=(0.018,0.02,0.0065), amp=0.0045, mirror=False),
 dict(name="lip_seam", kind="path", pts=[(-0.028,0.114,-0.0645),(-0.014,0.1215,-0.0662),(0,0.1225,-0.0665),(0.014,0.1215,-0.0662),(0.028,0.114,-0.0645)], r=0.0012, amp=-0.0030, mirror=False),
 dict(name="mentolabial", kind="g", c=(0.0,0.119,-0.0790), r=(0.016,0.02,0.0035), amp=-0.0032, mirror=False),
 dict(name="pogonion", kind="g", c=(0.0,0.1215,-0.0895), r=(0.016,0.02,0.011), amp=0.0055, mirror=False),
 dict(name="philtrum", kind="g", c=(0.0,0.126,-0.053), r=(0.0035,0.02,0.007), amp=-0.0018, mirror=False),
 dict(name="nasolabial", kind="path", pts=[(0.019,0.118,-0.040),(0.028,0.113,-0.052),(0.037,0.106,-0.064)], r=0.0035, amp=-0.0030, mirror=True),
 dict(name="jowl", kind="g", c=(0.046,0.075,-0.088), r=(0.014,0.03,0.014), amp=0.0020, mirror=True),
 dict(name="temple", kind="g", c=(0.074,0.060,0.038), r=(0.01,0.03,0.016), amp=-0.0030, mirror=True),
 dict(name="eyebag", kind="g", c=(0.0325,0.112,-0.014), r=(0.016,0.02,0.0045), amp=0.0020, mirror=True),
 dict(name="forehead_lines", kind="path", pts=[(-0.03,0.123,0.050),(0,0.1245,0.052),(0.03,0.1235,0.050)], r=0.0012, amp=-0.0007, mirror=False),
]
# nose absolute forward profile of dorsum (z -> F) and width
NOSE_F  = np.array([[-0.0455,0.1267],[-0.0435,0.1345],[-0.0405,0.1385],[-0.0350,0.1405],[-0.0320,0.1392],[-0.0200,0.1325],[-0.0100,0.1285],[0.0,0.1247],[0.010,0.1255]])
NOSE_WX = np.array([[-0.0455,0.017],[-0.0435,0.018],[-0.038,0.0155],[-0.0320,0.0125],[-0.0200,0.0105],[-0.0100,0.0085],[0.0,0.0065],[0.010,0.006]])
ALA = dict(c=(0.0185,0.1245,-0.0385), r=(0.0060,0.012,0.0060), amp=0.0030)
NOSTRIL = dict(c=(0.0090,0.1330,-0.0430), r=(0.0055,0.009,0.0035), amp=-0.0045)
EYE = dict(c=(0.0325,0.0925,0.0), R=0.0125)
EAR = dict(x=0.0745, f=-0.004, z=-0.014, h=0.060, w=0.032, thick=0.008, flare=0.020)
NECK_TWIST = 0.0

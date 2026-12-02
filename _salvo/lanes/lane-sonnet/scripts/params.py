# Parameter tables for the Feynman head loft. Face frame: x (+ = character's left = image-right in front view),
# f = forward (face points -Y in Blender), z up, metres. Origin: ear-canal depth, eye-line height, midline.
import numpy as np
VERSION = "c04"
# --- midline/section tables, ascending z.  columns: z, F(front), B(back), W(half width), n(superellipse)
# cranium above Z_ELL is an ellipsoid cap using values at Z_ELL
Z_ELL = 0.060; Z_TOP = 0.125
SECT = np.array([
 # z      F       B       W       n       Ws
 [-0.400, 0.105, 0.100, 0.205, 2.6, 0.205],
 [-0.310, 0.100, 0.095, 0.205, 2.5, 0.205],
 [-0.260, 0.092, 0.088, 0.185, 2.4, 0.185],
 [-0.205, 0.074, 0.070, 0.095, 2.3, 0.095],
 [-0.185, 0.068, 0.064, 0.068, 2.2, 0.068],
 [-0.170, 0.064, 0.062, 0.060, 2.1, 0.060],
 [-0.130, 0.062, 0.062, 0.057, 2.1, 0.057],
 [-0.118, 0.066, 0.062, 0.056, 2.1, 0.056],
 [-0.112, 0.078, 0.062, 0.050, 2.2, 0.050],
 [-0.1065, 0.1040, 0.062, 0.034, 2.3, 0.038],
 [-0.0876, 0.1175, 0.068, 0.050, 2.4, 0.053],
 [-0.0777, 0.1150, 0.074, 0.052, 2.5, 0.054],
 [-0.0692, 0.1175, 0.080, 0.056, 2.5, 0.058],
 [-0.0639, 0.1145, 0.082, 0.058, 2.5, 0.061],
 [-0.0511, 0.1259, 0.086, 0.059, 2.5, 0.062],
 [-0.0447, 0.1267, 0.088, 0.059, 2.5, 0.063],
 [-0.020, 0.1220, 0.090, 0.059, 2.5, 0.068],
 [ 0.000, 0.1235, 0.092, 0.066, 2.5, 0.0745],
 [ 0.022, 0.1240, 0.092, 0.070, 2.4, 0.0745],
 [ 0.040, 0.1255, 0.090, 0.0775, 2.3, 0.0775],
 [ 0.060, 0.1220, 0.087, 0.0765, 2.2, 0.0765],
])
# --- features: dict(kind, ...). 'g' gaussian along normal (or 'f' = along forward); 'path' = polyline groove/ridge.
# centre=(x,f,z); r=(rx,rf,rz); amp metres (+ out); mirror=True duplicates at -x
FEATURES = [
 # nose: handled specially via NOSE table (absolute forward profile)
 dict(name="brow_ridge", kind="path", pts=[(0.006,0.1235,0.0165),(0.025,0.1235,0.019),(0.045,0.112,0.0185),(0.062,0.095,0.0135)], r=0.0075, amp=0.0048, mirror=True),
 dict(name="orbit_L", kind="g", c=(0.0325,0.115,0.0), r=(0.024,0.02,0.016), amp=-0.0080, mirror=True),
 dict(name="eye_aperture", kind="ap", c=(0.0325,0.112,0.0), a=0.0145, b=0.0036, depth=0.011, mirror=True),
 dict(name="cheekbone", kind="g", c=(0.054,0.092,-0.022), r=(0.020,0.03,0.018), amp=0.0035, mirror=True),
 dict(name="cheek_hollow", kind="g", c=(0.050,0.090,-0.058), r=(0.018,0.03,0.016), amp=-0.0045, mirror=True),
 dict(name="upper_lip", kind="g", c=(0.0,0.1255,-0.0545), r=(0.016,0.02,0.0065), amp=0.0035, mirror=False),
 dict(name="lower_lip", kind="g", c=(0.0,0.1225,-0.0692), r=(0.018,0.02,0.0065), amp=0.0045, mirror=False),
 dict(name="lip_seam", kind="path", pts=[(-0.028,0.114,-0.0615),(-0.014,0.1215,-0.0632),(0,0.1225,-0.0635),(0.014,0.1215,-0.0632),(0.028,0.114,-0.0615)], r=0.0012, amp=-0.0030, mirror=False),
 dict(name="mentolabial", kind="g", c=(0.0,0.119,-0.0780), r=(0.016,0.02,0.0035), amp=-0.0032, mirror=False),
 dict(name="pogonion", kind="g", c=(0.0,0.1215,-0.0895), r=(0.016,0.02,0.011), amp=0.0055, mirror=False),
 dict(name="philtrum", kind="g", c=(0.0,0.126,-0.053), r=(0.0035,0.02,0.007), amp=-0.0018, mirror=False),
 dict(name="nasolabial", kind="path", pts=[(0.019,0.118,-0.040),(0.028,0.113,-0.052),(0.037,0.106,-0.064)], r=0.0035, amp=-0.0030, mirror=True),
 dict(name="cheek_L_full", kind="g", c=(0.058,0.07,-0.040), r=(0.016,0.045,0.032), amp=-0.0040, mirror=False),
 dict(name="jowl", kind="g", c=(0.049,0.075,-0.088), r=(0.014,0.03,0.014), amp=0.0020, mirror=True),
 dict(name="temple", kind="g", c=(0.074,0.060,0.038), r=(0.01,0.03,0.016), amp=-0.0030, mirror=True),
 dict(name="eyebag", kind="g", c=(0.0325,0.112,-0.0125), r=(0.016,0.02,0.0045), amp=0.0035, mirror=True),
 dict(name="lid_crease", kind="path", pts=[(0.017,0.1115,0.0078),(0.032,0.1135,0.0105),(0.047,0.106,0.0078)], r=0.0010, amp=-0.0026, mirror=True),
 dict(name="lid_fold", kind="g", c=(0.044,0.100,0.0115), r=(0.014,0.02,0.0050), amp=0.0035, mirror=True),
 dict(name="brow_lat", kind="path", pts=[(0.026,0.1230,0.0215),(0.044,0.1120,0.0215),(0.062,0.0950,0.0165)], r=0.0090, amp=0.0026, mirror=True),
 dict(name="alar_crease", kind="path", pts=[(0.0235,0.1180,-0.0340),(0.0255,0.1160,-0.0400),(0.0215,0.1190,-0.0465)], r=0.0018, amp=-0.0030, mirror=True),
 dict(name="crow1", kind="path", pts=[(0.050,0.103,0.0005),(0.062,0.090,0.0045)], r=0.0010, amp=-0.0012, mirror=True),
 dict(name="crow2", kind="path", pts=[(0.050,0.103,-0.003),(0.062,0.090,-0.0030)], r=0.0010, amp=-0.0012, mirror=True),
 dict(name="crow3", kind="path", pts=[(0.049,0.104,-0.006),(0.060,0.092,-0.0105)], r=0.0010, amp=-0.0012, mirror=True),
 dict(name="forehead_lines", kind="path", pts=[(-0.03,0.123,0.050),(0,0.1245,0.052),(0.03,0.1235,0.050)], r=0.0012, amp=-0.0007, mirror=False),
]
# nose absolute forward profile of dorsum (z -> F) and width
NOSE_F  = np.array([[-0.0455,0.1267],[-0.0435,0.1345],[-0.0405,0.1385],[-0.0350,0.1405],[-0.0320,0.1405],[-0.0260,0.1403],[-0.0200,0.1380],[-0.0150,0.1355],[-0.0100,0.1325],[-0.0050,0.1303],[0.0,0.1287],[0.010,0.1270]])
NOSE_WX = np.array([[-0.0455,0.017],[-0.0435,0.018],[-0.038,0.0135],[-0.0320,0.0100],[-0.0200,0.0105],[-0.0100,0.0085],[0.0,0.0065],[0.010,0.006]])
ALA = dict(c=(0.0170,0.1245,-0.0385), r=(0.0060,0.012,0.0060), amp=0.0030)
NOSTRIL = dict(c=(0.0090,0.1330,-0.0430), r=(0.0055,0.009,0.0035), amp=-0.0045)
EYE = dict(c=(0.0325,0.0895,0.0), R=0.0125)
EAR = dict(x=0.0, f=-0.006, z=-0.009, h=0.062, w=0.034, thick=0.009, flare=0.016)
NECK_TWIST = 0.0

# --- expression shape keys (v=1 is the classroom smile / small jaw drop). x>0 is the character's LEFT.
SMOOTH = dict(F=1.0, B=4.0, W=3.0, Ws=4.0)
SMILE = dict(A_R=0.0095, A_L=0.0078, kx_R=0.62, kx_L=0.42, dx=0.0, cheek=0.0045, cheek_f=0.0035, lowerlid=0.0035, seam_lift=0.0045, lip_thin=0.35, lip_compress=0.30, upperlid_close=0.0010,
             crease_R=[(-0.040,0.100,-0.050),(-0.0505,0.093,-0.0585),(-0.0515,0.090,-0.0705)],
             crease_L=[(0.042,0.100,-0.0555),(0.0505,0.093,-0.0625),(0.0510,0.090,-0.0725)], crease_amp=-0.0035)
JAW = dict(angle_deg=3.0, pivot=(0.0,-0.020), z0=-0.0645, ramp=0.008)

NASOLAB = dict(pts=[(0.020,0.118,-0.040),(0.030,0.113,-0.053),(0.042,0.104,-0.062),(0.052,0.092,-0.069)], r=0.0036, amp=-0.0028)

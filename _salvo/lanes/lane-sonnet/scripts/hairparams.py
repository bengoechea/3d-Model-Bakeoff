import numpy as np
SEED = 7
HAIR = dict(
  base_th=0.007, side_mass=0.036, back_mass=0.040, crown=0.020, front=0.013,
  part_x=-0.022,                # parting: slightly to the character's right (image-left)
  n_locks=150, lock_len_side=(0.09,0.16), lock_len_back=(0.10,0.17),
  grey_frac=0.38,
)
SHIRT = dict(th=0.010, z_top=-0.150, z_bot=-0.400, v_top_w=0.058, v_bot_z=-0.318, collar_h=0.050, collar_tip=(0.092,0.056,-0.250))
COL = dict(skin=(0.50,0.31,0.24), lip=(0.42,0.17,0.15), brow=(0.07,0.055,0.045), hair_dark=(0.05,0.04,0.035), hair_grey=(0.45,0.44,0.42),
           shirt=(0.86,0.87,0.88), sclera=(0.80,0.74,0.68), iris=(0.18,0.13,0.08), pupil=(0.005,0.005,0.005))

import numpy as np, sys
sys.path.insert(0, '/home/claude/work')
from geo_lite import *
from geo_lite import _ring_area_signed, _clip_ring_rect
from scipy.integrate import quad
# 1. UTM: central meridian x=500000; y = k0 * meridian arc (numerical integral)
a, f = 6378137.0, 1/298.257223563; e2 = f*(2-f)
M = quad(lambda p: a*(1-e2)/(1-e2*np.sin(p)**2)**1.5, 0, np.radians(35.0))[0]
x, y = utm39(51.0, 35.0); print('UTM CM', x, y, 0.9996*M, 'diff mm', (y-0.9996*M)*1000)
# off-meridian: scale factor check -> distance between two close points vs geodesic (approx via local radii)
lat=35.7; d=1e-4
x1,y1=utm39(51.4,lat); x2,y2=utm39(51.4+d,lat)
N = a/np.sqrt(1-e2*np.sin(np.radians(lat))**2)
geo = N*np.cos(np.radians(lat))*np.radians(d)
k = np.hypot(x2-x1,y2-y1)/geo
# theoretical TM scale factor k = k0*(1 + (1+C)A^2/2 + ...)
A=(np.radians(51.4)-np.radians(51))*np.cos(np.radians(lat)); C=e2/(1-e2)*np.cos(np.radians(lat))**2
print('scale', k, 0.9996*(1+(1+C)*A**2/2))
# 2. square ring clipped
r=np.array([[0,0],[2,0],[2,2],[0,2],[0,0]],float)
print(_ring_area_signed(_clip_ring_rect(r,1,1,3,3)), 'expect 1')
# concave L shape area clipped
L=np.array([[0,0],[3,0],[3,1],[1,1],[1,3],[0,3],[0,0]],float)
print(abs(_ring_area_signed(_clip_ring_rect(L,0.5,0.5,2.5,2.5))),'expect',0.5*2+0.5*1.5)
# 3. grid line splitting
g=Grid(50.85,35.35,51.90,35.95,1/120)
ln=np.array([[51.0,35.5],[51.2,35.6]])
d=g.line_cell_lengths(ln); print('line split total', sum(d.values()), line_length_m(ln), len(d))

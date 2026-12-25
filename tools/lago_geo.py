"""Geometria de la escena del lago: camara, via del tren, tuneles y orbitas."""
import numpy as np
EYE = np.array([0., 7., 0.]); F = 300.; PITCH = np.radians(14.)
CP, SP = np.cos(PITCH), np.sin(PITCH)
LC, LA, LB = (-.5, 19.4), 5.5, 3.9           # lago: centro (x,z) y semiejes
def unit(v): return np.array(v, float)/np.hypot(*v)
M1, D1 = np.array([-6.1, 13.3]), unit((-1, .25))   # bocas de tunel y direccion hacia dentro
M2, D2 = np.array([6.9, 18.2]), unit((.25, 1))

def project(p):
    q = np.asarray(p, float)-EYE
    y = q[..., 1]*CP+q[..., 2]*SP; z = -q[..., 1]*SP+q[..., 2]*CP
    return 160+F*q[..., 0]/z, 100-F*y/z, z

def track(step=.05):
    """via con pasos de longitud constante: puntos, tangentes, s de cada boca"""
    c = np.array([M1+D1*3, M1+D1*1.5, M1, (-4.3, 12.6), (-2, 12.25), (1.5, 12.25), (4.3, 12.6), (6.1, 14), (6.8, 16.2), M2, M2+D2*2, M2+D2*4])
    c = np.vstack([2*c[0]-c[1], c, 2*c[-1]-c[-2]]); pts = []; ix = {}
    for i in range(1, len(c)-2):
        ix[i-1] = len(pts)
        for t in np.linspace(0, 1, 80, endpoint=False):
            a, b, d, e = c[i-1:i+3]
            pts.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    pts = np.array(pts); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    u = np.arange(0, s[-1], step); q = np.stack([np.interp(u, s, pts[:, k]) for k in (0, 1)], 1)
    tg = np.gradient(q, axis=0); tg /= np.hypot(*tg.T)[:, None]
    return q, tg, s[ix[2]], s[ix[9]], step

def orbit(k, n=256):
    a = np.arange(n)*2*np.pi/n
    return project(np.stack([LC[0]+LA*k*np.cos(a), 0*a, LC[1]+LB*k*np.sin(a)], 1))

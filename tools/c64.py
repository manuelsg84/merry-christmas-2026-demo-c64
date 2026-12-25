"""Utilidades comunes: paleta C64 (Colodore aprox.) y proyeccion de camara."""
import numpy as np
PAL = np.array([(0,0,0),(255,255,255),(129,51,56),(117,206,200),(142,60,151),(86,172,77),
 (46,44,155),(237,241,113),(142,80,41),(85,56,0),(196,108,113),(74,74,74),(123,123,123),
 (169,255,159),(112,109,235),(178,178,178)], float)
EYE = np.array([0., 2.9, 0.]); F = 300.0; PITCH = np.radians(2.3)
CP, SP = np.cos(PITCH), np.sin(PITCH)

def project(p):
    """mundo -> pixel de pantalla (320x200) y profundidad"""
    q = np.asarray(p, float) - EYE
    y = q[..., 1]*CP + q[..., 2]*SP
    z = -q[..., 1]*SP + q[..., 2]*CP
    return 160 + F*q[..., 0]/z, 100 - F*y/z, z

def ground(x, z):
    """altura del terreno: montana, colinas del fondo y suelo ondulado"""
    h = 0.05*np.sin(x*1.3+z*.7)
    dx, dz = (x+5.6), (z-16.5)
    r = np.sqrt((dx/1.05)**2 + (dz/1.35)**2)
    a = np.arctan2(dz, dx)
    ridge = 1 + .10*np.cos(5*a+.6) + .05*np.cos(11*a+2)
    h = h + 5.0*np.clip(1-r/(5.3*ridge), 0, None)**1.12
    h = h + 1.9*np.exp(-((z-31)/5)**2)*(1+.35*np.sin(x*.33+1)+.2*np.sin(x*.8))
    r2 = np.sqrt((x+13.5)**2+((z-30))**2)
    return h + 6.0*np.clip(1-r2/8., 0, None)**1.1

def boy_path():
    """recorrido del trineo del nino en (x,z) mundo: eslalon por la ladera y salida
    por primer plano hacia la derecha (Catmull-Rom)"""
    ctl = np.array([(-5.6,15.9),(-5.3,15.0),(-4.2,14.2),(-3.9,13.4),(-5.2,12.6),(-5.9,11.8),
                    (-5.0,10.9),(-3.7,10.2),(-3.3,9.3),(-3.0,8.6),(-1.6,8.2),(0.6,8.2),(3.2,8.1),(5.2,8.0)])
    pts=[]
    c = np.vstack([2*ctl[0]-ctl[1], ctl, 2*ctl[-1]-ctl[-2]])
    for i in range(1, len(c)-2):
        t = np.linspace(0,1,40,endpoint=False)[:,None]
        p0,p1,p2,p3 = c[i-1],c[i],c[i+1],c[i+2]
        pts.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t**2+(-p0+3*p1-3*p2+p3)*t**3))
    return np.vstack(pts+[ctl[-1:]])

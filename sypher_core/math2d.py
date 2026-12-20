from math import radians, degrees
from pymunk import Vec2d as Vector2

V = Vector2

def mul(a,b):
    return V(a.x*b.x,a.y*b.y)

def world_to_screen(p,center,origin,zoom):
    return origin + mul(p-center,V(zoom,-zoom))

def screen_to_world(p,center,origin,zoom):
    return center + mul(p-origin,V(1/zoom,-1/zoom))

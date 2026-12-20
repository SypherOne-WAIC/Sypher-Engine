from sypher_core.ecs import Component
from sypher_core.math2d import V,mul

class Canvas(Component):
    defaults = dict(mode='ScreenSpaceOverlay',size=V(800,450))

class RectTransform(Component):
    defaults = dict(anchor_min=V(.5,.5),anchor_max=V(.5,.5),pivot=V(.5,.5),anchored_position=V(0,0),size_delta=V(160,42))
    def rect(self,size):
        start = mul(self.anchor_min,size)
        span = mul(self.anchor_max-self.anchor_min,size)
        extent = span+self.size_delta
        corner = start+self.anchored_position-mul(self.pivot,self.size_delta)
        return corner.x,size.y-corner.y-extent.y,extent.x,extent.y

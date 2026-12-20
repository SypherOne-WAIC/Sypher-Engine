from sypher_core.ecs import Component
from sypher_core.math2d import world_to_screen,screen_to_world,V

class Camera2D(Component):
    defaults = dict(orthographic_size=270.,culling_mask=0xffffffff,background='#17132b')
    def WorldToScreenPoint(self,p,size):
        return world_to_screen(p,self.transform.position,size/2,size.y/(2*self.orthographic_size))
    def ScreenToWorldPoint(self,p,size):
        return screen_to_world(p,self.transform.position,size/2,size.y/(2*self.orthographic_size))

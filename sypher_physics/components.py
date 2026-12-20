from enum import Enum
from dataclasses import dataclass
from sypher_core.ecs import Component
from sypher_core.math2d import V

@dataclass
class PhysicsMaterial2D:
    friction: float = .6
    bounciness: float = 0.

class ForceMode2D(Enum):
    FORCE = 0
    IMPULSE = 1

class Rigidbody2D(Component):
    defaults = dict(body_type='Dynamic',mass=1.,gravity_scale=1.,linear_drag=0.,freeze_rotation=True,interpolate=True)
    @property
    def body(self):
        return self.go._body
    def add_force(self,vec,mode=ForceMode2D.FORCE):
        apply = self.body.apply_force_at_world_point if mode==ForceMode2D.FORCE else self.body.apply_impulse_at_world_point
        apply(vec,self.body.position)

class Collider(Component):
    defaults = dict(offset=V(0,0),is_trigger=False,material_guid='')

class BoxCollider2D(Collider):
    defaults = dict(Collider.defaults,size=V(48,48))

class CircleCollider2D(Collider):
    defaults = dict(Collider.defaults,radius=24.)

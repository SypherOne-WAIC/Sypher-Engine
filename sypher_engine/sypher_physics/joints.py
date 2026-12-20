import pymunk as pm
from sypher_core.ecs import Component
from sypher_core.math2d import V

class Joint(Component):
    defaults = dict(target='',anchor=V(0,0),connected_anchor=V(0,0))
    def make(self,a,b):
        return self.kind(a,b,self.anchor,self.connected_anchor)

class DistanceJoint2D(Joint):
    kind = pm.PinJoint
    defaults = dict(Joint.defaults,distance=100.)
    def make(self,a,b):
        joint = super().make(a,b)
        joint.distance = self.distance
        return joint

class HingeJoint2D(Joint):
    kind = pm.PivotJoint

class SpringJoint2D(Joint):
    defaults = dict(Joint.defaults,distance=100.,stiffness=80.,damping=6.)
    def make(self,a,b):
        return pm.DampedSpring(a,b,self.anchor,self.connected_anchor,self.distance,self.stiffness,self.damping)

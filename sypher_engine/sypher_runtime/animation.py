from dataclasses import dataclass
from sypher_core.ecs import Component
from sypher_core.math2d import V

@dataclass
class AnimationClip:
    property: str
    keys: list
    loop: bool = False
    def sample(self,t):
        keys = sorted(self.keys)
        if self.loop and keys[-1][0]>0:
            t %= keys[-1][0]
        for (a,x),(b,y) in zip(keys,keys[1:]):
            if t<=b and b>a:
                return x+(y-x)*max(0,(t-a)/(b-a))
        return keys[-1][1]

class AnimationPlayer(Component):
    defaults = dict(clips={'Spin':dict(property='local_rotation',keys=[[0,0],[1,360]],loop=True)},autoplay='')
    _clip = None
    def play(self,name=None):
        self._clip = AnimationClip(**self.clips[name or next(iter(self.clips))])
        self._time = 0
    def update(self,dt):
        if not self._clip:
            return
        self._time += dt
        field,_,axis = self._clip.property.partition('.')
        value = self._clip.sample(self._time)
        if axis:
            old = getattr(self.transform,field)
            value = V(value,old.y) if axis=='x' else V(old.x,value)
        setattr(self.transform,field,value)
        if not self._clip.loop and self._time>=max(k[0] for k in self._clip.keys):
            self._clip = None

class Animator(Component):
    defaults = dict(states={'Idle':'Spin'},current='Idle',parameters={},transitions=[])
    def update(self,dt):
        for t in self.transitions:
            if t['from']==self.current and self.parameters.get(t['param'])==t['value']:
                self.current = t['to']
                break
        if getattr(self,'_last',None)!=self.current:
            self._last = self.current
            self.go.get(AnimationPlayer).play(self.states[self.current])

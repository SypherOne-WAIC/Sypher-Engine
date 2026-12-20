from dataclasses import dataclass
from heapq import heappush,heappop
from itertools import count
from math import isfinite
import shlex

@dataclass
class ConVar:
    name: str
    value: float

class Source:
    def __init__(self,e):
        self.engine = e
        self.vars = {k:ConVar(k,v) for k,v in dict(sv_cheats=0,sv_gravity=-980.,sv_airaccelerate=12.,host_timescale=1.,r_drawcolliders=0).items()}
        self.clock,self.queue,self.counter = 0.,[],count()
        self.god = self.noclip = False
    def __getitem__(self,k):
        return self.vars[k].value
    def command(self,text):
        cmd,*args = shlex.split(text)
        if cmd in self.vars:
            var = self.vars[cmd]
            if args:
                val = type(var.value)(args[0])
                if not isfinite(val) or (type(val)==int and val not in (0,1)) or (cmd=='host_timescale' and not 0<=val<=10):
                    raise ValueError('Out of range')
                var.value = val
            return f'{cmd} = {var.value}'
        if cmd=='restart':
            self.engine.restart = True
        elif cmd in ('god','noclip','ent_create'):
            if not self['sv_cheats']:
                return 'Requires sv_cheats 1'
            if cmd=='ent_create':
                self.engine.spawn(args[0],self.engine.scene.find('Player').transform.position)
            else:
                setattr(self,cmd,not getattr(self,cmd))
                return f'{cmd}: {getattr(self,cmd)}'
        else:
            return 'Unknown command'
        return 'OK'
    def emit(self,g,event):
        for link in g.outputs:
            if link['event']==event:
                self.schedule(link['target'],link['input'],link.get('value'),link.get('delay',0))
    def schedule(self,target,action,value=None,delay=0):
        heappush(self.queue,(self.clock+float(delay),next(self.counter),target,action,value))
    def tick(self,dt):
        self.clock += dt
        while self.queue and self.queue[0][0]<=self.clock:
            _,_,key,action,value = heappop(self.queue)
            g = self.engine.scene.find(key)
            if not g:
                continue
            if action=='ToggleActive':
                g.active_self = not g.active_self
            elif action=='Destroy':
                self.engine.destroy(g)
            elif action=='SetColor':
                for c in g.components:
                    if hasattr(c,'color'):
                        c.color = value
            elif action=='PlayAnimation' and g.get('AnimationPlayer'):
                g.get('AnimationPlayer').play(value)
            elif action=='PlaySound' and g.get('AudioSource'):
                g.get('AudioSource').play()
            else:
                self.engine.call(g,action)

import pymunk as pm
from sypher_core.serialization import read
from sypher_core.math2d import V,mul,radians,degrees
from .components import Rigidbody2D,Collider,BoxCollider2D,PhysicsMaterial2D
from .joints import Joint
from .queries import Physics2D

class World:
    def __init__(self,engine):
        self.e = engine
        self.space = Physics2D.space = pm.Space()
        self.matrix = engine.config.get('matrix',[[True]*32 for _ in range(32)])
        self.events = []
        def event(arb,phase):
            a,b = arb.shapes
            name = ('OnTrigger' if a.sensor or b.sensor else 'OnCollision')+phase
            self.events.extend([(a.go,name,b.go),(b.go,name,a.go)])
        self.space.on_collision(None,None,begin=lambda a,s,d:event(a,'Enter'),separate=lambda a,s,d:event(a,'Exit'))
    def add(self,g):
        rb = g.get(Rigidbody2D)
        if not rb and not g.get(Collider):
            return
        kind = getattr(pm.Body,rb.body_type.upper()) if rb else pm.Body.STATIC
        mass = max(.001,rb.mass) if rb else 1
        b = g._body = pm.Body(mass,float('inf') if not rb or rb.freeze_rotation else mass*400,body_type=kind)
        b.position = g._prev = g.transform.position
        b.angle = radians(g.transform.rotation)
        self.space.add(b)
        if rb and kind==pm.Body.DYNAMIC:
            def velocity(body,gravity,damping,dt):
                pm.Body.update_velocity(body,gravity*rb.gravity_scale,max(0,1-rb.linear_drag*dt),dt)
            b.velocity_func = velocity
        for c in g.components:
            if not isinstance(c,Collider):
                continue
            scale = g.transform.scale
            offset = mul(c.offset,scale)
            if isinstance(c,BoxCollider2D):
                w,h = mul(c.size,scale)/2
                shape = pm.Poly(b,[offset+V(x,y) for x in (-w,w) for y in (-h,h)])
            else:
                shape = pm.Circle(b,max(.01,c.radius*abs(scale.x)),offset)
            path = self.e.db.resolve(c.material_guid)
            mat = PhysicsMaterial2D(**read(path)) if path else PhysicsMaterial2D()
            shape.go,shape.sensor = g,c.is_trigger
            shape.friction,shape.elasticity = mat.friction,mat.bounciness
            self.space.add(shape)
            self.filter(g,shape)
    def filter(self,g,s):
        enabled = g.active_in_hierarchy and not (g.compare_tag('Player') and self.e.source.noclip)
        mask = sum(1<<i for i,v in enumerate(self.matrix[g.layer]) if v) if enabled else 0
        s.filter = pm.ShapeFilter(categories=1<<g.layer,mask=mask)
    def connect(self,g):
        for j in g.components:
            if isinstance(j,Joint):
                target = self.e.scene.find(j.target)
                self.space.add(j.make(g._body,target._body if target else self.space.static_body))
    def remove(self,g):
        b = getattr(g,'_body',None)
        if b and b.space:
            self.space.remove(*list(b.constraints),*list(b.shapes),b)
    def step(self,dt):
        self.space.gravity = (0,self.e.source['sv_gravity'])
        for b in self.space.bodies:
            for s in b.shapes:
                self.filter(s.go,s)
        for g in self.e.scene.objects:
            if hasattr(g,'_body'):
                b = g._body
                g._prev = b.position
                if b.position!=g.transform.position or abs(degrees(b.angle)-g.transform.rotation)>.00001:
                    b.position,b.angle = g.transform.position,radians(g.transform.rotation)
                    self.space.reindex_shapes_for_body(b)
        self.space.step(dt)
        for g in self.e.scene.objects:
            if hasattr(g,'_body') and g.active_in_hierarchy:
                g.transform.position = g._body.position
                g.transform.rotation = degrees(g._body.angle)
        events,self.events = self.events,[]
        for g,name,other in events:
            if g.active_in_hierarchy:
                self.e.call(g,name+'2D',other)
                self.e.source.emit(g,name)

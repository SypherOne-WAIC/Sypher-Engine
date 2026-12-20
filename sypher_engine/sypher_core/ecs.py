from uuid import uuid4
from copy import deepcopy
from sys import intern
from .math2d import V,mul
from .tags_layers import TagManager

class Component:
    registry = {}
    defaults = {}
    def __init_subclass__(cls):
        Component.registry[cls.__name__] = cls
    def __init__(self,**kw):
        self.__dict__.update(deepcopy(self.defaults))
        self.__dict__.update(kw)
    def fields(self):
        return {k:v for k,v in vars(self).items() if not k.startswith('_') and k!='go'}
    @property
    def transform(self):
        return self.go.transform

class Transform(Component):
    defaults = dict(local_position=V(0,0),local_rotation=0.,local_scale=V(1,1))
    @property
    def parent(self):
        return self.go.parent and self.go.parent.transform
    @property
    def position(self):
        p = self.parent
        return p.position + mul(p.scale,self.local_position).rotated_degrees(p.rotation) if p else self.local_position
    @position.setter
    def position(self,v):
        p = self.parent
        if p:
            v = (v-p.position).rotated_degrees(-p.rotation)
            v = V(v.x/p.scale.x,v.y/p.scale.y)
        self.local_position = v
    @property
    def scale(self):
        return mul(self.parent.scale,self.local_scale) if self.parent else self.local_scale
    @property
    def rotation(self):
        return self.local_rotation + (self.parent.rotation if self.parent else 0)
    @rotation.setter
    def rotation(self,r):
        self.local_rotation = r - (self.parent.rotation if self.parent else 0)

class GameObject:
    def __init__(self,name='GameObject',guid=None):
        self.name,self.guid = name,guid or uuid4().hex
        self.parent,self.children,self.components = None,[],[]
        self.active_self,self.is_clone = True,False
        self.tag,self.layer,self.sorting_layer,self.order = 'Untagged',0,'Default',0
        self.outputs = []
        self.transform = self.add(Transform())
    @property
    def tag(self):
        from sypher_scripting.api import Debug
        Debug.log_warning('Use compare_tag() instead of reading tag')
        return self._tag
    @tag.setter
    def tag(self,v):
        self._tag = TagManager.register(v)
    def compare_tag(self,v):
        return self._tag is intern(v)
    @property
    def active_in_hierarchy(self):
        return self.active_self and (not self.parent or self.parent.active_in_hierarchy)
    def reparent(self,p):
        node = p
        while node:
            if node is self:
                raise ValueError('Parent cycle')
            node = node.parent
        if self.parent:
            self.parent.children.remove(self)
        self.parent = p
        if p:
            p.children.append(self)
    def add(self,c):
        c.go = self
        self.components.append(c)
        return c
    def get(self,t):
        return next((c for c in self.components if (type(c).__name__==t if isinstance(t,str) else isinstance(c,t))),None)

class Scene:
    def __init__(self):
        self.objects = []
    def create(self,name,parent=None):
        g = GameObject(name)
        self.objects.append(g)
        g.reparent(parent)
        return g
    def find(self,key):
        return next((g for g in self.objects if key in (g.guid,g.name)),None)
    def remove(self,g):
        for child in g.children[:]:
            self.remove(child)
        g.reparent(None)
        if g in self.objects:
            self.objects.remove(g)

class Prefab:
    def __init__(self,root):
        self.root = root
    def spawn(self,scene):
        from .serialization import encode_tree,decode
        data = encode_tree(self.root)
        ids = {row['guid']:uuid4().hex for row in data}
        for row in data:
            row['guid'] = ids[row['guid']]
            row['parent'] = ids.get(row['parent'])
            row['is_clone'] = True
            for out in row['outputs']:
                out['target'] = ids.get(out['target'],out['target'])
        objects = decode(data).objects
        scene.objects.extend(objects)
        return objects[0]

class SceneManager:
    @staticmethod
    def load(path):
        from .serialization import read,decode
        return decode(read(path))

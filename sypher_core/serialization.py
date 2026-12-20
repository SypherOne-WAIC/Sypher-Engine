import json
from pathlib import Path
from .ecs import Component,Scene,GameObject
from .math2d import V

def write(path,data):
    path = Path(path)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    temp.replace(path)

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

def encode(objects):
    rows = [dict(name=g.name,guid=g.guid,tag=g._tag,layer=g.layer,active_self=g.active_self,
                 parent=g.parent and g.parent.guid,sorting_layer=g.sorting_layer,order=g.order,
                 is_clone=g.is_clone,outputs=g.outputs,components=[(type(c).__name__,c.fields()) for c in g.components]) for g in objects]
    return json.loads(json.dumps(rows))

def encode_tree(root):
    def walk(g):
        yield g
        for child in g.children:
            yield from walk(child)
    rows = encode(walk(root))
    rows[0]['parent'] = None
    return rows

def decode(rows):
    s = Scene()
    for row in rows:
        g = GameObject(row['name'],row['guid'])
        for k in ('tag','layer','active_self','sorting_layer','order','is_clone','outputs'):
            setattr(g,k,row[k])
        for name,fields in row['components']:
            c = g.transform if name=='Transform' else g.add(Component.registry[name]())
            for k,v in fields.items():
                setattr(c,k,V(*v) if isinstance(getattr(c,k,None),V) else v)
        s.objects.append(g)
    for g,row in zip(s.objects,rows):
        g.reparent(s.find(row['parent']))
    return s

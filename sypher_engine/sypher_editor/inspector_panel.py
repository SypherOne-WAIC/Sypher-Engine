import json
from PySide6.QtWidgets import *
from sypher_core.ecs import Component
from sypher_core.math2d import V
from sypher_core.tags_layers import SortingLayerManager
from sypher_scripting.behaviour import Script
from sypher_scripting.loader import safe,load,fields

class Inspector(QScrollArea):
    def __init__(self,ed):
        super().__init__()
        self.ed = ed
        self.setWidgetResizable(True)
        self.bindings = []
    def display(self,g):
        page = QWidget()
        self.setWidget(page)
        self.form = QFormLayout(page)
        self.bindings = []
        if not g:
            return
        for k in ['name','_tag','layer','sorting_layer','order','outputs']:
            self.field(g,k)
        def output():
            g.outputs.append(dict(event='OnTriggerEnter',target=g.name,input='ToggleActive',delay=0,value=''))
            self.display(g)
        self.button('+ Source Output',output)
        parents = ['None']+[o.name for o in self.ed.e.scene.objects]
        def parent():
            key,ok = QInputDialog.getItem(self,'Parent','Object',parents,0,False)
            if ok:
                safe(g.reparent,self.ed.e.scene.find(key))
                self.ed.hierarchy.refresh()
        self.button('Parent: '+(g.parent.name if g.parent else 'None'),parent)
        for c in g.components:
            self.form.addRow(QLabel('<b>'+type(c).__name__+'</b>'))
            for k in c.fields():
                if k!='values':
                    self.field(c,k)
            if isinstance(c,Script) and c.script_guid:
                obj = getattr(c,'_instance',None) or safe(load,c,self.ed.e)
                if obj:
                    for k,f in fields(type(obj)).items():
                        if hasattr(f,'header'):
                            self.form.addRow(QLabel(f.header))
                        self.field(obj,k,c,f)
            if c is not g.transform:
                self.button('− Remove '+type(c).__name__,lambda c=c:(g.components.remove(c),self.display(g)))
        def add():
            options = sorted(set(Component.registry)-{'Transform','Collider','Joint'})
            kind,ok = QInputDialog.getItem(self,'Component','Type',options,0,False)
            if ok:
                g.add(Component.registry[kind]())
                self.display(g)
        self.button('+ Add Component',add)
    def button(self,text,action):
        b = QPushButton(text)
        b.clicked.connect(lambda:action())
        self.form.addRow(b)
    def field(self,obj,k,script=None,meta=None):
        old = getattr(obj,k)
        def formatted():
            v = getattr(obj,k)
            return v if isinstance(v,str) else json.dumps(v,ensure_ascii=False)
        line = QLineEdit(formatted())
        line.setToolTip(getattr(meta,'tooltip',k))
        def commit():
            try:
                text = line.text()
                if isinstance(old,str):
                    val = text
                elif isinstance(old,V):
                    val = V(*map(float,json.loads(text)))
                elif isinstance(old,(list,dict,bool)):
                    val = json.loads(text)
                    if type(val)!=type(old):
                        raise ValueError(k)
                else:
                    val = type(old)(text)
                if k=='layer' and not 0<=val<32 or k=='sorting_layer' and val not in SortingLayerManager.names or k=='body_type' and val not in ['Dynamic','Static','Kinematic']:
                    raise ValueError(k)
                if hasattr(meta,'limits'):
                    val = min(meta.limits[1],max(val,meta.limits[0]))
                setattr(obj,'tag' if k=='_tag' else k,val)
                if script:
                    script.values[k] = val
                line.setText(formatted())
                if k=='script_guid':
                    self.display(self.ed.selected)
            except (TypeError,ValueError):
                line.setText(formatted())
        line.editingFinished.connect(commit)
        self.form.addRow(k.strip('_'),line)
        self.bindings.append((line,formatted))
    def live(self):
        for line,fmt in self.bindings:
            if not line.hasFocus() and line.text()!=fmt():
                line.setText(fmt())

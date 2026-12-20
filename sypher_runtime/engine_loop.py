from pathlib import Path
from time import perf_counter
from sypher_core.ecs import SceneManager,Prefab,GameObject
from sypher_core.serialization import encode,write,read,decode
from sypher_core.assets import AssetDatabase
from sypher_core.source_io import Source
from sypher_physics.world import World
from sypher_scripting import api
from sypher_scripting.api import Input,Time
from sypher_scripting.loader import safe,load
from sypher_scripting.behaviour import Script
from sypher_ui import canvas,widgets
from .camera import Camera2D
from .animation import Animator,AnimationPlayer
from .audio import AudioSource

class Engine:
    playing = paused = restart = False
    fps = batches = 0
    def __init__(self,root):
        self.root = Path(root)
        self.config = read(self.root/'project.json')
        self.db = AssetDatabase(self.root)
        self.path = self.root/self.config['scene']
        self.scene = SceneManager.load(self.path)
        self.source = Source(self)
    def enabled(self,name):
        return self.config.get('packages',{}).get(name,True)
    def save(self):
        if not self.playing:
            write(self.path,encode(self.scene.objects))
            write(self.root/'project.json',self.config)
            self.db.scan()
    def call(self,g,name,*args):
        for c in g.components:
            method = getattr(getattr(c,'_instance',None),name,None)
            if method:
                safe(method,*args)
    def begin(self,objects):
        for g in objects:
            if self.world:
                self.world.add(g)
            for c in g.components:
                if isinstance(c,Script) and self.enabled('Scripts'):
                    safe(load,c,self)
                if isinstance(c,AudioSource) and c.play_on_awake:
                    c.play()
                if isinstance(c,AnimationPlayer) and c.autoplay:
                    safe(c.play,c.autoplay)
        for g in objects:
            if self.world:
                self.world.connect(g)
            self.call(g,'Awake')
        for g in objects:
            self.call(g,'Start')
    def play(self):
        if self.playing:
            return
        api.engine = self
        self.snapshot = encode(self.scene.objects)
        self.playing,self.paused,self.restart = True,False,False
        self.accum = self.alpha = 0.
        self.world = World(self) if self.enabled('Physics') else None
        self.begin(self.scene.objects[:])
        self.last = perf_counter()
    def stop(self):
        if self.playing:
            for g in self.scene.objects:
                for c in g.components:
                    if isinstance(c,AudioSource):
                        c.stop()
            self.scene = decode(self.snapshot)
            self.world = None
            self.playing = self.paused = False
            self.source.queue.clear()
            Input.held.clear()
            Input.down.clear()
    def spawn(self,prefab,pos,rot=0):
        if isinstance(prefab,str):
            prefab = decode(read(self.db.resolve(prefab))).objects[0]
        if isinstance(prefab,GameObject):
            prefab = Prefab(prefab)
        n = len(self.scene.objects)
        obj = prefab.spawn(self.scene)
        obj.transform.position,obj.transform.rotation = pos,rot
        if self.playing:
            self.begin(self.scene.objects[n:])
        return obj
    def destroy(self,g):
        if g.compare_tag('Player') and self.source.god:
            return
        for child in g.children[:]:
            self.destroy(child)
        if self.world:
            self.world.remove(g)
        self.scene.remove(g)
    def tick(self,step=False):
        now = perf_counter()
        if not self.playing:
            return
        dt,self.last = min(.1,now-self.last),now
        if self.paused and not step:
            return
        self.fps = round(1/max(.0001,dt))
        if self.restart:
            self.stop()
            self.play()
            return
        Time.time_scale = self.source['host_timescale']
        h = Time.fixed_delta_time
        Time.delta_time = h if step else dt*Time.time_scale
        self.accum += Time.delta_time
        while self.accum>=h:
            for g in self.scene.objects[:]:
                if g.active_in_hierarchy:
                    self.call(g,'FixedUpdate')
            if self.world:
                self.world.step(h)
            self.accum -= h
        self.alpha = self.accum/h
        for g in self.scene.objects[:]:
            if g.active_in_hierarchy:
                self.call(g,'Update')
                if self.enabled('Animation'):
                    for c in g.components:
                        if isinstance(c,(Animator,AnimationPlayer)):
                            safe(c.update,Time.delta_time)
        self.source.tick(Time.delta_time)
        Input.down.clear()

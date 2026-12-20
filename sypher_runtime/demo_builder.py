import math,wave,struct
from pathlib import Path
from .engine_loop import Camera2D,AudioSource,AnimationPlayer,Script
from sypher_core.assets import AssetDatabase
from sypher_core.serialization import encode,encode_tree,write
from sypher_core.ecs import Scene,GameObject
from sypher_core.math2d import V
from sypher_physics.components import Rigidbody2D,BoxCollider2D,CircleCollider2D
from sypher_physics.joints import HingeJoint2D
from sypher_ui.canvas import Canvas,RectTransform
from sypher_ui.widgets import Square,Circle,UIText,UIButton

BASE = '''from sypher_scripting.behaviour import SypherBehaviour
from sypher_scripting.api import *

'''
PLAYER = BASE+'''class PlayerController2D(SypherBehaviour):
    @header('Movement')
    @tooltip('Maximum speed')
    @range_val(10,800)
    @serialize_field(230.)
    def speed(self):
        return 230.

    def Start(self):
        self.rb = self.go.get(Rigidbody2D)
        self.camera = self.engine.scene.find('Main Camera').transform
        self.jump = False

    def Update(self):
        self.jump |= Input.get_key_down('space')
        target = V(max(0,self.transform.position.x),0)
        self.camera.position += (target-self.camera.position)*min(1,Time.delta_time*6)
        if self.transform.position.y < -500:
            self.engine.restart = True

    def FixedUpdate(self):
        body = self.rb.body
        x = Input.get_axis('Horizontal')
        if self.engine.source.noclip:
            body.velocity = V(x,Input.get_axis('Vertical'))*self.speed
            return
        grounded = Physics2D.raycast(body.position,V(0,-1),27,LayerMask.get_mask('Ground'))
        accel = 18 if grounded else self.engine.source['sv_airaccelerate']
        limit = accel*self.speed*Time.fixed_delta_time
        change = x*self.speed-body.velocity.x
        if grounded or x:
            body.velocity += V(max(-limit,min(limit,change)),0)
        if x:
            self.go.get('Square').flip_x = x<0
        if grounded and self.jump:
            self.rb.add_force(V(0,480),ForceMode2D.IMPULSE)
        self.jump = False
'''
ZONE = BASE+'''class MechanicZone2D(SypherBehaviour):
    @serialize_field('')
    def prefab(self):
        return ''

    def Start(self):
        self.inside = False

    def OnTriggerEnter2D(self,other):
        if other.compare_tag('Player'):
            self.inside = True
            self.go.get('Square').color = '#367f83'
            self.engine.source.emit(self.go,'OnPressed')

    def OnTriggerExit2D(self,other):
        if other.compare_tag('Player'):
            self.inside = False
            self.go.get('Square').color = '#554395'

    def Update(self):
        if self.inside and Input.get_key_down('e'):
            Instantiate(self.prefab,self.transform.position+V(0,25))
'''
MANAGER = BASE+'''class GameManager2D(SypherBehaviour):
    def Start(self):
        self.score = 0

    def OnTriggerEnter2D(self,other):
        if other.compare_tag('Pickup'):
            self.score += 1
            self.engine.scene.find('Score').get('UIText').text = f'Orbs: {self.score}'
            self.go.get('AudioSource').play()
            Destroy(other)

    def Update(self):
        if Input.get_key_down('r'):
            self.Restart()

    def Restart(self):
        self.engine.restart = True
'''

def create_project(root,demo=False):
    root = Path(root)
    root.mkdir(parents=True,exist_ok=True)
    if any(root.iterdir()):
        raise ValueError('Choose an empty directory')
    for folder in 'Scenes Scripts Prefabs Sprites Animations Audio PhysicsMaterials UI'.split():
        (root/folder).mkdir()
    db = AssetDatabase(root)
    s = Scene()
    s.create('Main Camera').add(Camera2D())
    if demo:
        def script(name,text):
            path = root/'Scripts'/(name+'.py')
            path.write_text(text,encoding='utf8')
            return Script(script_guid=db.register(path))
        def box(name,x,y,w,h,color,trigger=False):
            g = s.create(name)
            g.transform.position = V(x,y)
            g.add(Square(size=V(w,h),color=color))
            g.add(BoxCollider2D(size=V(w,h),is_trigger=trigger))
            g.layer = 0 if trigger else 1
            return g
        def link(g,event,target,action,value='',delay=0.):
            g.outputs.append(dict(event=event,target=target.guid,input=action,value=value,delay=delay))
        sound = root/'Audio/orb.wav'
        with wave.open(str(sound),'wb') as wav:
            wav.setparams((1,2,22050,0,'NONE','raw'))
            wav.writeframes(b''.join(struct.pack('<h',int(8000*math.sin(i*(.2+i*.00004))*(1-i/4410))) for i in range(4410)))
        clip = db.register(sound)
        mat = root/'PhysicsMaterials/Bounce.physmat'
        write(mat,dict(friction=.5,bounciness=1.3))
        ground = box('Ground',500,-215,2100,80,'#514187')
        ground.tag = 'Ground'
        box('Platform',-235,-90,170,22,'#9874ff')
        box('Bounce',-30,-157,90,36,'#2ed8af').get(BoxCollider2D).material_guid = db.register(mat)
        pend = box('Pendulum',240,60,42,120,'#ba79ed')
        pend.add(Rigidbody2D(freeze_rotation=False))
        pend.add(HingeJoint2D(anchor=V(0,96),connected_anchor=V(180,150)))
        p = box('Player',-320,-30,36,48,'#fdfbff')
        p.tag,p.layer,p.order = 'Player',2,3
        p.get(BoxCollider2D).material_guid = db.register(mat)
        p.add(Rigidbody2D())
        p.add(AudioSource(clip_guid=clip))
        p.add(script('PlayerController2D',PLAYER))
        p.add(script('GameManager2D',MANAGER))
        orb = GameObject('PickupOrb')
        orb.tag,orb.layer,orb.order = 'Pickup',3,2
        orb.add(Circle(color='#ffd653',size=V(26,26)))
        orb.add(CircleCollider2D(radius=13,is_trigger=True))
        path = root/'Prefabs/PickupOrb.prefab'
        write(path,encode_tree(orb))
        orb.transform.position = V(105,-128)
        s.objects.append(orb)
        zone = box('Spawn Zone',420,-105,200,140,'#554395',True)
        zone.add(script('MechanicZone2D',ZONE)).values['prefab'] = db.register(path)
        zone.add(AnimationPlayer(clips={'Pulse':dict(property='local_scale.y',keys=[[0,1],[.18,.8],[.4,1]])}))
        link(zone,'OnPressed',zone,'PlayAnimation','Pulse')
        sensor = box('Door Trigger',720,-155,100,40,'#38bcce',True)
        door = box('Door',885,-55,46,240,'#fa6585')
        door.add(AnimationPlayer(clips={'Open':dict(property='local_position.y',keys=[[0,-55],[.6,205]])}))
        door.add(AudioSource(clip_guid=clip))
        link(sensor,'OnTriggerEnter',door,'PlayAnimation','Open',.08)
        link(sensor,'OnTriggerEnter',door,'PlaySound')
        canvas = s.create('Canvas')
        canvas.add(Canvas())
        for name,x,y,dx,dy,w,text in [('Score',0,1,12,-12,110,'Orbs: 0'),('Controls',.5,0,0,8,440,'A/D: move    Space: jump    E: orb in zone    R: restart'),('Restart',1,1,-12,-12,110,'Restart')]:
            ui = s.create(name,canvas)
            a = V(x,y)
            ui.add(RectTransform(anchor_min=a,anchor_max=a,pivot=a,anchored_position=V(dx,dy),size_delta=V(w,38)))
            if name=='Restart':
                ui.add(UIButton(text=text))
                link(ui,'OnPressed',p,'Restart')
            else:
                ui.add(UIText(text=text))
    write(root/'Scenes/Main.sypher_scene',encode(s.objects))
    write(root/'project.json',dict(name=root.name,version='0.1.0',scene='Scenes/Main.sypher_scene',matrix=[[True]*32 for _ in range(32)],packages={}))
    db.scan()
    return root

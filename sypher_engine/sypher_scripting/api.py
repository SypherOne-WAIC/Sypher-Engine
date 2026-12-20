from sypher_core.math2d import V,Vector2
from sypher_core.tags_layers import LayerMask
from sypher_physics.queries import Physics2D
from sypher_physics.components import Rigidbody2D,ForceMode2D
from .decorators import header,range_val,tooltip,serialize_field

class Input:
    held,down = set(),set()
    @staticmethod
    def get_key(k):
        return k.lower() in Input.held
    @staticmethod
    def get_key_down(k):
        return k.lower() in Input.down
    @staticmethod
    def get_axis(axis):
        a,b,c,d = ('d','right','a','left') if axis.lower()=='horizontal' else ('w','up','s','down')
        return int(Input.get_key(a) or Input.get_key(b))-int(Input.get_key(c) or Input.get_key(d))
    GetKey,GetKeyDown,GetAxis = get_key,get_key_down,get_axis

class Time:
    delta_time = 0.
    fixed_delta_time = 1/60
    time_scale = 1.

class Debug:
    sink = staticmethod(lambda level,msg:print(level,msg))
    @staticmethod
    def log(msg):
        Debug.sink('Info',str(msg))
    @staticmethod
    def log_warning(msg):
        Debug.sink('Warning',str(msg))
    @staticmethod
    def log_error(msg):
        Debug.sink('Error',str(msg))
    Log,LogWarning,LogError = log,log_warning,log_error

engine = None

def Instantiate(prefab_or_go,pos=V(0,0),rot=0):
    return engine.spawn(prefab_or_go,pos,rot)

def Destroy(obj,delay=0.):
    engine.source.schedule(obj.guid,'Destroy',delay=delay)

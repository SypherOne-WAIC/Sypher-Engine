from sypher_core.ecs import Component

class Script(Component):
    defaults = dict(script_guid='',values={})

class SypherBehaviour:
    def __init__(self,go,engine):
        self.go,self.engine,self.transform = go,engine,go.transform
    def Awake(self):
        return None
    Start = Update = FixedUpdate = Awake
    def OnCollisionEnter2D(self,col):
        return None
    OnCollisionExit2D = OnTriggerEnter2D = OnTriggerExit2D = OnCollisionEnter2D

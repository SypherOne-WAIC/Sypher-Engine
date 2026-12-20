from sypher_scripting.behaviour import SypherBehaviour
from sypher_scripting.api import *

class MechanicZone2D(SypherBehaviour):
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

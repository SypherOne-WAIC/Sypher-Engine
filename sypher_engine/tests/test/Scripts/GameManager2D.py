from sypher_scripting.behaviour import SypherBehaviour
from sypher_scripting.api import *

class GameManager2D(SypherBehaviour):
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

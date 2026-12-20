from sypher_scripting.behaviour import SypherBehaviour
from sypher_scripting.api import *

class gdfged(SypherBehaviour):
    def Start(self):
        Debug.log(self.go.name)

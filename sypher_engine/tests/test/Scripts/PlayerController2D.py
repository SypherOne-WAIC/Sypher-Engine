from sypher_scripting.behaviour import SypherBehaviour
from sypher_scripting.api import *

class PlayerController2D(SypherBehaviour):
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

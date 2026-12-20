from sypher_core.ecs import Component
from sypher_core.math2d import V

class Square(Component):
    defaults = dict(size=V(48,48),color='#985aff',texture_guid='',flip_x=False)

class Circle(Square):
    kind = 'circle'

class Triangle(Square):
    kind = 'triangle'

class UISprite(Component):
    defaults = dict(texture_guid='',color='#ffffff')

class UIText(Component):
    defaults = dict(text='Text',color='#ffffff',font_size=16,alignment='Center')

class UIButton(UIText):
    defaults = dict(UIText.defaults,normal='#7B2CFF',hover='#905aff',pressed='#5023ad',on_click='OnPressed',texture_guid='')

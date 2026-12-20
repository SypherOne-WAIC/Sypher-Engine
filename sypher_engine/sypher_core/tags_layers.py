from sys import intern

class TagManager:
    tags = set('Untagged Player Enemy Pickup Hazard Ground'.split())
    @classmethod
    def register(cls,name):
        cls.tags.add(name)
        return intern(name)

class LayerManager:
    names = ['Default','Ground','Player','Pickup','UI']+[f'Layer{i}' for i in range(5,32)]

class LayerMask:
    ALL = 0xffffffff
    @staticmethod
    def get_mask(*layers):
        mask = 0
        for layer in layers:
            i = LayerManager.names.index(layer) if isinstance(layer,str) else layer
            if not 0 <= i < 32:
                raise ValueError(i)
            mask |= 1 << i
        return mask

class SortingLayerManager:
    names = ['Background','Default','Foreground','UI']
    @classmethod
    def key(cls,go):
        return cls.names.index(go.sorting_layer),go.order

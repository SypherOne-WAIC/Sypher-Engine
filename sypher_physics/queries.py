import pymunk as pm
from sypher_core.tags_layers import LayerMask
from sypher_core.math2d import V
from math import ceil

class Physics2D:
    space = None
    @classmethod
    def raycast(cls,origin,direction,distance,layer_mask=LayerMask.ALL,radius=0):
        return cls.space.segment_query_first(origin,origin+direction.normalized()*distance,radius,pm.ShapeFilter(mask=layer_mask))
    @classmethod
    def circle_cast(cls,origin,radius,direction,distance,layer_mask=LayerMask.ALL):
        return cls.raycast(origin,direction,distance,layer_mask,radius)
    @classmethod
    def overlap_circle(cls,origin,radius,layer_mask=LayerMask.ALL):
        return [hit.shape.go for hit in cls.space.point_query(origin,radius,pm.ShapeFilter(mask=layer_mask))]
    @classmethod
    def box_cast(cls,origin,size,direction,distance,layer_mask=LayerMask.ALL):
        body = pm.Body(body_type=pm.Body.KINEMATIC)
        box = pm.Poly.create_box(body,size)
        box.filter = pm.ShapeFilter(mask=layer_mask)
        steps = max(1,ceil(distance/max(.1,min(size)/4)))
        for i in range(steps+1):
            body.position = origin+direction.normalized()*distance*i/steps
            box.cache_bb()
            hits = cls.space.shape_query(box)
            if hits:
                return hits[0]
        return None

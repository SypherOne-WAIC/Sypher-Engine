import inspect
from copy import deepcopy

class Field:
    def __init__(self,default):
        self.default = default
    def __set_name__(self,owner,name):
        self.name = name
    def __get__(self,obj,owner):
        return self if obj is None else obj.__dict__.setdefault(self.name,deepcopy(self.default))
    def __set__(self,obj,value):
        obj.__dict__[self.name] = value

def serialize_field(default):
    def wrap(fn):
        field = Field(default)
        vars(field).update(vars(fn))
        return field
    return wrap

def meta(key,value):
    def wrap(field):
        setattr(field,key,value)
        return field
    return wrap

def header(title):
    return meta('header',title)

def range_val(min_v,max_v):
    return meta('limits',(min_v,max_v))

def tooltip(text):
    return meta('tooltip',text)

def fields(cls):
    return dict(inspect.getmembers(cls,lambda x:isinstance(x,Field)))

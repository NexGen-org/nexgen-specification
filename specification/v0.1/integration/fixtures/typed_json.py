"""Offline normalized typed JSON equality; not a network parser."""
import math
MAX_SAFE=9007199254740991
def normalize(v):
    if type(v) in (int,float):
        if type(v) is float and (not math.isfinite(v) or not v.is_integer()):raise ValueError("not a mathematical integer")
        if abs(v)>MAX_SAFE:raise ValueError("unsafe integer")
        return int(v)
    if type(v) is dict:return {k:normalize(x) for k,x in v.items()}
    if type(v) is list:return [normalize(x) for x in v]
    if v is None or type(v) in (str,bool):return v
    raise ValueError("unsupported JSON value")
def equal(a,b):
    try:a,b=normalize(a),normalize(b)
    except ValueError:return False
    def same(a,b):
        if type(a) is not type(b):return False
        if type(a) is dict:return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
        if type(a) is list:return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
        return a==b
    return same(a,b)
def contains(values,value):return any(equal(x,value) for x in values)
def count(values,value):return sum(equal(x,value) for x in values)
def index(values,value):return next(i for i,x in enumerate(values) if equal(x,value))
def matches(a,op,b):
    if op=="eq":return equal(a,b)
    if op=="in":return isinstance(b,list) and contains(b,a)
    if op=="contains":return type(a) is str and type(b) is str and b in a
    try:a,b=normalize(a),normalize(b)
    except ValueError:return False
    if type(a) is not int or type(b) is not int:return False
    if op=="gte":return a>=b
    if op=="gt":return a>b
    if op=="lte":return a<=b
    if op=="lt":return a<b
    return False

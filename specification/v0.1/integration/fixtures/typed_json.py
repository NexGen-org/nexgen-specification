"""Offline normalized JSON equality. Integers are normalized before comparison by the real decoder."""
def equal(a,b):
    if type(a) is not type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    if a is None or type(a) in (str,int,bool):return a==b
    return False

def contains(values,value):return any(equal(x,value) for x in values)

def count(values,value):return sum(equal(x,value) for x in values)

def index(values,value):return next(i for i,x in enumerate(values) if equal(x,value))

def matches(a,op,b):
    if op=="eq":return equal(a,b)
    if op=="in":return isinstance(b,list) and contains(b,a)
    if op=="contains":return type(a) is str and type(b) is str and b in a
    if type(a) is not int or type(b) is not int:return False
    if op=="gte":return a>=b
    if op=="gt":return a>b
    if op=="lte":return a<=b
    if op=="lt":return a<b
    return False

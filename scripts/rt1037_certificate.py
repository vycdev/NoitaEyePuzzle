"""1011 checker with explicit CL physical coordinates and legal keyword domain.

The certificate and construction functions are unchanged. Only their model
primitives are supplied for CL; no M61 action is silently used on a CL packet.
"""
import ast
import hashlib
import json
from pathlib import Path
from rt1037_physical import destinations,encrypt as cl_encrypt,decode as cl_decode

def legal(key,a):
    return (isinstance(key,dict) and sorted(key.get('q',[]))==list(range(83)) and
            len(key.get('w',[]))==4 and all(type(x)is int and 0<=x<a for x in key['w']))

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def physical_key(model,w,q,a):return [3*x for x in range(a)],list(q),destinations(83,a,w)
def encrypt(model,w,q,text,a):return cl_encrypt(text,w,q,83,a)
def decode(model,w,q,ct,a):return cl_decode(ct,w,q,83,a)

source=Path(__file__).resolve().with_name('tq1011_certificate.py')
tree=ast.parse(source.read_text())
functions=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('construct','certificate','passes')]
namespace=dict(legal=legal,digest=digest,physical_key=physical_key,encrypt=encrypt,decode=decode,MODEL='CL_EXPLICIT_ADAPTER')
exec(compile(ast.Module(body=functions,type_ignores=[]),str(source),'exec'),namespace)
certificate=namespace['certificate']
passes=namespace['passes']

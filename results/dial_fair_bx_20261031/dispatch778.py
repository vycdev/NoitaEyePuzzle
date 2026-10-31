import importlib
def run(module,function,args=None):
 import independent778
 importlib.reload(independent778)
 m=importlib.import_module(module);m=importlib.reload(m)
 return getattr(m,function)(**(args or {}))
def refreshbase():
 import base778
 return importlib.reload(base778)

"""Load and authenticate the frozen domain bytecode; all calls use this binary."""
import sys,importlib.machinery,importlib.util
from dd1104_common import *
f=read(R/'DOMAIN1104.json')
for p in f['implementation']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
p=ROOT/f['domain_binary']['path'];assert sha(p)==f['domain_binary']['sha256']
loader=importlib.machinery.SourcelessFileLoader('dd1104_domain',str(p));spec=importlib.util.spec_from_loader('dd1104_domain',loader);module=importlib.util.module_from_spec(spec);sys.modules['dd1104_domain']=module;loader.exec_module(module)
from dd1104_domain import *

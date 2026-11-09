"""Owned copy of the permitted1219 public-book source adapter."""
from m109_1222_models import *
import unicodedata
PUBLIC_PATH=ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json'
defs(ROOT/'scripts/ic1219_stat.py',{'geometry','components','eligible'},globals())
NAMES,FORKS,EDGES=geometry()
def fork(a,b):return FORKS[min(a,b),max(a,b)]
TREE=[(a,b,f)for(a,b),f in FORKS.items()]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
text=(ROOT/'scripts/ic1219_sources.py').read_text().replace("SOURCES1219.json","SOURCES_REFRESH1222.json")
nodes=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in{'Corpus','source_packet'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned1222source','exec'),globals())
COPIES=[(a,ALIGN[a],b,ALIGN[b],34)for group in(range(3),range(3,9))for a,b in itertools.combinations(group,2)]
def book(lang,role,j=0):
 bs=[b['book']for b in read(R/'SOURCES_REFRESH1222.json')['books']if b['language']==lang and b['role']==role];return bs[j%len(bs)]

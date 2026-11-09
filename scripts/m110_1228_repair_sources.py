"""Prospective corrected public-book adapter; original source pins preserved."""
from m110_1228_sources import *
text=(ROOT/'scripts/ic1219_sources.py').read_text().replace('SOURCES1219.json','SOURCES_REPAIR1228.json')
nodes=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in {'Corpus','source_packet'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned1228corrected_source','exec'),globals())
def book(lang,role,j=0):
    bs=[x['book'] for x in read(R/'SOURCES_REPAIR1228.json')['books'] if x['language']==lang and x['role']==role]
    return bs[j%len(bs)]

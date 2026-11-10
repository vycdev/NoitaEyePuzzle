from ms1269_common import *
import html, urllib.request, urllib.parse

def run():
    clock('stage2_sources_before')
    # Pure routines only, with every write redirected to the owned namespace.
    ns=dict(globals());original_dump=dump
    ns['dump']=lambda name,x:original_dump(name.replace('1264',''),x)
    defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available','reserve'},ns)
    ns['reserve']()
    clock('stage2_sources_complete')
if __name__=='__main__':run()

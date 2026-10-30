#!/Users/vycdev/eyeloop/venv/bin/python
import json,time
from report_controls714 import fixture,independent
from report714 import placement,markdown
from bootstrap714 import bootstrap
from independent714 import independent as boot2,render
start=time.monotonic();rows=fixture();target={'D':1,'C':2}
a=placement(rows,target);b=independent(rows,target);assert a==b and markdown(a)==render(b)
x=bootstrap(rows,target);y=boot2(rows,target);assert x==y
print(json.dumps({'status':'PASS','rows':len(rows),'draws_per_table':2000,'tables':len(x),'json_exact':True,'markdown_byte_equal':True,'all_draws_exact':True,'numeric_tolerance':0,'seconds':time.monotonic()-start},indent=2))

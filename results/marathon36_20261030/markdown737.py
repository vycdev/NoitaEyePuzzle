"""Render actual delivered Markdown and audit every table's shape/order."""
from common737 import *
from markdown_it import MarkdownIt
from importlib.metadata import version
import finalize737 as F

clock('markdown_render_before',delivery=True)
parser=MarkdownIt('commonmark').enable('table');rows=[]
paths=[D/'CATALOG.md',D/'TABLES.md',ROOT/'notes/MARATHON36_20261030.md',ROOT/'notes/pending/step737_IDEAS_ROWS.md']
for p in paths:
    tokens=parser.parse(p.read_text());tables=[];table=None;row=None;cell=None
    for t in tokens:
        if t.type=='table_open':table=[]
        elif t.type=='tr_open':row=[]
        elif t.type in ('th_open','td_open'):cell=''
        elif t.type=='inline' and cell is not None:cell+=t.content
        elif t.type in ('th_close','td_close'):row.append(cell);cell=None
        elif t.type=='tr_close':table.append(row);row=None
        elif t.type=='table_close':tables.append(table);table=None
    assert tables,p
    for table in tables:assert all(len(r)==len(table[0]) for r in table),p
    if p.name=='TABLES.md':assert [r[0] for r in tables[0][1:]]==F.ORDER
    if p.name=='CATALOG.md':assert [r[0].split(' / ')[0] for r in tables[0][1:]]==F.ORDER
    if p.name=='step737_IDEAS_ROWS.md':
        assert len(tables[0])-1==17
        assert [r[0] for r in tables[0][1:13]]==['737-'+x for x in F.ORDER]
    html=parser.render(p.read_text());assert '<table>' in html and '</table>' in html
    dest=G/'rendered'/str(p.relative_to(ROOT));dest=dest.with_suffix('.html');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(html)
    rows.append(dict(path=str(p.relative_to(ROOT)),tables=len(tables),data_rows=[len(t)-1 for t in tables],columns=[len(t[0]) for t in tables],rendered_pin=pin(dest)))
# Actual serialized menu rows through the scientific report function AND HTML
# renderer, both branches. This introduces no source group or cohort consumer.
original=F.derived_eligibility();cases=[]
for label in ('NO_ELIGIBLE_ARM','SELECTED'):
    rr=json.loads(json.dumps(original,sort_keys=True))
    if label=='SELECTED':
        for r in rr:r['eligible']=True;r['all_kills']=[]
    result=F.menu_finalizer(rr);assert result['verdict']==label
    rendered=parser.render(F.render(rr,result));assert label in rendered and '<table>' in rendered
    cases.append(dict(branch=label,serialized=True,actual_Markdown_function=True,HTML_rendered=True))
save('MARKDOWN_RENDER_QA.json',dict(status='PASS',renderer='markdown-it-py'+version('markdown-it-py'),files=rows,branch_cases=cases,source_groups=0))
clock('markdown_render_checkpoint',delivery=True)

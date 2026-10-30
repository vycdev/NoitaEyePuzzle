from common662 import *
from finalize662 import ARMS,decision,exact_p
from run662 import entry
from html.parser import HTMLParser

class Parsed(HTMLParser):
    def __init__(self):super().__init__();self.tr=0;self.text=[]
    def handle_starttag(self,t,attrs):self.tr+=t=='tr'
    def handle_data(self,d):self.text.append(d)

def run():
    clock('stage4_preflight_before');cases=[]
    zero=[[False]*4 for _ in range(64)]
    survives=[[False,i<16,False,False] for i in range(64)]
    dependent=[[i<16,False,False,False] for i in range(64)]
    fail=[row.copy() for row in survives];fail[0][2]=None;fail[1][2]=None
    fixtures=[
      ('FAILED_CONTROL',survives,{},['--inject-control-failure']),
      ('READING_WRONG',survives,{},['--inject-reading-failure']),
      ('LOCK_PRESENT',survives,{'eye_label':'LOCK_PRESENT'},[]),
      ('INCONCLUSIVE_NULL',fail,{},[]),
      ('UNPOWERED',survives,{'powered':False},[]),
      ('DP_SURVIVES',survives,{},[]),
      ('DP_LOCK_DEPENDENT',dependent,{},[]),
      ('DP_EQUIVOCAL',zero,{},[]),
      ('FAILED_CONTROL',fail,{'eye_label':'LOCK_PRESENT','reading_correct':False,'powered':False},['--inject-control-failure']),
      ('READING_WRONG',fail,{'eye_label':'LOCK_PRESENT','powered':False},['--inject-reading-failure']),
      ('LOCK_PRESENT',fail,{'eye_label':'LOCK_PRESENT','powered':False},[]),
      ('INCONCLUSIVE_NULL',fail,{'powered':False},[])]
    for i,(expected,rows,overrides,inject) in enumerate(fixtures):
        d=G/'preflight'/str(i);d.mkdir(parents=True,exist_ok=True)
        flags=dict(control_pass=True,reading_correct=True,powered=True,eye_label='LOCK_ABSENT');flags.update(overrides)
        save(d/'ROWS.json',rows);save(d/'FLAGS.json',flags)
        got=entry(['--fixture',str(d/'ROWS.json'),'--flags',str(d/'FLAGS.json'),'--out',str(d),*inject])
        assert got['verdict']==expected,(expected,got)
        html=(d/'REPORT.html').read_text();parser=Parsed();parser.feed(html)
        assert parser.tr==5 and expected in ''.join(parser.text)
        assert json.loads((d/'REPORT.json').read_text())==got
        cases.append(dict(expected=expected,actual=got['verdict'],rows=sha(d/'ROWS.json'),json=sha(d/'REPORT.json'),markdown=sha(d/'REPORT.md'),rendered_html=sha(d/'REPORT.html')))
    assert exact_p(0,0)==1 and exact_p(7,0)==.0078125 and exact_p(6,0)==.015625
    # Null-completion extrema are checked against complete enumeration on two failures.
    rows=[r.copy() for r in survives];rows[0][2]=None;rows[20][2]=None
    from itertools import product
    ps=[]
    for a,b in product((False,True),repeat=2):
        r=[q.copy() for q in rows];r[0][2]=a;r[20][2]=b;ps.append(decision(r,{})['tests']['DP_vs_NULL']['p'])
    bound=decision(rows,{})['tests']['DP_vs_NULL']['p'];assert bound==max(ps)
    save(P/'FINALIZER_CONTROLS.json',dict(status='PASS',frozen_row_order=ARMS,fixtures=cases,all_verdicts_written_and_rendered=True,real_entrypoint_injections=True,missing_completion_enumeration=True))
    clock('stage4_preflight_checkpoint')
if __name__=='__main__':run()

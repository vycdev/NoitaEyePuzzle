"""Prospectively fixed small production routes, no repairs after a weak gate."""
import copy
from domain849 import mini,fixtures,row,spec
from pipeline849 import pipeline
import engine_a849 as engine

# Five lawful routes and nineteen fault routes; none replace full physical mutants.
ROUTES=[
 ('ordinary','PASS',None,None),('empty','PASS',None,None),
 ('transport','PASS',None,None),('impossible','PASS',None,None),
 ('capped','INCOMPLETE',None,None),
 ('wrong_feedback','PHYSICAL','feedback',None),
 ('wrong_reset','PHYSICAL','reset',None),
 ('wrong_voice','PHYSICAL','voice',None),
 ('wrong_bin','PHYSICAL','bin',None),
 ('wrong_inverse','DETECT','inverse',None),
 ('missing_empty','DETECT',None,'missing_empty'),
 ('missing_zero','DETECT',None,'missing_zero'),
 ('free_schedule','DETECT',None,'free_schedule'),
 ('voice_partition','DETECT',None,'voice_partition'),
 ('copy_claim','DETECT',None,'copy_claim'),
 ('decoder_feedback','DETECT',None,'decoder_feedback'),
 ('wrong_verdict','DETECT',None,'verdict'),
 ('truncation','DETECT',None,'truncation'),
 ('suffix','DETECT',None,'suffix'),
 ('missing_fixture','DETECT',None,'missing_fixture'),
 ('suppression','DETECT','feedback','suppression'),
 ('false_complete','DETECT',None,'false_complete'),
 ('recipe','DETECT',None,'recipe'),
 ('naming_null','DETECT',None,'naming_null')]

def run(meter):
    receipts=[];outputs={}
    for name,want,mutation,fault in ROUTES:
        specs=mini();capped=name in ('capped','false_complete')
        if name=='ordinary': specs[-1]=fixtures()[1]
        if name=='empty': specs=[row('e-empty',[spec(4,2,2,0,[])])]
        if name=='transport': specs=[fixtures()[10]]
        if name=='impossible':
            specs=[row('i-N1',[spec(1,1,1,0,[])]),row('i-singletons',[spec(3,2,1,0,[[0,0]])]),
                   row('i-unary-valid',[spec(2,1,1,0,[[0,0],[1,0],[0,0]])])]
        payload,final=pipeline(copy.deepcopy(specs),engine,meter,mutation or 'lawful',capped,fault)
        dec=final['decision'];summ=final['summary']
        if want in ('PASS','INCOMPLETE'):
            ok=final['integrity_ok'] and dec and dec['verdict']==want
        elif want=='PHYSICAL':
            ok=final['integrity_ok'] and dec and dec['verdict']=='FAIL' and sum(summ.get(k,0) for k in ('rule','source','double'))>0
        else:
            ok=(not final['integrity_ok']) or (dec and dec['verdict']=='FAIL')
        receipts.append(dict(name=name,want=want,ok=bool(ok),result=final))
        for file,data in payload.items(): outputs[name+'/'+file]=data
    return receipts,outputs

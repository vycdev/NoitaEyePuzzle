"""Rehearse real-schema comparator entirely on manufactured records."""
import copy,json
import audit_route as r
import batch_orchestration as bo

def rejected(f):
    try:f()
    except ValueError:return
    raise AssertionError('mutation accepted')
text=(0,1,2,1,0,2);counts={(1,1,1):2};mass=r.keymass(counts)
ours={'packet':[{'plaintext':list(text),'coefficients':[[1,1,1,2]],'class_mass':str(mass),'source_likelihood':'1','A_weight':str(mass)}]}
history={'packet':{'classes':[{'plaintext':list(text),'coefficients':{'111':2},'class_mass':str(mass)}]}}
assert bo.historical_comparison(ours,history)['status']=='AGREES'
for mutate in ('class','count','mass','identity'):
    h=copy.deepcopy(history)
    if mutate=='class':h['packet']['classes'][0]['plaintext'][3]=0
    if mutate=='count':h['packet']['classes'][0]['coefficients']['111']=3
    if mutate=='mass':h['packet']['classes'][0]['class_mass']='1'
    if mutate=='identity':h['different']=h.pop('packet')
    rejected(lambda:bo.historical_comparison(ours,h))
row={'L':13,'characters':125,'accuracy':23,'of':32,'median_catalogue':2,'catalogue_range':[1,396],'strict_misses':0,'tie_misses':9,'truth_top_ties':15,'material_ties':15,'tie_width_range':[1,4],'tie_widths':[1,2,4], 'Q1':False,'Q2':True}
profile={'selected_L':13,'hurdle':'Q2','cells':[row]};assert bo.compare_historical_profile(profile,copy.deepcopy(profile))
for key in ('accuracy','strict_misses','tie_misses','material_ties','tie_widths'):
    changed=copy.deepcopy(profile);changed['cells'][0][key]=None
    rejected(lambda:bo.compare_historical_profile(profile,changed))
changed=copy.deepcopy(profile);changed['selected_L']=15;rejected(lambda:bo.compare_historical_profile(profile,changed))
print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','manufactured_catalogue_records':1,'manufactured_profile_rows':1,'mutations_rejected':['class','count','mass','identity','accuracy','strict misses','tie misses','material ties','tie widths','selection']}))

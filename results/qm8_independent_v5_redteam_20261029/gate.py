import json
import pipeline as P
P.clock('formal precheck before')
P.verify();saved=json.loads((P.P/'SAVED_CHECKS.json').read_text());cap=json.loads((P.P/'CAPABILITY.json').read_text());rehearsal=json.loads((P.P/'REHEARSAL_BRANCHES.json').read_text())
assert len(saved['checks'])==16 and len(saved['anchors'])==8 and cap['status']=='PASS' and rehearsal['status']=='PASS'
assert sum(not x['control'] for x in saved['checks'])==8 and sum(x['control'] for x in saved['checks'])==8
assert [x['id'] for x in saved['anchors']].count('Q4')==4 and [x['id'] for x in saved['anchors']].count('TB3')==4
P.save('PRECHECK.json',{'status':'PASS','saved_qm8':16,'anchors':8,'capability':cap['comparison'],'rehearsal':rehearsal['status'],'source_adapter_failure':'First O3 capability attempt used separate 141/TB3 packet source; assertion found no O3 records before calculation. Corrected to step155 O3 producer marathon12, independently recounted 32+32, repeated saved replays and full rehearsal. Initial missing python command also recorded in SAVED_CHECKS.', 'mechanics':'Permutation actions and nonreader FIFO guarantee no repeat in next four emissions: emitted card occupies q3,q2,q1,q0 before return to active sites. All saved keys independently reconstructed and all observed gaps checked.', 'scope':'Informed independent key mixing/FIFO and scatter decoding; shared base TC key factory, RNG primitive, source, detector and card.'})
P.clock('formal precheck PASS checkpoint')

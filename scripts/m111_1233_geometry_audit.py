"""Independent scalar death-proof replay and explicit geometry qualification."""
from m111_1233_common import *
def equal_pattern(a,b):
    return all((a[i]==a[j])==(b[i]==b[j])for i in range(len(a))for j in range(i))
def freeze():
    setup();clock('geometry_audit_freeze');pushed('EYE_CONTRAST1233_R3');access=[json.loads(s)for s in (R/'ACTUAL_ACCESS1233.jsonl').read_text().splitlines()];inputs=[dict(label=x['label'],**x['local'])for x in access if x['call']=='ROOT_FREEZE1233_R3']
    dump('GEOMETRY_AUDIT_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),inputs=inputs,root_receipt=pin(R/'EYE_CONTRAST1233_R3.json'),S3=pin(G/'pins/SKELETON1225.json'),operation='Read the once-sealed9actual packets only for scalar replay of existing first-death certificates and calibration of geometry. For every copy window, compare ALLwithin-window equality pairs, independently of production pattern labels. Record fullS3windows, legacy34cellaligned proxy and the2cellentrance anchors separately.',hypothesis='The old34cellproxy is stronger than actualS3. The known17/18nonliteral claim concerns the2cellanchor comparisons with entrances86/89/92/50/52/54/56/58/60. This is verified, never silently assumed.',key_fits=0,plaintext_reads=0,new_Signal=False))
    checkpoint('stage5 freeze independent death replay and geometry correction audit')
def main():
    setup();pushed('GEOMETRY_AUDIT_FREEZE1233');clock('geometry_audit_start');spec=read(R/'GEOMETRY_AUDIT_FREEZE1233.json');root=read(R/'EYE_CONTRAST1233_R3.json');sk=read(G/'pins/SKELETON1225.json');rows=[];proofs=0;anchors=[86,89,92,50,52,54,56,58,60];old=[54,57,60,50,52,54,56,58,60]
    pairs=list(itertools.combinations(range(3),2))+list(itertools.combinations(range(3,9),2))
    for item in spec['inputs']:
        path=ROOT/item['path'];assert pin(path)=={k:item[k]for k in ('path','bytes','sha256')};ct=read(path)['ct'];literal=[];proxy=[];s3=[]
        for a,b in pairs:
            s,t=anchors[a],anchors[b];literal.append(dict(pair=[a,b],starts=[s,t],length=2,literal=ct[a][s:s+2]==ct[b][t:t+2]))
            s,t=old[a],old[b];proxy.append(dict(pair=[a,b],starts=[s,t],length=34,isomorphic=equal_pattern(ct[a][s:s+34],ct[b][t:t+34]),literal=ct[a][s:s+34]==ct[b][t:t+34]))
        for w in sk['windows']:
            a=ct[w['i']][w['start']:w['end']];b=ct[w['j']][w['other_start']:w['other_end']];s3.append(dict(clause=w['clause'],isomorphic=equal_pattern(a,b),literal=a==b))
        for d in root['rows']:
            receipt=next(x for x in d['own']if x['packet']==item['label']);c=receipt['certificate'];aa,bb,n=c['coordinates'];a=ct[aa[0]][aa[1]:aa[1]+n];b=ct[bb[0]][bb[1]:bb[1]+n];u,v=c['offsets'];assert(a[u]==a[v])!=(b[u]==b[v]);proofs+=1
        rows.append(dict(packet=item['label'],S3=s3,S3_isomorphs=sum(x['isomorphic']for x in s3),S3_literal=sum(x['literal']for x in s3),legacy34=proxy,legacy34_isomorphs=sum(x['isomorphic']for x in proxy),two_cell_anchors=literal,anchor_nonliteral=sum(not x['literal']for x in literal)))
    dump('GEOMETRY_AUDIT1233',dict(utc=utc(),status='PASS_SCALAR_CERTIFICATES',verified_death_certificates=proofs,rows=rows,qualification='Earlier banks and own-root deaths are conditional on all18legacy34celllatentcopies in addition to S3. They are preserved, but that extra proxy is not an observed Eye invariant. R-only pilots never impose this proxy and remain unchanged. Future corrected source hypotheses must use S3isomorphs and2cellanchor nonliterality as separate statistics; new plants and own freezes are required.',owner_gate_credit=0));checkpoint('stage5 scalar death certificates and corrected copy geometry complete');print('GEOMETRY',[(r['packet'],r['S3_isomorphs'],r['S3_literal'],r['legacy34_isomorphs'],r['anchor_nonliteral'])for r in rows],flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()

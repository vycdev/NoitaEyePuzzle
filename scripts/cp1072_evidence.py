"""Code locations and report-only frozen-contract audit; no old jobs run."""
from cp1072_common import *
def excerpt(path,terms):
    lines=Path(path).read_text().splitlines()
    return dict(file=pin(path),lines=[dict(line=i+1,text=s)for i,s in enumerate(lines)if any(t in s for t in terms)])
def main():
    clock('stage1_evidence_before')
    code=[]
    specs=[(3,'m69c_989_menu.cpp',['if(check)','if(v<0)','for(int b=0','depth==1027','leading?1:4']),
      (3,'m69c_989_run.py',['validate_framing','shifted_copies','out[\'hits\']','null904']),
      (1,'m81_1054_engine.cpp',['if(x>=a)','finalize(','if(d==0)','for(int j=0']),
      (1,'m81_1054_eye.py',['MASK','target_lcp','null(cipher','output[\'keys\']']),
      (2,'m82_1061_engine.cpp',['site%3','finalize(','if(b&&fault','canonical(']),
      (2,'m82_1061_eye.py',['no_doubles','null(cipher','out[\'witnesses\']']),
      (2,'ss1062_engine.cpp',['site%3','finalize(','if(b&&fault','canonical(']),
      (2,'ss1062_fold.py',['facts(ct)','null(ct','out[\'witnesses\']']),
      (2,'rt1065_decode_v3.cpp',['observe(','beginbody[t]','finish(s)','countKeys']),
      (2,'rt1065_eye_v3.py',['obj[\'legal_keys\']','physical(','pi='])]
    for lane,name,terms in specs:code.append(excerpt(clone(lane)/'scripts'/name,terms))
    descriptors=[
      ('REQUEST_DRAFT_1009',['results/finnish_wordstart_1009_20261104/REQUEST_DRAFT_1009.json','results/finnish_natural_1004_20261104/FREEZE1004.json'],'NO_PASSAGE_ACCEPTANCE_DECLARED','Frozen1004 says unchanged exact991/993 free-naming consumer, common keyword/naming and9 resets. Only the literal crib menu constrains source letters; copy spans appear in synthetic source and null laws, not in declared key acceptance. This is a frozen-contract report, not inspection of the protected live job.'),
      ('REQUEST_DRAFT_1021',['results/jobqueue_1056_20261105/REQUEST_DRAFT_1021_READY.json','results/whole_message_1021_20261104/GATE1021.json','results/whole_message_1021_20261104/EYE_RUN1021.json'],'NO_PASSAGE_ACCEPTANCE_DECLARED','Frozen whole-message permutation, mapped positional cribs and one paid error/body; copy constraints describe plant construction/null preservation. No detected-passage equality is declared in the legal-key rule. No packaged/live input or output opened.'),
      ('REQUEST_DRAFT_1059_READY',['results/m69run_1059_20261105/REQUEST_DRAFT_1059_READY.json','results/m69run_1059_20261105/TAIL_PACKAGE1059.json'],'NO_PASSAGE_ACCEPTANCE_DECLARED','This1059READY draft is the Finnish positional-crib tail, not the M69 seed suffix. Frozen rule is exactM61_A4,729keywords, shape30/30/30/6/11/6/25/25/25. No passage equality declared. No package or queued job run.'),
      ('1066',['results/a4_census48_1066_20261105/FREEZE1066.json'],'NO_PASSAGE_ACCEPTANCE_DECLARED','Unchanged1019 forced propagation at every729numeric roots, fixed48supplied opening characters and nine independent resets. No naming/language branch or copy-map constraint in the freeze.'),
      ('1067',['results/marathon83_1067_20261105/FREEZE1067.json'],'NO_PASSAGE_ACCEPTANCE_DECLARED','Same1019 forced-root consumer and48-opening shape on fixed candidate menus. Null builder preserves detected isomorphs; no passage equality stated as key acceptance.'),
      ('1068',['results/opening20_1068_20261105/FREEZE1068.json'],'NOT_ADMITTED_NO_EYE_CENSUS','Freeze records failed synthetic calibration, zero Eye/null calls and no admission. The proposed shape is2/2/2/5/9/5/20/20/20; no actual census verdict exists to invalidate.'),
      ('1069',['results/known_root_naming_1069_20261105/PILOT_FREEZE1069.json'],'COPY_DEPENDENT_DECLARED','The constraints field explicitly requires shared-opening equalities plus all18 supplied copy blocks, including exact card relabellings when both entering decks are known. Report only; no Eye run authorized or attempted here.'),
      ('FREEZE1070',['results/exact_census_1070_20261105/FREEZE1070.json'],'NO_PASSAGE_ACCEPTANCE_DECLARED','Pushed freeze states no source identity, window or crib reaches solver; copying is in pilot source geometry and isomorph-null preservation. Production code is outside this audit, so this is a contract-level report only; none of its15machines run here.')]
    out=[]
    for name,paths,status,reason in descriptors:
        pins=[]
        for rel in paths:
            p=ROOT/rel;pins.append(pin(p))
            if name=='FREEZE1070':
                remote=subprocess.check_output(['git','show','origin/main:'+rel]);assert remote==p.read_bytes(),'1070 freeze must be pushed'
        out.append(dict(consumer=name,status=status,reason=reason,descriptors=pins,runs=0))
    write(R/'CONTRACTS1072.json',dict(report_only=True,rows=out,protected_live1009_code_aliases_outputs_read=False,discovery_correction='One accidental read of ec1070_common.py bookkeeping header occurred while resolving common path names; no1070machine implementation,input or result opened and no1070call or write made. Subsequent1070report reads only the pushed FREEZE1070.'))
    # Separately preserve both source geometries; neither is consumed by legality.
    a=definitions(clone(1)/'scripts/m81_1054_model.py',{'target_lcp'})
    copies1054=[(i,[54,57,60][i],j,[54,57,60][j],34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
    groups=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
    copies989=[(bs[i],ss[i],bs[j],ss[j],34)for bs,ss in groups for i in range(len(bs))for j in range(i+1,len(bs))]
    write(R/'CODE_EVIDENCE1072.json',dict(code=code,synthetic1054_1061_1062_copies=copies1054,synthetic989_copies=copies989,synthetic989_entering_history=6,actual_eye_passages=pin(R/'MAPS1072.json'),equalities=dict(native_legality_opening_cribs=0,native_legality_passage_equalities=0,native_legality_other_map_classes=0,read_adapter_opening_forks=36,read_adapter_E1W1_mask='1054 checks exact49cell ciphertext mask; other adapters lengths/range/no-doubles and989also36forks. These authenticate the one input,not candidate plaintext copies.'),no_doubles='Input facts checked by adapters and guaranteed structurally by leading/delayed, arithmetic and reader-swap recipes; no independent candidate filter equates source passages. SD_TRIPLE itself does not guarantee no-doubles; original1065gate explicitly disclosed this and the functional proof records doubles without conditioning.',fault_implication='A same-reset injective machine forces matching reset-prefix plaintext from matching ciphertext prefixes. This is a derived machine property. A shifted passage needs its own entering state and is never forced equal here.'))
    pins=read(R/'PINS1072.json');pins['supplemental_files']=[pin(clone(2)/'results/special_symbol_1062_20261105/generated/engine'),pin(clone(2)/'results/redteam_invariant_1065_20261105/generated/v3/decode_engine')];write(R/'PINS1072.json',pins)
    clock('stage1_evidence_checkpoint',contracts=len(out))
if __name__=='__main__':main()

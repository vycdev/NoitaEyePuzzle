"""Fresh prose-only framing; preserves the earlier mixed-genre raw panels."""
from m113_1243_ccommon import *
import m113_1243_cmodels as cm
import m113_1243_ctail_models as tm
import m113_1243_dmodels as dm
import m113_1243_creadability as cr
import m113_1243_dreadability as dr
def main():
    setup();clock('prose_framing_freeze');disk('prose_framing');models=cm.designs();tail=[]
    for j in range(100):
        p=R/('TAIL'+str(j)+'_FREEZE1243.json')
        if p.exists():tail.append(read(p)['design'])
    dump('SOURCE_PROSE_CORRECTION1243_V2',dict(utc=utc(),finding='Theinitialrawpoolincludedmilitarynamerolls;thefirstfunction-wordfilterstilladmittedoneRoman-historycontentsoutlineinthebaseline. V2alsoexcludesallPG75732frontmatterbeforetheliteralLECTURESONROMANHISTORYbodyheading. Botholdpanelsarepreserved;newseedsgivefreshprosepanels. Preserve originalrawscoresanddevelopmentphysicalcontrols; withdrawtheirnatural-proseinterpretation. Held-backgatebooksarefictionandunchanged; decoder/keysets/caps/charactertruthgradesareunchanged.',development_filter='Paragraph length>=1100normalizedcharacters; EN>=10%tokens from fixedthe/and/of/to/in/that/was/were/with/which/from/had/have/for/on/this/not/by/is/as and>=6distinctsuchwords; FI>=5%fixedfunctionwordsand>=6distinct. No A27scoreselection. Publicbooks/rolesunchanged. Onlydevelopmentdrawschange; held_back_gatebranchisbyte-for-byteunchanged.',future='Use filter for subsequentdevelopmentadmission/pilot/framingdraws, prospectivelyfrozenbeforetheirplants. Sourceuniverseandphysicalencoderunchanged. Oldphysicalwitnessesretaincomponentcreditbutnotnatural-proseframingcredit.',seeds=[1243181000000,1243180999999],groups=[d['name']for d in models+tail+dm.designs()],rule='20freshprosepassagesperfixedgenerator,20freshmatchedlengthrandomstrings; supplied-keyfullencode/decodeandre-encryption,notrecoverycredit. UnchangedA27thresholds. Also20freshunedited1027characterprosepassages. NoEyeaccess.',code=[pin(Path(__file__)),pin(ROOT/'scripts/m113_1243_creadability.py'),pin(ROOT/'scripts/m113_1243_dreadability.py')],before_fresh_prose_panels=True));checkpoint('freeze prose-only development framing correction before fresh panels');cr.prepare();dr.prepare();baseline=[];bulk=[]
    for j in range(20):
        lang=('EN','FI')[j%2];p,prov=cr.natural(lang,(j//2)%2,'development',1027,1243181000000+j);baseline.append(dict(case=j,language=lang,source=prov,A27=cr.score(p),preview=''.join(ABC[v]for v in p[:160])))
    groups=[]
    for gi,(d,m,rb)in enumerate([(d,cm,cr)for d in models]+[(d,tm,cr)for d in tail]+[(d,dm,dr)for d in dm.designs()]):
        rr=[]
        for j in range(20):
            seed=1243181100000+gi*1000+j;lang=('EN','FI')[j%2];n=len(m.data_cells(d['recipe']))-m.checks(d['recipe']);p,prov=rb.natural(lang,(j//2)%2,'development',n,seed);ct,meta=m.header(seed);key=random.Random(str(seed)+':key').randrange(d['count']);ct=m.encode(d['recipe'],key,p,ct);q=m.decode(d['recipe'],key,ct);assert q['status']=='LEGAL'and q['plaintext']==p and m.encode(d['recipe'],key,p,ct)==ct;rng=random.Random(str(seed)+':noise');noise=[rng.randrange(27)for _ in p];rr.append(dict(case=j,language=lang,source=prov,A27=rb.score(p),random_A27=rb.score(noise)));bulk.append(dict(design=d['name'],seed=seed,key=key,plaintext=p,ct=ct))
        groups.append(dict(name=d['name'],hypothesis='expanded'if m is dm else'S3',n=20,characters=n,generator_accepted=sum(r['A27']['accepted_v3']for r in rr),random_accepted=sum(r['random_A27']['accepted_v3']for r in rr),rows=rr));print('PROSE_FRAME',d['name'],groups[-1]['generator_accepted'],groups[-1]['random_accepted'],flush=True)
    path=G/'answers/prose_framing_packets_v2.json';write(path,bulk);dump('A27_PROSE_FRAMING1243_V2',dict(utc=utc(),baseline=dict(n=20,accepted=sum(r['A27']['accepted_v3']for r in baseline),rows=baseline),groups=groups,bulk=pin(path),primary_natural_prose_panel=True,original_raw_panels_preserved=True,rule_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',no_threshold_change=True));checkpoint('fresh prose-only A27generator framing with supplied-key exact replays')
if __name__=='__main__':main()

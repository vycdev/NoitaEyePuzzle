"""Prepare independent STERN17 controls; defer Eye meaning until its receipt."""
from jc1215_common import *
def main():
    prep=(ROOT/'scripts/jc1215_prepare.py').read_text().replace("'jc1215_prepare.py'","'jc1215_stern_prepare.py'").replace("'jc1215_campaign.py'","'jc1215_stern_campaign.py'")
    prep=prep.replace("def prepare(name='M1_BEATTY17',seedbase=1215000000):", "def prepare(name='M1_STERN17',seedbase=1215010000):")
    prep=prep.replace("else 'M1_BEATTY17',int(sys.argv[2]) if len(sys.argv)>2 else 1215000000", "else 'M1_STERN17',int(sys.argv[2]) if len(sys.argv)>2 else 1215010000")
    prep=prep.replace("before_solving=True,blinding=", "pre_Eye_synthetic_precheck=True,Eye_meaning_rule='PENDING until the existing frozen Eye verdict is complete; then apply the predeclared root comparison without any solver or input change',before_solving=True,blinding=")
    (ROOT/'scripts/jc1215_stern_prepare.py').write_text(prep)
    campaign=(ROOT/'scripts/jc1215_campaign.py').read_text().replace("def campaign(name='M1_BEATTY17'):","def campaign(name='M1_STERN17'):").replace("else 'M1_BEATTY17')","else 'M1_STERN17')")
    needle="        dump('EYE_CONTRAST1215_'+name,dict(utc=utc(),rows=rows"
    campaign=campaign.replace(needle,"        if verdict=='YES':verdict='PENDING_EYE_VERDICT'\n"+needle)
    campaign=campaign.replace('if remaining>cap+RESERVE+10 and time.monotonic()-started+cap<6000:', 'if remaining>60+RESERVE+10 and time.monotonic()-started+60<6000:')
    campaign=campaign.replace("d=call(spec,cap,tag+'_DEPTH',True)", "d=call(spec,60,tag+'_DEPTH60',True)")
    campaign=campaign.replace("r['depth']=d.get('max_cell_depth')", "r['depth']=d.get('max_cell_depth');r['depth_scope']='Separate60s observational replay; original frozen CAPPED output omits maximum depth and remains UNKNOWN'")
    (ROOT/'scripts/jc1215_stern_campaign.py').write_text(campaign)
    dump('STERN_PRECHECK_ADAPTER1215',dict(utc=utc(),sources=[pin(ROOT/'scripts/jc1215_stern_prepare.py'),pin(ROOT/'scripts/jc1215_stern_campaign.py')],original_sources=[pin(ROOT/'scripts/jc1215_prepare.py'),pin(ROOT/'scripts/jc1215_campaign.py')],scope='Independent synthetic preparation while worker waits at a phase boundary. Exact same frozen decoder, design, framing, source law,1800s budget and success rule. Fresh source seeds1215010000+i and key seeds1215010100+i. No Eye-meaning claim until the frozen Eye verdict exists; no Eye payload access.'))
if __name__=='__main__':main()

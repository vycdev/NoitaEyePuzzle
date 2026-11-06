from pe1115_common import *
# Reuse the repaired fail-closed administrative audit definitions, not its main.
STEPS={1004,*range(1006,1116)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','kt1110','m91_1114','marathon91','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
defs(ROOT/'scripts/nt1113_stage0.py',{'allowed','audit'},globals())
def main():
 clock('stage0_before');inv=audit()
 # Reserve public catalogue IDs; only catalogue metadata is fetched here.
 candidates=[];catalogues=[]
 for offset in [1601,1626,1651,1676,1701,1726,1751,1776]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}';p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=25).read());candidates+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));catalogues.append(dict(url=url,artifact=pin(p)))
 chosen=sorted(set(candidates)-set(inv['ids']));assert len(chosen)>=8
 write(R/'RESERVATIONS1115.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='fresh_prose_candidate')for b in chosen],catalogues=catalogues,seeds=dict(pilot=list(range(1115200000,1115200004)),pilot_null=list(range(1115250000,1115250004)),eye_null=list(range(1115300000,1115300004)),gate=list(range(1115400000,1115400004)),gate_null=list(range(1115450000,1115450004)))))
 cat=read(ROOT/'results/lettertick_1105_20261106/CATALOGUE_FREEZE1105.json');assert len(cat['members'])==702
 # The synthetic retained list is expressly allowlisted; no actual packet is opened.
 src=ROOT.with_name('NoitaEyePuzzle-lane3')/'generated/lt1105/retained_members.json';ms=read(src);assert len(ms)==341;assert all(m in cat['members']for m in ms);write(R/'MEMBERS1115.json',ms)
 files=['AGENTS.md','scripts/lt1105_model.py','scripts/lt1105_independent.py','scripts/lt1105_controls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/lb1095_controls.py','scripts/fs1076_selector.py','scripts/fs1076_score.cpp','scripts/ec1075_readability.py','scripts/m74g_1014_v3.py','scripts/c1k1_eye_frame933.py','results/lettertick_1105_20261106/CATALOGUE_FREEZE1105.json','results/free_select_1076_20261105/SELECTOR1076.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json']
 write(R/'PINS1115.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,stage_deadlines_seconds=[900,3900,7200,9600,11400,12600],files=[pin(p)for p in files],members=pin(R/'MEMBERS1115.json'),retained_source=pin(src),packet_metadata_prefix='92163ee3',packet_framing='933; metadata only, no packet read/hash',detector='frozen751 plus independent1065',passage_map_metadata='18 detected spans, lengths25-34,12merged windows,7closure cycles; task supplied, no map glyph content read',selector_table_sha256=TABLE_SHA,A27v3_sha256=V3_SHA,owner_gate='3/4fresh>=98%characters; all residuals certified same ciphertext under legal key; exact whole-packet reencryption; unique plaintext exact; matched nulls unreadable; freeze and seal before reveal',max_workers=2,Eye_reads=0,forbidden=['kt1110','m91_1114','long-job copies','m69_queue_1082/generated','scratch/private fixture']))
 (ROOT/'notes/PASSEQ_20261106.md').write_text('# PASSEQ — step 1115, lane 2\n\nStarted 2026-11-06T08:56:05Z. Hard limit 12,600 awake seconds. Stage 0 pins and fail-closed source reservations completed without reading or hashing the Eye packet.\n')
 (ROOT/'notes/pending/step1115_IDEAS_ROWS.md').write_text('PASSEQ tests exact source-copy equations for LETTER_TICK on fresh synthetic prose. Actual puzzle access remains conditional on the pushed power, price and owner gates.\n')
 clock('stage0_complete',metadata_observations=inv['observations'],reserved=len(chosen));checkpoint('stage0 pins and fail-closed reservations')
if __name__=='__main__':main()

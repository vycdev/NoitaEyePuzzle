"""Safe numeric-descriptor freshness, persona and structure pins before plants."""
from m84_1073_common import *
STEPS={1004,*range(1006,1074)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_filter1073','exec'),globals());inv=globals()['audit']('1073')
 candidates=[];cats=[]
 for offset in [2501,2526,2551]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}'
  p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=40).read());candidates.extend(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));cats.append(dict(url=url,pin=pin(p)))
 candidates=sorted(set(candidates)-set(inv['ids']));random.Random(1073000000).shuffle(candidates);chosen=candidates[:40];assert len(chosen)>=32,len(chosen)
 write(R/'RESERVATIONS1073.json',dict(status='RESERVED_BEFORE_PLANTS',reserved_ids=chosen,used_ids=[],books=[dict(book=b,A=27,language='en',role='prospective_prose')for b in chosen],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},catalogues=cats,seeds='1073xxxxxx',source='Fresh public normalized book prose, joined at declared tree/mask boundaries; no detected passage copied by assumption.',plant_count=0))
 notes=[ROOT/'notes/IDEAS.md',*sorted((ROOT/'notes').glob('*MARATHON*'))]
 stems={'marquetry veneer cutter':['marquet','veneer cutter'],'tapestry cartoon pricker':['tapestry','cartoon pricker'],'snowmaking nozzle technician':['snowmak','nozzle technician'],'theremin pitch calibrator':['theremin','pitch calibrator']}
 personas=[]
 for name,qs in stems.items():
  hits=[dict(path=str(p.relative_to(ROOT)),query=q,line=i+1,text=line)for p in notes for i,line in enumerate(p.read_text().splitlines())for q in qs if q in line.lower()]
  personas.append(dict(name=name,stems=qs,hits=hits));assert not hits,(name,hits)
 write(R/'PERSONAS1073.json',dict(personas=personas,files=[pin(p)for p in notes],roles='Four reasoning perspectives of this executor; no subagents. Exact stems searched in all requested notes.'))
 scorer=ROOT/'results/marathon74_gates_1014_20261104/SCORER1014.json'
 adapter=ROOT.with_name('NoitaEyePuzzle-lane2')/'scripts/rt1065_safe_screen.py'
 files=[adapter,scorer,ROOT/'scripts/c1k1_eye_frame933.py',ROOT/'scripts/efrt959_frame.py',ROOT/'scripts/an1063_stage0.py',ROOT/'scripts/ac1066_stage0.py',ROOT/'scripts/m74g_1014_v3.py',ROOT/'scripts/m74g_1014_scorer.py']
 write(R/'PINS1073.json',dict(start_utc=START.isoformat(),files=[pin(p)for p in files],framed_packet_sha256_metadata_only=PACKET_SHA,raw_sha256_metadata_only=RAW_SHA,A27_v3_sha256=V3_SHA,readability_authentication='SCORER1014 metadata; excluded original rule path never opened',observed_structure=dict(lengths=L,labels=83,opening_tree=TREE,e1_w1_mask='='*24+'!'*4+'='*4+'!'*4+'='*13,no_adjacent_doubles=True),structure_basis='933 adapter exact assertions and public prior933 receipt; new direct packet recomputation is delayed until the first gated Eye stage.',safe_screen=dict(status='CONDITIONAL_ONLY',machine_excluded=False,ranking='Equal report-only rank for every recipe; no plaintext copy provenance exists.'),workers=1,threads=1,hard_limit_seconds=12600,stage_deadlines_seconds=[1200,3300,10200,12000],owned=['scripts/m84_1073*','results/marathon84_1073_20261105/','generated/m84_1073/','notes/MARATHON84_20261105.md','notes/IDEAS.md','README.md','research-map.html','research-map.json'],eye_content_read=False,protected1009_touched=False))
 clock('stage0_complete',observations=inv['observations'],missing_steps=inv['missing_steps'],reserved=len(chosen));checkpoint('reserve fresh sources and pin personas and observations before builds')
if __name__=='__main__':main()

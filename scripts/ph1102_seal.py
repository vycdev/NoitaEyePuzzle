"""Pre-Eye agreement seal for cached unary masks and the exact decoder build."""
from ph1102_models import *
def main():
 clock('stage1_decoder_seal_before');cat=read(R/'CATALOGUE1102.json');assert cat['status']=='FROZEN';screen=read(G/'catalogue_screen.json');members=read(ROOT/cat['members']['path']);cases=[];total=0
 for p in read(R/'PRICE_PILOT1102.json')['cases']:
  c=screen['exposed'][p['case']];true=next(e['member'] for e in members if e['member']['name']==p['true_member']);ct=encode(true,c['plaintext'],c['naming']);rows=read(ROOT/p['result']['member_calls']['path']);tick=time.monotonic()
  for r in rows:
   assert 'output' in r,'Exposed price call incomplete';raw=(ROOT/r['output']['path']).open().read(65536);match=re.search(r'"initial_domains":\s*',raw);assert match;initial=json.JSONDecoder().raw_decode(raw,match.end())[0];d=unary(r['member'],ct);actual={str(y):[x for x in range(83) if v>>x&1] for y,v in sorted(d.items())};assert actual==initial;total+=1
  cases.append(dict(family=p['family'],case=p['case'],all_domain_dictionaries=len(rows),including_file_read_seconds=time.monotonic()-tick,original_uncached_unary_seconds=p['unary_seconds']))
 write(R/'UNARY_CACHE_AGREEMENT1102.json',dict(status='PASS',before_any_Eye_access=True,domain_dictionaries=total,disagreements=0,cases=cases,scope='The naming census and selector are unchanged. Cache only repeated public occupied-set bitmasks. All cached unary dictionaries equal the independently accumulated dictionaries in every exposed price census output. Original slower price forecast remains a conservative forecast. No model, source, cap or selection change.'))
 files=[ROOT/'scripts'/p for p in ['ph1102_models.py','ph1102_selector.py','ph1102_science.py','m87_1091_census.py','bs1094_select.py','fs1076_score.cpp','rt1065_screen.py','rt1065_native.cpp','m61_core751.cpp','m86_1084_nulls.py','m81_1054_model.py']]+[G/p for p in ['score','independent.dylib','frozen751.dylib']]+[ROOT/'generated/fs1076/selector27.bin']
 write(R/'DECODER_SEAL1102.json',dict(status='FROZEN_BEFORE_EYE',files=[pin(p) for p in files],cache_agreement=pin(R/'UNARY_CACHE_AGREEMENT1102.json'),catalogue=pin(R/'CATALOGUE1102.json'),python=sys.version,platform=sys.platform,workers=1,threads=1,Eye_content_read=False));clock('stage1_decoder_seal_complete',domain_dictionaries=total);checkpoint('stage1 seal exact decoder build and cached unary agreement before Eye access')
if __name__=='__main__':main()

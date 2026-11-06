"""Document cache-path repair for the strictly report-only A27 card."""
from ws1093_common import *
def main():
 old=next(p for p in read(R/'EXECUTION_PINS1093.json')['wrappers'] if p['path']=='scripts/ws1093_eye.py')
 oldblob=subprocess.check_output(['git','show','e6e616af3:scripts/ws1093_eye.py']);assert hashlib.sha256(oldblob).hexdigest()==old['sha256']
 patch=subprocess.check_output(['git','diff','HEAD','--','scripts/ws1093_eye.py'],text=True)
 expected="+   if not src.exists():src=ROOT/f'generated/fs1076/books/TRAIN{bid}.txt'"
 assert expected in patch and 'census(' not in patch and 'ranked(' not in patch
 sources=[pin(ROOT/f'generated/fs1076/books/TRAIN{bid}.txt') for bid in [11,84]]
 write(R/'A27_REPORT_ADAPTER1093.json',dict(before_any_eye_access=True,reason='Original1075cache absent; identical declared public PG11/84 inputs available in1076cache. Add fallback path exactly as1091reportadapter; unchanged equations, threshold, selector, census, budget and gate. No Eye class has been opened.',old_wrapper=old,new_wrapper=pin(ROOT/'scripts/ws1093_eye.py'),source_pins=sources,patch=patch,A27_v3_report_only=True))
 checkpoint('document report-only public training cache adapter before Eye access')
if __name__=='__main__':main()

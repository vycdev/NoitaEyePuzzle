"""Authenticate all explicit930 freezes without accessing Eye arrays or answers."""
from c1k1_eye_common933 import *
import shutil
def main():
    checkpoint('stage0_before_pins'); start=time.monotonic(); rows=[]
    def check(path, expected, source):
        actual=sha(path); rows.append(dict(path=str(path.relative_to(ROOT)),sha256=actual,expected=expected,source=source,pass_pin=actual==expected))
        assert actual==expected, ('FAILED_CONTROL',str(path))
    gate=read(F/'GATE_FREEZE.json'); package=read(F/'EYE_PACKAGE_FREEZE.json')
    for name,obj in [('GATE_FREEZE.json',gate),('EYE_PACKAGE_FREEZE.json',package)]:
        for field in ['pins','copied904_parent_pins']:
            for p,h in obj.get(field,{}).items(): check(ROOT/p,h,name+':'+field)
    for p,h,source in [
        (F/'GATE_C1K1_A27.md',gate['document_sha256'],'gate document'),
        (F/'GATE_C1K1_A27.md','3f6d205847ee23e20a068f070dafdb86ae5105029b5413e6f818c8051df19161','task pin'),
        (ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md','cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69','task A27 pin'),
        (F/'GATE_SOURCES.json',gate['source_manifest_sha256'],'gate sources'),
        (F/'EYE_RUN_C1K1.md',package['document_sha256'],'eye document'),
        (F/'GATE_FREEZE.json',package['gate_freeze_sha256'],'eye gate freeze'),
        (F/'GATE_RESULT.json',package['gate_result_sha256'],'eye gate result'),
        (F/'DEPENDENCY_AUDIT.json',package['supplemental_dependency_audit_sha256'],'eye dependency audit'),
        (F/'generated/PACKAGE_V1_EYE_PACKAGE_FREEZE.json',package['supersedes_preserved_freeze_sha256'],'preserved historical freeze'),
    ]: check(p,h,source)
    # The source manifest is public-book provenance, never evaluator answers.
    for row in read(F/'GATE_SOURCES.json')['rows']:
        check(F/'generated/books'/f"text{row['book']}.txt",row['normalized_sha256'],'gate source manifest')
    for row in read(F/'DEPENDENCY_AUDIT.json')['rows']:
        if row['book'] in [11,84,98]:
            check(F/'generated/books'/f"text{row['book']}.txt",row['normalized_sha256'],'training/stand-in provenance')
    for rel in ['census.dylib','eye_null904.dylib','lm27.npy','books/text11.txt','books/text84.txt','books/text98.txt']:
        shutil.copyfile(F/'generated'/rel,G/rel)
        assert sha(F/'generated'/rel)==sha(G/rel)
    write(R/'PINS.json',dict(pass_pins=True,rows=rows,all_hash_fields_resolved=True,actual_eye_read=False))
    charge('stage0_pins_and_owned_dependency_copies',time.monotonic()-start)
    charge('administration_startup_build_closeout_reserve',120)
    checkpoint('stage0_pins_pass',hash_checks=len(rows))
if __name__=='__main__':main()

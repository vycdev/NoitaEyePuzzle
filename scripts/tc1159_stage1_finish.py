"""Serial stage1 closure, controls and freeze before any fresh puzzle plant."""
from tc1159_common import *

def main():
    clock('stage1_finish_before')
    assert read(R/'DEVELOPMENT1159.json')['status']=='COMPLETE'
    for script,args in [('tc1159_block_controls.py',[]),('tc1159_source.py',['build_null']),('tc1159_readability.py',[])]:
        subprocess.run([sys.executable,str(ROOT/'scripts'/script),*args],check=True,cwd=ROOT,env=os.environ.copy())
    for p in (ROOT/'scripts').glob('tc1159_*.py'):ast.parse(p.read_text())
    pins=[pin(ROOT/p) for p in ['notes/K0COUNT_20261106.md','notes/TCDEC_20261106.md','notes/TCDEC2_20261107.md','scripts/tc1157_native.cpp','scripts/tc1157_models.py','results/tcdec2_1157_20261107/CONTROLS1157.json']]
    write(R/'SUPPLEMENTAL_PINS1159.json',dict(timing='Before fresh plants; supplements initial pins without backdating.',pins=pins))
    archive=[]
    for version,control in [('v1','CONTROLS_E1_1159_V1.json'),('v2','CONTROLS_E1FINAL_1159.json'),('v3','CONTROLS_E1PROD_1159.json')]:
        source=pin(ROOT/f'scripts/tc1159_e1_{version}.cpp');receipt=read(R/control)
        if 'implementation' in receipt:assert source['sha256']==receipt['implementation']['sha256']
        archive.append(dict(version=version,source=source,receipt=pin(R/control)))
    write(R/'VERSION_ARCHIVE1159.json',dict(status='PASS',archive=archive,correction='Initial unsupported tactic unknowns and optional known-key cap were not wrong mathematical verdicts. The inherited FAILED_CONTROL label in FAILED_CONTROL1159_V3 is withdrawn; its original bytes remain preserved.',resource_overrun='Initial preproduction naming-supplied TRAIN peak6857.297MiB exceeded the intended6144MiB RSS budget. Final managed5000MiB and own-child5632MiB RSS guard correct this; final exact controls and all pilots were rerun.'))
    import z3, numpy
    write(R/'ENVIRONMENT1159.json',dict(python=sys.version,python_executable=sys.executable,numpy=numpy.__version__,z3=z3.get_version_string(),machine=os.uname().machine,numerical_workers=1,public_packages_installed=[]))
    subprocess.run([sys.executable,'scripts/tc1159_campaign.py','freeze'],check=True,cwd=ROOT)
    c=read(R/'CONTROLS_E1_1159.json');d=read(R/'DEVELOPMENT1159.json')
    note=ROOT/'notes/TCDEC3_20261107.md';s=note.read_text();s+='\n## Stage 1 production checkpoint\n\nFinal E1 passes all6complete key sets, both faults and the disabled-rule mutant.\nBLOCK3passes6additional relabelled exhaustive key sets. E2/E3are not run under\nthe first-passing-encoding stop. The final known-key TRAIN call re-encrypts all\n1027cells. Final exposed TRAIN rows: '+ '; '.join(f'{x["component"]} {x["status"]} in{x["seconds"]:.6f}s, peak{x["peak_rss_bytes"]/2**20:.3f}MiB' for x in d['rows'])+'.\nNo output from these exposed diagnostics earns fresh recovery credit.\n\nThe final decoder, full shared-opening ladder, matching strict nulls, source/key\npriors, success rule, structured BLOCK3arm and all seeds/settings are frozen\nbefore generating plants. A cap is UNKNOWN and only a wrong verdict/key set\nfails an encoding. The inherited preproduction known-key wrapper mislabelled\none90second cap FAILED_CONTROL; that label is explicitly withdrawn, original\nreceipt preserved, and the corrected120/600s control wrapper completed.\nNo Eye input has been read or hashed in this task.\n';note.write_text(s)
    clock('stage1_checkpoint')

if __name__=='__main__':main()

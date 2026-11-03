"""Pre-plant immutable code/input/binary commitment for step990."""
from m70_990_common import *

def main():
    assert not list((G/'answers').glob('*.json')),'Plants already exist'
    scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m70_990_*'))if p.is_file()}
    files={str(p.relative_to(ROOT)):sha(p)for p in [R/'PINS990.json',R/'EXTRACT990.json',R/'PROPOSALS990.json',R/'MENUS990.json',R/'SOURCES990.json',R/'SOURCE_FREEZE990.json',G/'engine_cl',G/'engine_short',G/'null.dylib',G/'cross972.dylib',G/'sweep']}
    for p in read(R/'PROPOSALS990.json')['proposals']:
        if p['kind']=='B':
            for field in ['menu_path','binary_path']:files[p[field]]=sha(ROOT/p[field])
    write(R/'RUN_FREEZE990.json',dict(before_any_plant=True,before_eye_access=True,scripts=scripts,files=files,compiler=subprocess.check_output(['clang++','--version'],text=True),framing='c0 excluded; nine original public reset bodies E1,W1,E2,W2,E3,W3,E4,W4,E5; 1027 positions.',owner_rule='98% plus proven ciphertext equivalence, exact when plaintext unique. This finite whole-key menu requires one exhaustive exact hidden-key/text recovery per successful plant; >=3/4 and zero matched-null keys.',caps='Each full-domain sweep at most1200 seconds; no adaptive extensions. Frozen input, output selection and acceptance. One serial numerical worker.',answers='Separate generated answers and solver input/output files, procedural same-executor sealing, not independent human blinding.',copyright='Never commit archives, executables, extracted members, complete tables, menus or source text. Metadata/hashes only.'))
    clock('2 freeze ready checkpoint',scripts=len(scripts),files=len(files))
if __name__=='__main__':main()

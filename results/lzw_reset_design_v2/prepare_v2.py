from pathlib import Path
src=Path('results/lzw_reset_design_v1/design.py').read_text(encoding='utf-8')
start=src.index('def extract_bodies_only(path):')
end=src.index('\ndef cert_intervals(rows):', start)
replacement='''def extract_bodies_only(path):
    # The complete saved repeated-pair certificate result is authorized.
    obj = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(obj, dict) or not isinstance(obj.get("bodies"), list):
        raise ValueError("saved result has no bodies certificate array")
    return obj["bodies"]

'''
src=src[:start]+replacement+src[end+1:]
src=src.replace('"protocol": "lzw_reset_design_v1"','"protocol": "lzw_reset_design_v2"')
src=src.replace('results/lzw_reset_design_v1/DESIGN_RESULT.json','results/lzw_reset_design_v2/DESIGN_RESULT.json')
src=src.replace('"root_certificate_fields_read": "first top-level bodies array only; body/forward/reverse/pair/positions fields"','"root_certificate_fields_read": "complete saved result JSON; calculations use bodies/body/forward/reverse/pair/positions/length fields"')
src=src.replace('"root_certificate_path": "results/lzw_pair_root_v1/ACTUAL_RESULT.json"','"root_certificate_path": "results/lzw_pair_root_v1/ACTUAL_RESULT.json"')
Path('results/lzw_reset_design_v2/design.py').write_text(src,encoding='utf-8',newline='\n')

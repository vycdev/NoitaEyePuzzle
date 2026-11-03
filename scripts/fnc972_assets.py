from fnc972_common import *
import shutil
def main():
 clock('stage0_asset_completion_before');p=Path.home()/'code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json';h=sha(p);assert h=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 rows=[dict(path=str(p),sha256=h,hash_only=True,parsed=False)]
 freeze=read(ROOT/'results/form_templates_20261102/EYE_FREEZE.json')['files']
 for name in ['MENU.json','GROUPS.json']:
  rel='results/form_templates_20261102/generated/'+name;src=Path.home()/'code/NoitaEyePuzzle-lane2'/rel;assert sha(src)==freeze[rel];dest=G/name;shutil.copyfile(src,dest);rows.append(dict(source=str(src),copy=str(dest.relative_to(ROOT)),sha256=sha(dest),pinned_by='944 EYE_FREEZE'))
 write(R/'ASSETS.json',rows);clock('stage0_asset_completion_checkpoint',menu_entries={a:len(v)for a,v in read(G/'MENU.json')['alphabets'].items()})
if __name__=='__main__':main()

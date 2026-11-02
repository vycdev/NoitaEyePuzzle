from common872 import *
from source872 import BOOKPATH
def main():
 clock('main_freeze_before');assert read(D/'POWER.json')['pass_power'];assert read(D/'FINAL_PATH_CONTROL.json')['status']=='PASS'
 files=sorted([*D.glob('*.py'),*D.glob('*.cpp'),*D.glob('*.cjs'),D/'PROTOCOL.json'])
 inputs=[ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json',ROOT/'results/eye_return_ties_20261030/SITES.json',ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json',BOOKPATH]
 write(D/'INPUTS.json',dict(owned_paths=['results/source_gap_shape_20261102/','notes/SOURCE_GAP_SHAPE_20261102.md','notes/pending/step872_IDEAS_ROWS.md'],read_only_public_books=str(BOOKPATH),inputs=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in inputs],raw_Eye_reads=0,raw_Eye_hashes=0,private_fixture_reads=0))
 write(D/'MAIN_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),selection=read(D/'SELECTION.json'),power=read(D/'POWER.json'),main_n=1024,null_n=512,files=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in files],note='Scientific source/key/codec/observer/reducer/label code and rules pinned before main. No sealing commit is required or used. New delivery-only files may be added later.'))
 checkpoint('stage4_before',n=1024,null_n=512)
if __name__=='__main__':main()

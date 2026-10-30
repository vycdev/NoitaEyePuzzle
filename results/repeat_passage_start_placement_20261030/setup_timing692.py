#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,shutil,time,json,datetime
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';OLD=pathlib.Path('results/repeat_map_delay_tension_20261030');PUB=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/public');dest=G/'setup_timing';t=time.monotonic()
dest.mkdir(exist_ok=False);shutil.copytree(OLD/'reused611',dest/'reused611',ignore=shutil.ignore_patterns('__pycache__','*.pyc'));shutil.copy2(OLD/'worker661.cjs',dest/'worker661.cjs');shutil.copy2(OLD/'PROTOCOL.json',dest/'PROTOCOL.json');shutil.copytree(PUB,dest/'public')
(D/'SETUP_TIMING.json').write_text(json.dumps(dict(seconds=time.monotonic()-t,measurement='repeat of closure/public copy into empty owned storage after main; original setup was not separately timed',completed=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')

import sys,pathlib,runpy
R=pathlib.Path(__file__).resolve().parents[2];sys.argv=[str(R/'scripts/build_research_map.py')];runpy.run_path(sys.argv[0],run_name='__main__')

"""Single-job entry point for the owner-authorized static Noita puzzle trace.
No automatic continuation and no executable launch are provided here.
"""
import argparse,subprocess,sys
from pathlib import Path
from common import clock
COMMANDS={'setup':'setup.py','discover':'discover.py','census':'census.py','controls':'controls.py','ghidra':'ghidra.py','source-coverage':'source_coverage.py','prepare-review':'prepare_review.py','reconcile':'reconcile.py','developer':'devscan.py','map-writers':'map_writers.py','lifecycle':'lifecycle.py','lua-sources':'lua_sources.py','reset-tables':'event_tables.py'}
def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=COMMANDS);p.add_argument('args',nargs=argparse.REMAINDER);a=p.parse_args()
 if a.command!='setup':clock('trace_command_'+a.command)
 child=[sys.executable,'-B',str(Path(__file__).with_name(COMMANDS[a.command])),*a.args]
 raise SystemExit(subprocess.run(child).returncode)
if __name__=='__main__':main()

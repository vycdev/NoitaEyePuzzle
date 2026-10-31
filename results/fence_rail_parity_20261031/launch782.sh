#!/bin/zsh
# Run from repository root, a non-login shell, with pipe stdin/stdout.
exec /Users/vycdev/eyeloop/venv/bin/python -I -S -B -c "print('782_BOOT_OUTER',flush=True);import faulthandler;faulthandler.enable();import runpy,sys;sys.argv=['results/key_selected_return_20261031/boot754.py','results/fence_rail_parity_20261031/outer782.py',*sys.argv[1:]];runpy.run_path(sys.argv[0],run_name='__main__')" "$@"

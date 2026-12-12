"""Compile one W549 helper with temporary files confined to the work directory."""
import os
from pathlib import Path
import subprocess

from trial import BULK

HERE = Path(__file__).resolve().parent


def compile_helper(name, directory=BULK):
    directory.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(directory),
               CLANG_MODULE_CACHE_PATH=str(directory / 'modules'))
    # Avoid the system compiler shim, which tries to create an external cache.
    clang = Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    compiler = str(clang) if clang.is_file() else 'clang++'
    sdk = clang.parents[2] / 'SDKs/MacOSX.sdk'
    if sdk.is_dir():
        env.setdefault('SDKROOT', str(sdk))
    target = directory / name
    subprocess.run([compiler, '-std=c++17', '-O3', str(HERE / (name + '.cpp')),
                    '-o', str(target)], check=True, env=env)
    return target

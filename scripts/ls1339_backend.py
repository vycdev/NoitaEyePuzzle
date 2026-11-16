"""Rebuild MLX 0.32.4's CPU library in LEARNSTART-owned ignored storage.

The shared virtual environment is read only. Uses upstream CMake's supported
MLX_BUILD_METAL=OFF option, with at most two compiler workers.
"""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "generated/ls1339"
PY = "/Users/vycdev/eyeloop/venv/bin/python"
SOURCE = "https://codeload.github.com/ml-explore/mlx/tar.gz/refs/tags/v0.32.4"


def run(args, log, timeout):
    with (G / "tmp" / log).open("w") as stream:
        child = subprocess.Popen(list(map(str, args)), cwd=ROOT, stdout=stream,
                                 stderr=subprocess.STDOUT, env=os.environ)
        try:
            status = child.wait(timeout=timeout)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
    if status:
        raise RuntimeError((log, status))


def main():
    for directory in (G / "tmp", G / "cache"):
        directory.mkdir(parents=True, exist_ok=True)
    (G / ".gitignore").write_text("*\n")
    os.environ.update(TMPDIR=str(G / "tmp"), PIP_CACHE_DIR=str(G / "cache/pip"),
                      PYTHONPATH=str(G / "build_tools"), VECLIB_MAXIMUM_THREADS="1")
    os.nice(10)
    archive = G / "mlx-v0.32.4.tar.gz"
    if not archive.exists():
        with urllib.request.urlopen(SOURCE, timeout=45) as response:
            archive.write_bytes(response.read())
    receipt = ROOT / "results/learnstart_1339_20261116/BACKEND.json"
    if receipt.exists():
        import json
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == json.loads(receipt.read_text())["archive"]["sha256"]
    if not (G / "mlx-0.32.4").exists():
        with tarfile.open(archive) as source:
            source.extractall(G, filter="data")
    if not (G / "build_tools/bin/cmake").exists():
        run([PY, "-m", "pip", "install", "--target", G / "build_tools",
             "cmake==4.4.5", "ninja==1.13.2"], "build_tools.log", 120)
    cmake = G / "build_tools/bin/cmake"
    run([cmake, "-S", G / "mlx-0.32.4", "-B", G / "mlx_cpu_build", "-G", "Ninja",
         "-DCMAKE_MAKE_PROGRAM=" + str(G / "build_tools/bin/ninja"),
         "-DMLX_BUILD_METAL=OFF", "-DMLX_BUILD_CUDA=OFF", "-DMLX_BUILD_TESTS=OFF",
         "-DMLX_BUILD_EXAMPLES=OFF", "-DMLX_BUILD_PYTHON_BINDINGS=OFF",
         "-DMLX_VERSION=0.32.4", "-DBUILD_SHARED_LIBS=ON", "-DCMAKE_BUILD_TYPE=Release",
         "-DCMAKE_INSTALL_PREFIX=" + str(G / "mlx_cpu")], "cmake_configure.log", 180)
    run([cmake, "--build", G / "mlx_cpu_build", "--parallel", "2"], "cmake_build.log", 1200)


if __name__ == "__main__":
    main()

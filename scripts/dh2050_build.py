"""Build the reader using the pinned step-2012 source plus the hole changes."""

from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
FLAGS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror", "-I", str(HERE)]


def source():
    return HERE / "dr2012_v1.cpp"


def build(directory):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "dh2050_v1.cpp"
    patch = (HERE / "dh2050_reader.patch").read_text()
    # Use a unified diff against a copy so the archived file is never a patch target.
    target.write_bytes(source().read_bytes())
    subprocess.run(["patch", "-s", str(target)], input=patch, text=True, check=True, cwd=directory)
    for src, binary in ((source(), "co2012-v1"), (target, "dh2050-v1"),
                        (HERE / "dh2050_toy.cpp", "dh2050-toy")):
        subprocess.run([*FLAGS, str(src), "-o", str(directory / binary)], check=True, timeout=60)

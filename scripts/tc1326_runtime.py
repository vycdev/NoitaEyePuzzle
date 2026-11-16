"""Restore the missing local Python 3.12.15 runtime inside the allowed venv."""
from tc1326_common import *
import tarfile
import urllib.request

def run():
    clock('runtime_repair_before', launch=True)
    asset = read(G / 'runtime_asset.json')
    assert asset['name'].startswith('cpython-3.12.15+')
    assert 'aarch64-apple-darwin-install_only.tar.gz' in asset['name']
    assert asset['browser_download_url'].startswith(
        'https://github.com/astral-sh/python-build-standalone/releases/download/')
    archive = G / asset['name']
    if not archive.exists():
        with urllib.request.urlopen(asset['browser_download_url'], timeout=60) as source:
            with archive.open('wb') as target:
                shutil.copyfileobj(source, target)
    assert pin(archive)['sha256'] == asset['digest'].split(':', 1)[1]
    assert archive.stat().st_size == asset['size']
    venv = Path('/Users/vycdev/eyeloop/venv')
    destination = venv / 'tc1326_runtime'
    destination.mkdir(exist_ok=True)
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            path = (destination / member.name).resolve()
            assert path.is_relative_to(destination)
            if member.issym():
                assert (path.parent / member.linkname).resolve().is_relative_to(destination)
            if member.islnk():
                assert (destination / member.linkname).resolve().is_relative_to(destination)
        tar.extractall(destination)
    binary = destination / 'python/bin/python3.12'
    assert binary.is_file()
    cfg = venv / 'pyvenv.cfg'
    before = cfg.read_text()
    write(G / 'venv_before.json', dict(config=before, python3_link=os.readlink(venv / 'bin/python3')))
    link = venv / 'bin/python3'
    link.unlink()
    link.symlink_to(binary)
    lines = before.splitlines()
    cfg.write_text('\n'.join('home = ' + str(binary.parent) if x.startswith('home = ') else
                            'executable = ' + str(binary) if x.startswith('executable = ') else x
                            for x in lines) + '\n')
    result = subprocess.check_output([PY, '-B', '-c',
        'import sys,numpy,scipy; print(sys.version); print(numpy.__version__,scipy.__version__)'],
        text=True, timeout=30)
    write(R / 'RUNTIME_REPAIR.json', dict(status='PASS', utc=utc(), asset=asset['name'],
        url=asset['browser_download_url'], archive=pin(archive),
        old_python3_link='/Users/vycdev/eyeloop/py/bin/python3',
        new_python3_link=str(binary), runtime_version_and_packages=result,
        installation_scope=str(venv), existing_site_packages_preserved=True,
        global_software_installed=False, solver_source_or_binary_changes=False))
    checkpoint('runtime_restored_exact_python_3_12_15')

if __name__ == '__main__':
    run()

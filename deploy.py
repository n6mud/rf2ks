"""Deploy the working GUI to the Pi using the existing GUI starter."""

import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import tarfile
import tempfile
import uuid


ROOT = Path(__file__).resolve().parent
APP = ROOT / "rf-kit-gui_v200"

# Executed with the Pi's Python 3.7. The lock covers version allocation and activation.
REMOTE_INSTALL = r'''
import fcntl, hashlib, json, os, pathlib, py_compile, shutil, sys, tarfile, uuid

archive_path, manifest_path, local_version = sys.argv[1:]
home = pathlib.Path('/home/pi')
config_path = home / 'rf-kit-statics/gui_path.json'

def version(value):
    parts = value.strip().split('.')
    if len(parts) != 2 or not all(part.isdigit() for part in parts):
        raise ValueError('Expected a major.minor version, got ' + repr(value))
    return tuple(map(int, parts))

with (home / '.rf2ks-deploy.lock').open('w') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    config = json.loads(config_path.read_text())
    current = pathlib.Path(config['start']).resolve()
    if current.parent != home or not current.name.startswith('rf-kit-gui_v200'):
        raise RuntimeError('Unexpected active GUI directory: ' + str(current))
    current_version = current / 'VERSION'
    major, minor = max(version(local_version), version(current_version.read_text())
                       if current_version.exists() else (1, 0))
    next_version = '{}.{}'.format(major, minor + 1)
    release = home / ('rf-kit-gui_v200-n6mud-' + next_version + '-' + uuid.uuid4().hex[:8])
    # Reserve the directory. A failed release is retained for diagnosis.
    if release.exists():
        raise RuntimeError('Release directory already exists: ' + str(release))
    shutil.copytree(str(current), str(release),
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    manifest = json.loads(pathlib.Path(manifest_path).read_text())
    with tarfile.open(archive_path) as archive:
        for member in archive.getmembers():
            target = (release / member.name).resolve()
            if (not member.isfile() or release not in target.parents
                    or member.name not in manifest):
                raise RuntimeError('Invalid archive member: ' + member.name)
        archive.extractall(str(release))
    for name, expected in manifest.items():
        file = release / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise RuntimeError('Upload checksum mismatch: ' + name)
        if file.suffix == '.py':
            py_compile.compile(str(file), doraise=True)
    (release / 'VERSION').write_text(next_version + '\n')
    shutil.copy2(str(config_path), str(release / 'gui_path.before-deploy.json'))
    config.update(start=str(release), fallback=str(current))
    temporary = config_path.with_suffix('.deploy.tmp')
    with temporary.open('w') as stream:
        json.dump(config, stream)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(str(temporary), str(config_path))
    print(next_version)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', default='pi@192.168.50.209')
    parser.add_argument('--key', type=Path, default=Path.home() / '.ssh/rf2ks_ui')
    parser.add_argument('--dry-run', action='store_true',
                        help='Show the deployment plan without connecting or changing versions')
    args = parser.parse_args()
    current = (APP / 'VERSION').read_text(encoding='utf-8').strip()
    tracked = subprocess.check_output(
        ['git', 'ls-files', '-z', '--', 'rf-kit-gui_v200'], cwd=ROOT
    ).decode('utf-8').split('\0')
    files = {ROOT / name for name in tracked if name}
    files.update((APP / 'VERSION', APP / 'app_version.py'))
    files = sorted(path for path in files if path.is_file()
                   and '__pycache__' not in path.parts and path.suffix != '.pyc')
    print('Target: {} | Current local version: {} | Files: {}'.format(
        args.target, current, len(files)))
    if args.dry_run:
        print('Create a versioned copy of the active GUI, verify files, increment the minor')
        print('version, then switch gui_path.json with the previous GUI as fallback.')
        return
    options = ['-i', str(args.key), '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10']
    ssh = ['ssh', *options, args.target]
    remote_base = '/tmp/rf2ks-deploy-' + uuid.uuid4().hex
    with tempfile.TemporaryDirectory(prefix='rf2ks-deploy-') as temporary:
        archive = Path(temporary) / 'gui.tar.gz'
        manifest_path = Path(temporary) / 'manifest.json'
        manifest = {}
        with tarfile.open(archive, 'w:gz') as bundle:
            for path in files:
                name = path.relative_to(APP).as_posix()
                manifest[name] = hashlib.sha256(path.read_bytes()).hexdigest()
                bundle.add(path, arcname=name)
        manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
        try:
            for source, suffix in ((archive, '.tar.gz'), (manifest_path, '.json')):
                subprocess.run(['scp', *options, str(source),
                                args.target + ':' + remote_base + suffix], check=True)
            command = 'python3 - {} {} {}'.format(
                shlex.quote(remote_base + '.tar.gz'),
                shlex.quote(remote_base + '.json'), shlex.quote(current))
            result = subprocess.run(ssh + [command], input=REMOTE_INSTALL,
                                    text=True, capture_output=True)
            if result.returncode:
                raise RuntimeError(result.stderr.strip() or 'Remote deployment failed')
            deployed = result.stdout.strip()
            parts = deployed.split('.')
            if len(parts) != 2 or not all(part.isdigit() for part in parts):
                raise RuntimeError('Unexpected deployment response: ' + deployed)
            version_temp = APP / 'VERSION.tmp'
            version_temp.write_text(deployed + '\n', encoding='utf-8')
            version_temp.replace(APP / 'VERSION')
            print('Deployed version {}. The Pi will load it on the next GUI restart.'.format(deployed))
        finally:
            subprocess.run(ssh + ['rm -f ' + shlex.quote(remote_base + '.tar.gz')
                                 + ' ' + shlex.quote(remote_base + '.json')], check=False)


if __name__ == '__main__':
    main()

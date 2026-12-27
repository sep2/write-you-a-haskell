#!/usr/bin/env python3
"""Install the pinned book toolchain locally, using Python's standard library."""
from pathlib import Path
import hashlib
import os
import platform
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / '.tools'
BIN = TOOLS / 'bin'
BIN.mkdir(parents=True, exist_ok=True)
os.chdir(ROOT)

def run(*args):
    subprocess.run(args, check=True)

def download(url, name):
    path = TOOLS / name
    if not path.exists():
        print('Downloading', url, flush=True)
        with urllib.request.urlopen(url, timeout=90) as source, path.open('wb') as dest:
            shutil.copyfileobj(source, dest)
    return path

def unpack(path, dest):
    if path.suffix == '.zip':
        with zipfile.ZipFile(path) as archive:
            archive.extractall(dest)
    else:
        with tarfile.open(path) as archive:
            archive.extractall(dest, filter='data')

def installed(tool, version):
    path = BIN / tool
    if not path.exists():
        return False
    result = subprocess.run([str(path), '--version'], text=True, capture_output=True)
    return result.returncode == 0 and version in result.stdout

for tool, version in [('mdbook', '0.5.3'), ('mdbook-katex', '0.10.0')]:
    if not installed(tool, version):
        run('cargo', 'install', tool, '--version', version, '--locked', '--root', str(TOOLS))

revision = '32e5190a5418367059851a2ce5055dceab79b510'
if not (TOOLS / 'include-rs-revision').exists() or (TOOLS / 'include-rs-revision').read_text() != revision:
    run('cargo', 'install', '--git', 'https://github.com/sdiehl/mdbook-include-rs',
        '--rev', revision, '--locked', '--force', '--root', str(TOOLS))
    (TOOLS / 'include-rs-revision').write_text(revision)

# Upstream 0.5.3 locks mdbook-core to 0.5.1 and omits editor fallback.
# Preserve the exact patched dependency graph in the repository.
if not (TOOLS / 'bib-patched-v1').exists() or not installed('mdbook-bib', '0.5.3'):
    archive = download('https://static.crates.io/crates/mdbook-bib/mdbook-bib-0.5.3.crate', 'mdbook-bib.crate')
    unpack(archive, TOOLS)
    source = TOOLS / 'mdbook-bib-0.5.3'
    with (source / 'Cargo.toml').open('a') as out:
        out.write('\n[workspace]\n')
    shutil.copy(ROOT / 'scripts/locks/mdbook-bib.lock', source / 'Cargo.lock')
    parser = source / 'src/parser/hayagriva_parser.rs'
    parser.write_text(parser.read_text().replace('let persons = entry.authors();',
        'let persons = entry.authors().or_else(|| entry.editors());'))
    run('cargo', 'install', '--path', str(source), '--locked', '--force', '--root', str(TOOLS))
    (TOOLS / 'bib-patched-v1').touch()

system, machine = platform.system(), platform.machine()
if system not in ['Darwin', 'Linux'] or machine not in ['arm64', 'aarch64', 'x86_64']:
    raise SystemExit('Only Linux/macOS on x86-64/AArch64 are supported.')
arm = machine in ['arm64', 'aarch64']
if not installed('pandoc', '3.12.1'):
    suffix = ('arm64' if arm else 'x86_64') + '-macOS.zip' if system == 'Darwin' else 'linux-' + ('arm64' if arm else 'amd64') + '.tar.gz'
    name = 'pandoc-3.12.1-' + suffix
    unpack(download('https://github.com/jgm/pandoc/releases/download/3.12.1/' + name, name), TOOLS / 'pandoc-dist')
    executable = next((TOOLS / 'pandoc-dist').rglob('bin/pandoc'))
    shutil.copy(executable, BIN / 'pandoc')
    (BIN / 'pandoc').chmod(0o755)
if not installed('typst', '0.15.1'):
    target = ('aarch64' if arm else 'x86_64') + ('-apple-darwin' if system == 'Darwin' else '-unknown-linux-musl')
    name = 'typst-' + target + '.tar.xz'
    unpack(download('https://github.com/typst/typst/releases/download/v0.15.1/' + name, name), TOOLS)
    shutil.copy(TOOLS / ('typst-' + target) / 'typst', BIN / 'typst')
    (BIN / 'typst').chmod(0o755)
def verified(url, name, digest):
    path = download(url, name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        path.unlink()
        raise SystemExit(f'Checksum mismatch: {url}')
    return path

# Embed Chinese text using the same faces on every host. The OFL files live
# alongside the fonts, but the 80 MB of OTF binaries stay out of Git.
noto = 'https://raw.githubusercontent.com/notofonts/noto-cjk/f8d157532fbfaeda587e826d4cd5b21a49186f7c/'
for family, weight, digest in [
    ('Sans', 'Regular', '2c76254f6fc379fddfce0a7e84fb5385bb135d3e399294f6eeb6680d0365b74b'),
    ('Sans', 'Bold', 'b5f0d1a190a7f9b43c310a8850630af12553df32c4c050543f9059732d9b4c0a'),
    ('Serif', 'Regular', '2a2eae2628df83556c54018c41e20fa532c1b862c5256ae8b3f23feb918d12ca'),
    ('Serif', 'Bold', '8af07d4b6c2e82bcc72a30e066eaf295f11b9424f4aad2eaa9fe0e9c3b38fc73'),
]:
    name = f'Noto{family}CJKsc-{weight}.otf'
    verified(noto + f'{family}/OTF/SimplifiedChinese/{name}', ROOT / 'pdf/fonts' / name, digest)

# mdbook-katex renders math at build time. Supply its matching styles and
# fonts locally as well, so that a downloaded HTML edition works offline.
archive = verified('https://registry.npmjs.org/katex/-/katex-0.16.4.tgz', 'katex-0.16.4.tgz',
                   '079333bb5ea5501b3636e40301f7af8b68663d7cd51d1b20eae02442b73c6973')
katex = ROOT / 'book/src/katex'
(katex / 'fonts').mkdir(parents=True, exist_ok=True)
with tarfile.open(archive) as bundle:
    for member in bundle:
        if member.name in ('package/LICENSE', 'package/dist/katex.min.css'):
            dest = katex / Path(member.name).name
        elif member.isfile() and Path(member.name).parent == Path('package/dist/fonts'):
            dest = katex / 'fonts' / Path(member.name).name
        else:
            continue
        dest.write_bytes(bundle.extractfile(member).read())
print('Book tools are installed in .tools/bin. Use just book or just pdf.')

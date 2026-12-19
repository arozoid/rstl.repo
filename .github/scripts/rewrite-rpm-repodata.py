#!/usr/bin/env python3
import gzip
import hashlib
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

repodata = sys.argv[1]
base = sys.argv[2].rstrip('/')

if not os.path.isdir(repodata):
    alt = os.path.join(os.path.dirname(repodata), '.repodata')
    if os.path.isdir(alt):
        repodata = alt
    else:
        print(f'rewrite-rpm-repodata: repodata dir not found: {repodata}', file=sys.stderr)
        parent = os.path.dirname(repodata)
        if os.path.isdir(parent):
            print('contents:', os.listdir(parent), file=sys.stderr)
        sys.exit(1)


def read_bytes(path):
    if path.endswith('.gz'):
        with gzip.open(path, 'rb') as f:
            return f.read()
    if path.endswith('.zst'):
        return subprocess.check_output(['zstd', '-dc', path])
    if path.endswith('.xz'):
        return subprocess.check_output(['xz', '-dc', path])
    with open(path, 'rb') as f:
        return f.read()


def write_bytes(path, data):
    tmp = path + '.tmp'
    if path.endswith('.gz'):
        with gzip.open(tmp, 'wb') as f:
            f.write(data)
    elif path.endswith('.zst'):
        p = subprocess.run(['zstd', '-q', '-T0', '-19', '-c'], input=data, stdout=subprocess.PIPE, check=True)
        with open(tmp, 'wb') as f:
            f.write(p.stdout)
    elif path.endswith('.xz'):
        p = subprocess.run(['xz', '-c'], input=data, stdout=subprocess.PIPE, check=True)
        with open(tmp, 'wb') as f:
            f.write(p.stdout)
    else:
        with open(tmp, 'wb') as f:
            f.write(data)
    os.replace(tmp, path)


primary = None
for name in sorted(os.listdir(repodata)):
    if 'primary' in name and name.endswith(('.xml.gz', '.xml.zst', '.xml.xz', '.xml')):
        primary = os.path.join(repodata, name)
        break
if not primary:
    print('rewrite-rpm-repodata: no primary metadata found', file=sys.stderr)
    print('contents:', os.listdir(repodata), file=sys.stderr)
    sys.exit(1)

raw = read_bytes(primary)
text = raw.decode('utf-8')

def repl(m):
    href = m.group(1)
    if href.startswith(('http://', 'https://')):
        return m.group(0)
    return f'href="{base}/{os.path.basename(href)}"'

new_text, n = re.subn(r'href="([^"]+)"', repl, text)
if n == 0:
    print('rewrite-rpm-repodata: no href attributes rewritten', file=sys.stderr)
    # not fatal, but suspicious
write_bytes(primary, new_text.encode('utf-8'))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

repomd_path = os.path.join(repodata, 'repomd.xml')
if os.path.exists(repomd_path):
    ET.register_namespace('', 'http://linux.duke.edu/metadata/repo')
    ET.register_namespace('rpm', 'http://linux.duke.edu/metadata/rpm')
    rtree = ET.parse(repomd_path)
    rroot = rtree.getroot()
    ns_repo = {'r': 'http://linux.duke.edu/metadata/repo'}
    for data in rroot.findall('r:data', ns_repo):
        if data.get('type') != 'primary':
            continue
        loc = data.find('r:location', ns_repo)
        cs = data.find('r:checksum', ns_repo)
        ocs = data.find('r:open-checksum', ns_repo)
        size = data.find('r:size', ns_repo)
        osize = data.find('r:open-size', ns_repo)
        if loc is not None:
            loc.set('href', 'repodata/' + os.path.basename(primary))
        if cs is not None:
            cs.text = sha256_file(primary)
        if size is not None:
            size.text = str(os.path.getsize(primary))
        if ocs is not None or osize is not None:
            uncompressed = read_bytes(primary)
            if ocs is not None:
                ocs.text = hashlib.sha256(uncompressed).hexdigest()
            if osize is not None:
                osize.text = str(len(uncompressed))
    tmp = repomd_path + '.tmp'
    rtree.write(tmp, encoding='utf-8', xml_declaration=True)
    os.replace(tmp, repomd_path)

wanted = sys.argv[1]
if os.path.abspath(repodata) != os.path.abspath(wanted):
    if not os.path.exists(wanted):
        os.rename(repodata, wanted)

print('rewrote', primary, f'({n} hrefs)')

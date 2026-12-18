#!/usr/bin/env python3
import gzip
import os
import sys
import xml.etree.ElementTree as ET

repodata = sys.argv[1]
base = sys.argv[2].rstrip('/')

ns = {'common': 'http://linux.duke.edu/metadata/common',
      'repo': 'http://linux.duke.edu/metadata/repo',
      'rpm': 'http://linux.duke.edu/metadata/rpm'}

for prefix, uri in ns.items():
    ET.register_namespace(prefix if prefix != 'common' else '', uri)

# Find primary xml
primary = None
for name in os.listdir(repodata):
    if name.endswith('primary.xml.gz'):
        primary = os.path.join(repodata, name)
        break
if not primary:
    # maybe uncompressed
    for name in os.listdir(repodata):
        if name.endswith('primary.xml'):
            primary = os.path.join(repodata, name)
            break
if not primary:
    print('rewrite-rpm-repodata: no primary.xml(.gz) found', file=sys.stderr)
    sys.exit(1)

opener = gzip.open if primary.endswith('.gz') else open
with opener(primary, 'rb') as f:
    tree = ET.parse(f)
root = tree.getroot()

# namespace-aware location update
for loc in root.iter():
    if loc.tag.endswith('location'):
        href = loc.get('href')
        if href and not href.startswith('http://') and not href.startswith('https://'):
            loc.set('href', base + '/' + os.path.basename(href))

# write back
tmp = primary + '.tmp'
with opener(tmp, 'wb') as f:
    tree.write(f, encoding='utf-8', xml_declaration=True)
os.replace(tmp, primary)

# recompute repomd.xml checksums/sizes for primary
import hashlib

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def gunzip_sha256(path):
    h = hashlib.sha256()
    with gzip.open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

repomd_path = os.path.join(repodata, 'repomd.xml')
if os.path.exists(repomd_path):
    rtree = ET.parse(repomd_path)
    rroot = rtree.getroot()
    ns_repo = {'r': 'http://linux.duke.edu/metadata/repo'}
    for data in rroot.findall('r:data', ns_repo):
        if data.get('type') == 'primary':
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
            # open-* refers to uncompressed
            if ocs is not None or osize is not None:
                with gzip.open(primary, 'rb') as f:
                    raw = f.read()
                if ocs is not None:
                    ocs.text = hashlib.sha256(raw).hexdigest()
                if osize is not None:
                    osize.text = str(len(raw))
    tmp = repomd_path + '.tmp'
    rtree.write(tmp, encoding='utf-8', xml_declaration=True)
    os.replace(tmp, repomd_path)

print('rewrote', primary)

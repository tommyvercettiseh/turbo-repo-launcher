"""Verify a signed APK and produce the update contract used by the launcher."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
try:
    from .project_contract import version_code
except ImportError:
    from project_contract import version_code


def metadata(apk: Path, version: str, repository: str, aapt: str, apksigner: str) -> dict:
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository):
        raise ValueError('Invalid repository')
    info = subprocess.check_output([aapt, 'dump', 'badging', str(apk)], text=True)
    package = re.search(r"package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", info)
    if not package or 'application-debuggable' in info:
        raise ValueError('A non-debuggable APK is required')
    package_id, code, name = package.groups()
    if name != version or int(code) != version_code(version):
        raise ValueError('Built APK does not match VERSION; refusing release')
    cert = subprocess.check_output([apksigner, 'verify', '--print-certs', str(apk)], text=True)
    fingerprint = re.search(r'Signer #1 certificate SHA-256 digest: ([0-9a-fA-F]+)', cert)
    if not fingerprint:
        raise ValueError('No verified signing certificate')
    digest = hashlib.sha256()
    with apk.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return {'schemaVersion': 1, 'repository': repository, 'packageId': package_id,
            'versionName': version, 'versionCode': int(code), 'apkName': apk.name,
            'sha256': digest.hexdigest(), 'signingCertificateSha256': fingerprint.group(1).lower(),
            'apkUrl': f'https://github.com/{repository}/releases/download/v{version}/{apk.name}'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--apk', required=True)
    p.add_argument('--version', required=True)
    p.add_argument('--repository', required=True)
    p.add_argument('--aapt', required=True)
    p.add_argument('--apksigner', required=True)
    p.add_argument('--output', default='dist/update.json')
    a = p.parse_args()
    data = metadata(Path(a.apk), a.version, a.repository, a.aapt, a.apksigner)
    Path(a.output).write_text(json.dumps(data, indent=2) + '\n')
    Path(a.apk + '.sha256').write_text(data['sha256'] + '  ' + Path(a.apk).name + '\n')


if __name__ == '__main__':
    main()

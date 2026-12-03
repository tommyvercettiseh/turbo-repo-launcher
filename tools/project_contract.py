"""One project contract for the launchers and CI. Standard library only."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse

VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def version_code(version: str) -> int:
    if not VERSION.fullmatch(version):
        raise ValueError("VERSION moet major.minor.patch zijn")
    major, minor, patch = map(int, version.split('.'))
    code = major * 1_000_000 + minor * 1_000 + patch
    if minor > 999 or patch > 999 or not 1 <= code <= 2_100_000_000:
        raise ValueError("Versie past niet in een Android versionCode")
    return code


def normalize(raw: dict, version: str | None = None) -> dict:
    """Accept existing manifests while consumers migrate to schema 1."""
    if not isinstance(raw, dict):
        raise ValueError("Projectmanifest moet een object zijn")
    result = dict(raw)
    result['schema_version'] = 1
    if version:
        if not VERSION.fullmatch(version):
            raise ValueError("Ongeldige VERSION")
        result['version'] = version
    runtime = result.get('runtime') or {}
    if not isinstance(runtime, dict):
        raise ValueError("runtime moet een object zijn")
    runtime = dict(runtime)
    for old, new in [('start_command', 'start_command'), ('entry', 'start_command'), ('default_port', 'port')]:
        if old in result and new not in runtime:
            runtime[new] = result[old]
    result['runtime'] = runtime
    deployment = result.get('deployment') or {}
    if isinstance(deployment, str):
        deployment = {'provider': deployment, 'enabled': True}
    if not isinstance(deployment, dict):
        raise ValueError("deployment moet een object zijn")
    result['deployment'] = deployment
    for name in ['testing', 'security', 'data', 'integrations']:
        if name in result and not isinstance(result[name], dict):
            raise ValueError(f"{name} moet een object zijn")
    return result


def validate(raw: dict, root: Path | None = None) -> list[str]:
    errors = []
    if not isinstance(raw, dict):
        return ['Manifest moet een object zijn']
    for field in ['name', 'slug', 'version']:
        if not isinstance(raw.get(field), str) or not raw[field].strip():
            errors.append(f'{field} ontbreekt of is geen tekst')
    if not VERSION.fullmatch(str(raw.get('version', ''))):
        errors.append('version moet major.minor.patch zijn')
    if raw.get('schema_version') != 1:
        errors.append('schema_version moet 1 zijn')
    for name in ['runtime', 'deployment', 'testing', 'security', 'data', 'integrations']:
        if name in raw and not isinstance(raw[name], dict):
            errors.append(f'{name} moet een object zijn')
    runtime = raw.get('runtime') if isinstance(raw.get('runtime'), dict) else {}
    deployment = raw.get('deployment') if isinstance(raw.get('deployment'), dict) else {}
    port = runtime.get('port')
    if port is not None and (isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535):
        errors.append('runtime.port moet tussen 0 en 65535 liggen')
    public_url = deployment.get('public_url')
    if public_url and (not isinstance(public_url, str) or urlparse(public_url).scheme != 'https' or not urlparse(public_url).hostname):
        errors.append('deployment.public_url moet een HTTPS-URL zijn')
    if root:
        current = root / 'VERSION'
        if not current.exists() or current.read_text(encoding='utf-8').strip() != raw.get('version'):
            errors.append('VERSION en manifest.version verschillen')
        command = runtime.get('start_command', '')
        if isinstance(command, str) and command.lower().endswith('.bat') and not (root / command).is_file():
            errors.append(f'Startbestand ontbreekt: {command}')
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['check', 'sync'])
    parser.add_argument('root', nargs='?', default='.')
    args = parser.parse_args()
    root = Path(args.root)
    manifest_path = root / 'turbo-project.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if args.mode == 'sync':
        manifest = normalize(manifest, (root / 'VERSION').read_text(encoding='utf-8').strip())
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    errors = validate(manifest, root)
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f"Projectcontract OK: {manifest['name']} {manifest['version']}")


if __name__ == '__main__':
    main()

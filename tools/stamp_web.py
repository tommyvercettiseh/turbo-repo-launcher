"""Stamp generated web artifacts with their real source version and commit."""
from pathlib import Path
import argparse,json,os,re


def main():
    parser=argparse.ArgumentParser();parser.add_argument('web_root');args=parser.parse_args()
    root=Path(args.web_root)
    version=Path('VERSION').read_text().strip()
    sha=os.environ.get('GITHUB_SHA')
    if sha and not re.fullmatch('[a-f0-9]{40}',sha):raise SystemExit('Invalid source SHA')
    (root/'build-info.json').write_text(json.dumps({'schemaVersion':1,'version':version,'commitSha':sha},indent=2)+'\n')
    for name in ['service-worker.js','sw.js']:
        path=root/name
        if path.exists():
            value=version+('-'+sha[:12] if sha else '')
            text,count=re.subn(r"const CACHE = PREFIX \+ '[^']+';",f"const CACHE = PREFIX + '{value}';",path.read_text())
            if count!=1:raise SystemExit('Cannot stamp service worker cache version')
            path.write_text(text)


if __name__=='__main__':main()

"""Use the matching changelog section; otherwise report actual recent commits."""
from pathlib import Path
import re,subprocess
version=Path('VERSION').read_text().strip()
text=Path('CHANGELOG.md').read_text() if Path('CHANGELOG.md').is_file() else ''
match=re.search(r'^##\s+\[?v?'+re.escape(version)+r'\]?(?:\s|$)',text,re.M)
if match:
    rest=text[match.start():]
    following=re.search(r'^##\s+',rest[1:],re.M)
    notes=rest[:following.start()+1] if following else rest
else:
    commits=subprocess.check_output(['git','log','-8','--pretty=format:- %s'],text=True)
    notes=f'## {version}\n\n'+commits+'\n'
Path('dist').mkdir(exist_ok=True)
Path('dist/RELEASE-NOTES.md').write_text(notes[:12000].rstrip()+'\n')

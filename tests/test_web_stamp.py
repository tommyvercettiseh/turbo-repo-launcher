import json,os,subprocess,sys
from pathlib import Path


def test_generated_web_identity_and_cache_follow_source(tmp_path):
    (tmp_path/'VERSION').write_text('0.2.0')
    web=tmp_path/'web';web.mkdir()
    (web/'sw.js').write_text("const PREFIX = 'app-';\nconst CACHE = PREFIX + 'old';")
    script=Path(__file__).resolve().parents[1]/'tools/stamp_web.py'
    subprocess.run([sys.executable,str(script),str(web)],cwd=tmp_path,env={**os.environ,'GITHUB_SHA':'a'*40},check=True)
    assert json.loads((web/'build-info.json').read_text())=={'schemaVersion':1,'version':'0.2.0','commitSha':'a'*40}
    assert "'0.2.0-aaaaaaaaaaaa'" in (web/'sw.js').read_text()

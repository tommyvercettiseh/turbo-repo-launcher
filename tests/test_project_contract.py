import json
from tools.project_contract import normalize, validate, version_code
from app.services_fixed import RepoService, TEST_RESULTS


def test_legacy_deployment_string_is_normalized():
    m = normalize({'name': 'RepCounter', 'slug': 'repcounter', 'version': '0.1.0', 'deployment': 'vercel'})
    assert m['deployment']['provider'] == 'vercel'
    assert validate(m) == []


def test_invalid_deployment_is_not_silently_accepted():
    assert 'deployment moet een object zijn' in validate({'schema_version': 1, 'name': 'x', 'slug': 'x', 'version': '0.1.0', 'deployment': []})


def test_version_drift_and_missing_launcher_are_detected(tmp_path):
    (tmp_path / 'VERSION').write_text('0.2.0')
    errors = validate({'schema_version': 1, 'name': 'x', 'slug': 'x', 'version': '0.1.0', 'runtime': {'start_command': 'Missing.bat'}}, tmp_path)
    assert len(errors) == 2


def test_clean_git_alone_cannot_report_publication_ready(tmp_path, monkeypatch):
    root = tmp_path / 'example'
    root.mkdir()
    (root / 'VERSION').write_text('0.1.0')
    (root / 'turbo-project.json').write_text(json.dumps({'name': 'Example', 'slug': 'example', 'version': '0.1.0', 'deployment': 'vercel'}))
    monkeypatch.setattr(RepoService, 'git_info', lambda p: {'sync_checked': True, 'git_status': 'clean', 'ahead': 0, 'has_update': False, 'head_sha': 'abc'})
    repo = RepoService.enrich_repo({'slug': 'example'}, tmp_path)
    assert repo['deployment_provider'] == 'vercel'
    assert repo['deploy_ready'] is False
    assert repo['deploy_checks']['tests_current_commit'] is False


def test_test_result_for_old_commit_does_not_count(tmp_path, monkeypatch):
    root = tmp_path / 'example'
    root.mkdir()
    (root / 'VERSION').write_text('0.1.0')
    (root / 'turbo-project.json').write_text(json.dumps({'name': 'Example', 'slug': 'example', 'version': '0.1.0'}))
    monkeypatch.setattr(RepoService, 'git_info', lambda p: {'sync_checked': True, 'git_status': 'clean', 'ahead': 0, 'has_update': False, 'head_sha': 'new'})
    monkeypatch.setitem(TEST_RESULTS, 'example', {'ok': True, 'head_sha': 'old'})
    assert RepoService.enrich_repo({'slug': 'example'}, tmp_path)['deploy_checks']['tests_current_commit'] is False


def test_android_version_codes_increase_and_do_not_collide():
    assert version_code('0.9.0') > 8
    assert version_code('1.0.0') > version_code('0.999.999')

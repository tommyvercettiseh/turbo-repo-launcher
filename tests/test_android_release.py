from tools.android_release import metadata
import pytest


def test_release_metadata_is_bound_to_built_apk(tmp_path, monkeypatch):
    apk = tmp_path / 'app.apk'
    apk.write_bytes(b'not-a-real-apk-test-fixture')
    def output(args, **kw):
        if 'badging' in args:
            return "package: name='nl.test.app' versionCode='2000' versionName='0.2.0'"
        return 'Signer #1 certificate SHA-256 digest: ' + 'ab' * 32
    monkeypatch.setattr('tools.android_release.subprocess.check_output', output)
    result = metadata(apk, '0.2.0', 'owner/repo', 'aapt', 'apksigner')
    assert result['packageId'] == 'nl.test.app'
    assert len(result['sha256']) == 64
    assert result['versionCode'] == 2000


def test_debuggable_apk_cannot_be_published(tmp_path, monkeypatch):
    monkeypatch.setattr('tools.android_release.subprocess.check_output', lambda *a, **k: "package: name='nl.test' versionCode='2000' versionName='0.2.0'\napplication-debuggable")
    with pytest.raises(ValueError, match='non-debuggable'):
        metadata(tmp_path / 'app.apk', '0.2.0', 'owner/repo', 'aapt', 'apksigner')


def test_wrong_compiled_version_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr('tools.android_release.subprocess.check_output', lambda *a, **k: "package: name='nl.test' versionCode='1' versionName='0.1.0'")
    with pytest.raises(ValueError, match='does not match VERSION'):
        metadata(tmp_path / 'app.apk', '0.2.0', 'owner/repo', 'aapt', 'apksigner')

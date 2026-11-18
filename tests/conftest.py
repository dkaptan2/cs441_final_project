import pytest


@pytest.fixture(autouse=True)
def isolated_workspace(tmp_path, monkeypatch):
    from genre_detector import config, data, evaluate, jobs, library, models, api, features
    for module in (config, data, evaluate, jobs, library, models, api, features):
        for name, path in {"DATA": tmp_path / "data", "ARTIFACTS": tmp_path / "artifacts", "UPLOADS": tmp_path / "data/uploads", "MANIFESTS": tmp_path / "data/manifests"}.items():
            if hasattr(module, name):
                monkeypatch.setattr(module, name, path)
    monkeypatch.setattr(library, "PATH", tmp_path / "data/manifests/library.json")
    config.ensure_directories()
    return tmp_path

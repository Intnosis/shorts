import pytest

pytest.importorskip("PySide6")


def test_window_creates_and_reopens_project(tmp_path, monkeypatch, settings):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QMessageBox

    from app.ui.main_window import MainWindow
    from engine.project_store import ProjectStore

    QApplication.instance() or QApplication([])
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    store = ProjectStore(tmp_path)
    window = MainWindow(store, settings)
    window.create_project("A funny story about two friends in a park", 3, "vertical")
    project = window.project
    assert project and window.scenes.list.count() >= 3
    window.scenes.line_edits[0].setText("Edited line.")
    assert window.scenes._apply()
    window.characters.name.setText("Zed")
    window.characters._apply()
    window.export.checks["music"].setChecked(False)
    window.open_project(project)
    assert window.story.scenes[0].dialogue[0].text == "Edited line."
    assert window.story.characters[0].name == "Zed"
    assert window.story.output.music is False
    window.close()

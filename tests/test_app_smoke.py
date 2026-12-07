from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_renders_without_streamlit_exception():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(app_path, default_timeout=60).run()
    assert len(app.exception) == 0, [exception.message for exception in app.exception]

from streamlit.testing.v1 import AppTest


def test_dashboard_renders_without_streamlit_exception():
    app = AppTest.from_file("app.py", default_timeout=60).run()
    assert len(app.exception) == 0, [exception.message for exception in app.exception]

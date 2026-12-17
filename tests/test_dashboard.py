from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]

def test_dashboard_language_indicator_and_empty_scope():
    app=AppTest.from_file(str(ROOT/'app/dashboard.py'),default_timeout=30).run()
    assert not app.exception
    app.sidebar.selectbox[0].set_value('Français').run()
    assert not app.exception
    app.selectbox[0].set_value('Employment rate').run()
    assert not app.exception
    app.multiselect[0].set_value([]).run()
    assert not app.exception

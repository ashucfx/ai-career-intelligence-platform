"""Streamlit smoke test for navigation and initial page rendering."""
import sys
from pathlib import Path
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def test_dashboard_loads_without_credentials_or_sample_data():
    app = AppTest.from_file("../app/Home.py").run()
    assert not app.exception
    assert any("A clearer path to your next role" in block.value for block in app.markdown if hasattr(block, "value"))
    assert any("Start by adding your resume" in block.value for block in app.info if hasattr(block, "value"))


def test_pages_render_empty_state():
    root = Path(__file__).resolve().parents[1]
    for page in sorted((root / "app" / "pages").glob("*.py")):
        app = AppTest.from_file(str(page)).run()
        assert not app.exception
        assert app.info

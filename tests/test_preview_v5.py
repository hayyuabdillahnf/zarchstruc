from pathlib import Path
from streamlit.testing.v1 import AppTest
from ui.navigation import PAGES
from brand import BRAND

def test_preview_categories_and_gravity():
    app=AppTest.from_file(Path(__file__).resolve().parents[1]/"preview.py",default_timeout=90).run()
    assert not app.exception
    assert any("Public Preview" in w.value and "bukan untuk konstruksi" in w.value for w in app.warning)
    app.button(key="btn_start").click().run()
    assert not app.exception
    assert BRAND.version=="5.0-A-preview"
    assert list(PAGES)==["Dashboard","Analysis","Steel","Concrete","Loads","Detailing","Lab","Learning"]
    for page in PAGES:
        app.radio(key="preview_category").set_value(page).run()
        assert not app.exception, (page,[e.message for e in app.exception])
        assert any("Public Preview" in w.value and "bukan untuk konstruksi" in w.value for w in app.warning), page
    app.radio(key="preview_theme").set_value("Light").run()
    assert not app.exception
    app.radio(key="preview_category").set_value("Loads").run()
    app.checkbox(key="rc_gravity_enabled").check().run()
    assert not app.exception, [e.message for e in app.exception]
    app.number_input(key="rc_g_wh").set_value(3.).run()
    assert not app.exception, [e.message for e in app.exception]
    assert any("PASS terbatas" in e.value for e in app.success)
    assert any("D_kN_m" in df.value.columns and abs(float(df.value["D_kN_m"].iloc[0])-17.376)<1e-6 for df in app.dataframe)
    app.number_input(key="rc_g_ts").set_value(.5).run()
    assert not app.exception
    assert any("Tebal pelat harus kurang" in e.value for e in app.error)

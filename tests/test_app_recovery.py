import io
from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest
from engine.drawing.export import export_to_excel, export_to_pdf

def test_app_default_and_rc_ng_export():
    app=AppTest.from_file(Path(__file__).resolve().parents[1]/"app.py", default_timeout=90)
    app.run()
    assert not app.exception
    app.button(key="btn_start").click().run()
    assert not app.exception, [e.message for e in app.exception]
    assert len(app.tabs)>=11
    app.slider(key="rc_L").set_value(12.0)
    app.number_input(key="rc_b").set_value(150)
    app.number_input(key="rc_h").set_value(250)
    app.number_input(key="rc_w").set_value(100.0)
    app.run()
    assert not app.exception, [e.message for e in app.exception]
    results=app.session_state["results"]
    rc=[r for r in results if r["type"]=="beam_rc"]
    assert len(rc)==1 and rc[0]["status"]=="NG"
    assert rc[0]["outputs"]["Tulangan"]=="Tidak tersedia"
    data=export_to_excel("Test","QA",results)
    summary=pd.read_excel(io.BytesIO(data),sheet_name="Summary")
    assert summary.loc[summary["Tipe"]=="beam_rc","Status"].tolist()==["NG"]
    assert export_to_pdf("Test","QA",results).startswith(b"%PDF")

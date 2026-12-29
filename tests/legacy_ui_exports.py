from pathlib import Path
import sys,io
from streamlit.testing.v1 import AppTest
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
at=AppTest.from_file(str(root/'app.py'),default_timeout=60).run()
at.button(key='btn_start').click().run()
assert not at.exception, [e.message for e in at.exception]
at.slider(key='rc_L').set_value(12.0)
at.number_input(key='rc_b').set_value(150)
at.number_input(key='rc_h').set_value(250)
at.number_input(key='rc_w').set_value(100.0)
at.run()
assert not at.exception,[e.message for e in at.exception]
rc=next(r for r in at.session_state['results'] if r['title']=='Balok Beton 150×250')
assert rc['status']=='NG',rc
assert rc['outputs']['Tulangan']=='Tidak tersedia',rc
print('UI NG survives invalid capacity; no exception:',rc)
assert not any(str(e.value).startswith(('PDF error','Excel error')) for e in at.error),[e.value for e in at.error]
from engine.drawing.export import export_to_pdf,export_to_excel
xlsx=load_workbook(io.BytesIO(export_to_excel('Test','Ize',[rc])))
rows=list(xlsx['Summary'].values)
assert rows[1][-1]=='NG',rows
assert any('v2.1' in str(v) for row in xlsx['Info'].values for v in row)
pdf=export_to_pdf('Test','Ize',[rc])
assert pdf.startswith(b'%PDF') and len(pdf)>500
print('XLSX NG status and PDF generation: PASS')
at.slider(key='beam_L').set_value(6.0)
at.slider(key='beam_bracing').set_value(2.0)
at.number_input(key='beam_w').set_value(10.0)
at.number_input(key='beam_w_service').set_value(7.2)
at.run()
assert not at.exception
beam=next(r for r in reversed(at.session_state['results']) if r['type']=='beam')
assert beam['inputs']['Beban layan']==7.2,beam
print('Steel separate load UI: PASS',beam['inputs'])

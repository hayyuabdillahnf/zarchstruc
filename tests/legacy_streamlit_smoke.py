from pathlib import Path
import os,sys
from streamlit.testing.v1 import AppTest
root=Path(__file__).resolve().parents[1]
os.chdir(root);sys.path.insert(0,str(root))
at=AppTest.from_file(str(root/'app.py'),default_timeout=60).run()
assert not at.exception
at.button(key='btn_start').click().run()
print('exceptions:',[e.message for e in at.exception])
print('errors:',[e.value for e in at.error])
print('tabs:',[x.label for x in at.tabs])
print('metrics:',len(at.metric))
assert not at.exception

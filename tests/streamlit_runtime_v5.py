"""Actual headless Streamlit server startup and health verification."""
import subprocess,sys,time,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=subprocess.Popen([sys.executable,"-m","streamlit","run","preview.py","--server.headless=true","--server.port=8765","--server.address=127.0.0.1"],cwd=root)
try:
    for _ in range(45):
        if p.poll() is not None: raise RuntimeError("Streamlit exited")
        try:
            with urllib.request.urlopen("http://127.0.0.1:8765/_stcore/health",timeout=2) as response:
                assert response.read().decode().strip()=="ok"
                print("Streamlit runtime health: PASS")
                break
        except OSError:
            time.sleep(1)
    else:
        raise RuntimeError("Streamlit health timeout")
finally:
    p.terminate()
    p.wait(timeout=15)

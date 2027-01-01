"""Exercise a temporary fictional guest through the running Vite proxy."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import socket
import subprocess
import sys
import time

import httpx
import numpy as np

from backend.storage import SQLite


@contextmanager
def server(path):
    with socket.socket() as check:
        check.settimeout(.25)
        if check.connect_ex(("127.0.0.1",18080))==0:
            raise RuntimeError("Stop existing development API first")
    proc=subprocess.Popen([sys.executable,"-m","scripts.phase5_smoke","--serve"],stdin=subprocess.PIPE,
        env=dict(os.environ,GIFT_DB=str(path)),creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError("API startup failed")
            try:
                with socket.create_connection(("127.0.0.1",18080),timeout=.2):
                    break
            except OSError:
                time.sleep(.1)
        else:
            raise TimeoutError()
        yield
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)


def benchmark(label,fn):
    values=[]
    for _ in range(31):
        start=time.perf_counter()
        fn()
        values.append(1000*(time.perf_counter()-start))
    print(label,"median and p95 ms",np.percentile(values[1:],[50,95]).round(3))


def main():
    with TemporaryDirectory() as tmp,httpx.Client(base_url="http://127.0.0.1:15173/api/",
        trust_env=False,headers={"Origin":"http://127.0.0.1:15173"}) as client:
        path=Path(tmp)/"fixture.sqlite3"
        def post(url,**kwargs):
            return client.post(url,json=kwargs).raise_for_status().json()
        def get(url):
            return client.get(url).raise_for_status().json()
        with server(path):
            post("memory/consent",consent=True,reminders=True)
            person=post("memory/recipients",name="Fictional Ava",relationship="mother")
            root="memory/recipients/"+person["id"]
            post(root+"/preferences",topic="gardening")
            post(root+"/occasions",kind="birthday",month=2,day=29)
            post(root+"/gifts",description="Demo",product_id="synthetic:0",day="2025-03-01",
                 status="given",request_id="demo")
        with server(path):
            assert get(root)["name"]=="Fictional Ava"
            client.headers["X-Session"]=post("sessions")["token"]
            assert post("messages",text="Shopping for Mom again")["recipient_id"]==person["id"]
            event=get("memory/upcoming")[0]
            assert event["previous"] and event["ideas"]
            assert "VEVENT" in client.get("memory/calendar/"+event["event"]).text
            post("memory/start",recipient=person["id"],event=event["event"])
            run=post("recommendations/init")
            assert run["memory"]["Gardening"]==1 and run["remaining"]==239
            repo=SQLite(path)
            def read():
                with repo.transaction(person["owner"]) as db:
                    db.get("recipients",person["id"])
            benchmark("SQLite recipient",read)
            benchmark("Vite detail",lambda:get(root))
            assert get("memory/export")["recipients"]
            client.delete("memory").raise_for_status()
            assert not get("memory/recipients")
            print("Restart and deletion passed")


if __name__=="__main__":
    if "--serve" in sys.argv:
        import threading
        import uvicorn
        api=uvicorn.Server(uvicorn.Config("backend.main:app",port=18080,access_log=False))
        def stop():
            sys.stdin.read()
            api.should_exit=True
        threading.Thread(target=stop,daemon=True).start()
        api.run()
    else:
        main()

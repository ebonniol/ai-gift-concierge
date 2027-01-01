"""Run with local Vite and Uvicorn active. Synthetic, disposable session only."""
from time import perf_counter
import httpx
import numpy as np


def main():
    with httpx.Client(base_url="http://127.0.0.1:15173/api/",trust_env=False) as client:
        client.headers["X-Session"]=client.post("sessions").raise_for_status().json()["token"]
        client.post("messages",json={"text":"Mom likes cooking, under $50"}).raise_for_status()
        def send(path,data):
            return client.post("recommendations/"+path,json=data).raise_for_status().json()
        def version():
            return {k:r[k] for k in ("run_id","revision")}
        r=send("init",dict(learner="fixed",policy="ucb"))
        r=send("swipe",dict(**version(),product_id=r["next"]["id"],action="like"))
        for method in ("top","mmr","joint"):
            times=[]
            for _ in range(31):
                t=perf_counter()
                r=send("finish",dict(**version(),options=dict(method=method)))
                times.append(1000*(perf_counter()-t))
                assert len(r["shortlist"]["items"])==3
                assert all(p["price"]<=5000 for p in r["shortlist"]["items"])
            print(method,np.percentile(times[1:],[50,95]))
        r=send("select",dict(**version(),product_id=r["shortlist"]["items"][0]["id"]))
        assert r["selected"]
        r=send("continue",version())
        assert r["next"] and not r["shortlist"] and not r["selected"]
        client.post("reset").raise_for_status()


if __name__=="__main__":
    main()

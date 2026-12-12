from pathlib import Path
import requests, yaml, hashlib, csv, time, json, zipfile, io, os
import pandas as pd
from datetime import datetime, timezone

C = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
R = Path(C["raw"])
M = R / "MANIFEST.csv"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def cache(key, url, count, agent="EgyptCalendarUniversity/1.0"):
    """Reuse snapshots offline. New downloads are hashed before manifest registration."""
    old = list(R.glob("*_" + key))
    if old:
        return old[0]
    for i in range(C["attempts"]):
        time.sleep(C["pause"] * 2**i)
        try:
            r = requests.get(url, timeout=C["timeout"], headers={"User-Agent": agent})
            r.raise_for_status()
            b = r.content
            n = count(b)
            break
        except Exception:
            if i + 1 == C["attempts"]:
                raise
    stamp = now()
    p = R / (stamp[:10] + "_" + key)
    p.write_bytes(b)
    with M.open("a", newline="") as f:
        w = csv.writer(f)
        if not f.tell():
            w.writerow("file source_url retrieved_at_utc sha256 rows notes".split())
        w.writerow([p.name, r.url, stamp, digest(b), n, key])
    print(key, flush=True)
    return p


def geo():
    p = cache(
        "EG.zip",
        C["geo"],
        lambda b: len(zipfile.ZipFile(io.BytesIO(b)).read("EG.txt").splitlines()),
    )
    return pd.read_csv(
        zipfile.ZipFile(p).open("EG.txt"),
        sep="\t",
        names="id city ascii aliases lat lon feature code country cc2 admin1 admin2 admin3 admin4 population elevation dem zone modified".split(),
        quoting=3,
        low_memory=False,
    )


def top(g):
    return g[g.feature == "P"].nlargest(C["cities"], "population")


def download(sample=False):
    for c in top(geo()).itertuples():
        for y in C["years"]:
            for m in range(1, 13):
                u = f"{C['api']}/{y}/{m}?latitude={c.lat}&longitude={c.lon}&method={C['method']}"
                p = cache(
                    f"{c.id}-{y}-{m:02}.json", u, lambda b: len(json.loads(b)["data"])
                )
                if sample:
                    print(
                        pd.json_normalize(json.loads(p.read_bytes())["data"][:10]).iloc[
                            :, :5
                        ]
                    )
                    return


if __name__ == "__main__":
    download()

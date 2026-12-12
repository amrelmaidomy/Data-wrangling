import os
from pathlib import Path
if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parents[1])
import sys
from cleaning import *
from scraping import scrape, expand
from integration import integrate
from transformation import transform
from validation import validate
from figures import figures
from publishing import publish


def verify():
    manifest = pd.read_csv(M)
    assert manifest.file.is_unique
    assert set(manifest.file) == {p.name for p in R.iterdir() if p != M}
    for r in manifest.itertuples():
        if digest((R / r.file).read_bytes()) != r.sha256:
            raise ValueError(r.file)
    print("Verified", len(manifest), "SHA-256 hashes")
    logging.info("Verified %d files", len(manifest))


def run():
    """Download only on request, verify snapshots, then validate before publishing."""
    if "--sample" in sys.argv:
        return download(True)
    if "--download" in sys.argv:
        scrape()
        from official import collect
        collect()
        download()
    verify()
    if "--verify" in sys.argv:
        return
    if not list(R.glob("*_EG.zip")):
        raise FileNotFoundError("Missing GeoNames snapshot in offline mode")
    t, n = cities()
    raw = read_api(t)
    x = clean(raw)
    h = expand(x)
    a, counts = integrate(x, t, h)
    d, l = transform(a)
    validate(d, l, h, t)
    notes = figures(raw, x, d, h, counts)
    publish(raw, x, d, l, h, n, t, notes)
    logging.info("Published %d days and %d prayers", len(d), len(l))
    print(len(d), "city-days,", len(l), "prayers")


if __name__ == "__main__":
    logging.Formatter.converter = time.gmtime
    logging.basicConfig(
        filename="logs/pipeline.log",
        level=logging.INFO,
        format="%(asctime)sZ %(levelname)s %(message)s",
    )
    try:
        run()
    except Exception:
        logging.exception("Pipeline stopped")
        raise

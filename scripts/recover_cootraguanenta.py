"""Recover public Cootraguanenta route maps and pages from the Internet Archive."""
import json, hashlib, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urlsplit
from concurrent.futures import ThreadPoolExecutor
OUT=Path("archive-review");OUT.mkdir(exist_ok=True)
BASE="cootraguanenta.com"
TARGETS=[
BASE+"/wp-content/uploads/2026/02/PLANO-RUTA-COTRAGUANENTA-PROVIVIENDA-V1.pdf",
BASE+"/wp-content/uploads/2026/02/PLANO-RUTA-COTRAGUANENTA-COOVID-ALMENDROS-V2-1.pdf",
BASE+"/ruta-1-jose-antonio-galan/",
BASE+"/ruta-2-san-martin/",
BASE+"/wp-content/uploads/2026/02/*",
BASE+"/*"]
def get(url,limit=25000000):
    with urlopen(Request(url,headers={"User-Agent":"ColombiaTransit-ArchiveResearch/1.0"}),timeout=35) as r:
        raw=r.read(limit+1)
        if len(raw)>limit:raise ValueError("size limit")
        return raw
def run(item):
    i,target=item;row={"target":target,"downloads":[],"errors":[]}
    captures=[]
    try:
        q=urlencode({"url":target,"output":"json","filter":"statuscode:200","fl":"timestamp,original,mimetype,statuscode,digest","collapse":"urlkey" if i==5 else "digest","limit":2000 if i==5 else 300})
        raw=get("https://web.archive.org/cdx/search/cdx?"+q,5000000)
        (OUT/f"cdx-{i}.json").write_bytes(raw)
        data=json.loads(raw);captures=[dict(zip(data[0],x)) for x in data[1:]] if data else []
        row["cdx_captures"]=len(captures)
    except Exception as e:row["errors"].append({"source":"cdx","error":str(e)})
    if i<4 and not captures:
        try:
            raw=get("https://archive.org/wayback/available?"+urlencode({"url":"https://"+target}),1000000)
            (OUT/f"available-{i}.json").write_bytes(raw)
            close=json.loads(raw).get("archived_snapshots",{}).get("closest",{})
            if close.get("available") and close.get("timestamp"):
                captures=[{"timestamp":close["timestamp"],"original":"https://"+target}]
            row["availability_capture"]=close
        except Exception as e:row["errors"].append({"source":"availability","error":str(e)})
    if i>=4:
        captures=[c for c in captures if re.search(r"plano[-_]?ruta|provivienda|coovid|almendros|ruta-1-jose|ruta-2-san",c.get("original",""),re.I)]
        row["relevant_captures"]=captures
    for j,c in enumerate(sorted(captures,key=lambda x:x["timestamp"],reverse=True)[:8 if i>=4 else 3]):
        try:
            original=c["original"]
            if urlsplit(original).hostname not in ("cootraguanenta.com","www.cootraguanenta.com"):continue
            raw=get("https://web.archive.org/web/"+c["timestamp"]+"id_/"+original)
            if raw.startswith(b"%PDF-"):ext="pdf"
            elif b"<html" in raw[:4096].lower() or b"<!doctype html" in raw[:4096].lower():ext="html"
            else:raise ValueError("unexpected file format")
            if ".pdf" in urlsplit(original).path.lower() and ext!="pdf":raise ValueError("PDF returned HTML")
            if b"account suspended" in raw[:50000].lower():raise ValueError("archived hosting suspension")
            name=f"capture-{i}-{j}.{ext}";(OUT/name).write_bytes(raw)
            row["downloads"].append({"file":name,"capture":c["timestamp"],"original":original,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)})
        except Exception as e:row["errors"].append({"source":"snapshot","capture":c,"error":str(e)})
    return row
with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(run,enumerate(TARGETS)))
report={"targets":results,"pdf_count":sum(d["file"].endswith(".pdf") for r in results for d in r["downloads"]),"html_count":sum(d["file"].endswith(".html") for r in results for d in r["downloads"]),"limitations":"Failed archive requests do not establish absence of captures. No geometry reconstruction or GTFS changes."}
(OUT/"summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps(report,indent=2,ensure_ascii=False))

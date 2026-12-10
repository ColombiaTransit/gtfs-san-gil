"""Find public municipal PMM/PBOT downloads and signaling-inventory attachments."""
import json,re,hashlib,unicodedata,zipfile,io
from pathlib import Path
from urllib.parse import urljoin,urlsplit,parse_qs
from urllib.request import Request,urlopen
from bs4 import BeautifulSoup
OUT=Path("stop-source-review");OUT.mkdir(exist_ok=True)
PAGES=[
"https://sangil.gov.co/documentos/1774/planes-sectoriales/",
"https://sangil.gov.co/publicaciones/145/secretaria-de-transito/",
"https://www.sangil.gov.co/documentos/1276/dimensiones-urbano/",
"https://sangil.gov.co/documentos/1514/documentacion-adopcion-plan-basico-de-ordenamiento-territorial-pbot/",
"https://www.sangil.gov.co/documentos/1611/documentos-preliminares-del-pbot-del-municipio-de-san-gil/",
"https://www.sangil.gov.co/documentos/1406/urbano/",
"https://www.sangil.gov.co/documentos/1102/8-gestion-de-movilidad/"]
HOSTS={"sangil.gov.co","www.sangil.gov.co"}
def norm(s):return "".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))
def get(url,limit):
    with urlopen(Request(url,headers={"User-Agent":"ColombiaTransit-SanGil-Research/1.0"}),timeout=30) as r:
        raw=r.read(limit+1)
        if len(raw)>limit:raise ValueError("size_limit")
        return raw,r.geturl(),r.headers.get("Content-Type","")
def save(name,v):(OUT/name).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
def main():
    pages=[];links={};queue=[(p,0) for p in PAGES];seen=set()
    pattern=re.compile(r"plan maestro|movilidad|paradero|senaliz|dimension funcional|cartograf|geodatabase|inventario vial|anexo|transporte")
    while queue and len(seen)<20:
        url,depth=queue.pop(0)
        if url in seen:continue
        seen.add(url)
        try:
            raw,final,typ=get(url,5_000_000)
            if "html" not in typ:raise ValueError("not_html")
            soup=BeautifulSoup(raw,"html.parser")
            pages.append({"url":url,"status":"received","title":soup.title.get_text(" ",strip=True) if soup.title else ""})
            for a in soup.select("a[href]"):
                href=urljoin(final,a["href"]);u=urlsplit(href)
                if u.scheme not in ("https","http"):continue
                label=" ".join([a.get_text(" ",strip=True),a.get("title",""),a.get("aria-label","")])
                context=norm(label+" "+href)
                if not pattern.search(context):continue
                if u.hostname not in HOSTS:
                    if re.search(r"drive.google.com|docs.google.com|arcgis.com",u.hostname or ""):links[href]={"url":href,"label":label,"source":url,"type":"external_reference"}
                    continue
                qs=parse_qs(u.query)
                if re.search(r"\.(pdf|zip|rar|7z|xlsx|kml|kmz|shp|geojson|gdb)(?:$|\?)",href,re.I) or "idFile" in qs or "exposeDocument" in href:
                    links[href]={"url":href,"label":label,"source":url,"type":"download"}
                elif depth<1 and "/documentos/" in u.path:queue.append((href,depth+1))
        except Exception as e:pages.append({"url":url,"status":"failed","error":type(e).__name__,"detail":str(e)[:180]})
    save("pages.json",pages);save("catalog.json",list(links.values()))
    # Rank original mobility, stop and signaling data above generic maps.
    def rank(r):
        s=norm(r["label"]+" "+r["url"])
        return 0 if re.search(r"paradero|senaliz|inventario vial",s) else 1 if "plan maestro" in s else 2 if "movilidad" in s or "dimension funcional" in s else 3
    downloads=[]
    for i,r in enumerate(sorted((x for x in links.values() if x["type"]=="download"),key=rank)[:8]):
        try:
            raw,final,typ=get(r["url"],40_000_000)
            if raw.startswith(b"%PDF-"):ext=".pdf"
            elif raw.startswith(b"PK\x03\x04"):ext=".zip"
            elif raw.startswith(b"Rar!"):ext=".rar"
            else:raise ValueError("not_pdf_or_archive")
            name=f"source-{i+1:02d}{ext}"
            (OUT/name).write_bytes(raw)
            result={**r,"file":name,"size":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"status":"received"}
            if ext==".zip":
                with zipfile.ZipFile(io.BytesIO(raw)) as z:
                    result["archive_members"]=z.namelist()[:3000]
                    result["relevant_members"]=[n for n in z.namelist() if pattern.search(norm(n)) or re.search(r"\.(shp|gpkg|kml|kmz|geojson|gdb|xlsx)$",n,re.I)][:500]
            downloads.append(result)
        except Exception as e:downloads.append({**r,"status":"failed","error":type(e).__name__,"detail":str(e)[:180]})
    save("downloads.json",downloads)
    print(json.dumps({"pages_received":sum(p["status"]=="received" for p in pages),"candidate_links":len(links),"downloads":[{k:v for k,v in x.items() if k!="archive_members"} for x in downloads],"limitations":"Only public municipal catalog pages; bounded downloads. No stop positions inferred. No SECOP search."},ensure_ascii=False,indent=2))
if __name__=="__main__":main()

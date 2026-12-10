"""Recover the public mobility-plan report and inspect only route-related pages."""
import hashlib,json,re
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import Request,build_opener,HTTPCookieProcessor
from http.cookiejar import CookieJar
from bs4 import BeautifulSoup
import fitz
OUT=Path("pmm-route-review");OUT.mkdir(exist_ok=True)
DIRECT="https://sangil.gov.co/loader.php?lServicio=Tools2&lTipo=descargas&lFuncion=descargar&idFile=bEORGlMOK4VPzINaazQ0rzpqajU5V3c9PQ"
PAGES=["https://sangil.gov.co/documentos/1774/planes-sectoriales/",
DIRECT,
"https://www.sangil.gov.co/documentos/1774/planes-sectoriales/",
"https://pdfcoffee.com/plan-maestro-de-movilidad-para-el-municipio-de-san-gil-5-pdf-free.html",
"https://pdfcoffee.com/download/plan-maestro-de-movilidad-para-el-municipio-de-san-gil-5-pdf-free.html"]
MAX=150*1024*1024
OPENER=build_opener(HTTPCookieProcessor(CookieJar()))
def get(url,limit):
    headers={"User-Agent":"ColombiaTransit-SanGil-Research/1.0","Accept":"application/pdf,text/html,*/*"}
    if urlsplit(url).hostname in ("sangil.gov.co","www.sangil.gov.co"):
        headers["Referer"]="https://sangil.gov.co/documentos/1774/planes-sectoriales/"
    with OPENER.open(Request(url,headers=headers),timeout=90) as r:
        raw=r.read(limit+1)
        if len(raw)>limit:raise ValueError("size limit")
        return raw,r.geturl(),r.headers.get("Content-Type","")
def save(name,v):(OUT/name).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
def inspect(raw,url):
    d=fitz.open(stream=raw,filetype="pdf")
    if len(d)<160:raise ValueError("Unexpected report length")
    found=[]
    # Printed page 154 need not coincide with PDF index 153. Find title nearby.
    for i in range(140,min(175,len(d))):
        page=d[i];t=page.get_text()
        if re.search(r"Figura\s*(76|78|81|82|83)\b|Tabla\s*(25|26|28|29)\b",t,re.I):
            page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),alpha=False).save(OUT/f"page-{i+1:03d}.png")
            (OUT/f"page-{i+1:03d}.txt").write_text(t,encoding="utf-8")
            drawings=page.get_drawings()
            found.append({"pdf_page":i+1,"text_excerpt":t[:250],"vector_paths":len(drawings),"images":len(page.get_images())})
    if not found:raise ValueError("No matching route pages found in expected range")
    return {"source":url,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"pages":len(d),"route_pages":found}
def main():
    attempts=[];links={};result=None
    for i,url in enumerate(PAGES):
        try:
            raw,final,typ=get(url,MAX)
            if raw.startswith(b"%PDF-"):
                result=inspect(raw,final);break
            soup=BeautifulSoup(raw,"html.parser")
            # Save only public page markup for diagnosing non-anchor download controls.
            (OUT/f"catalog-{i}.html").write_bytes(raw)
            attempts.append({"url":url,"final":final,"status":"html","bytes":len(raw)})
            for e in soup.find_all(True):
                if not any(k in e.attrs for k in ("href","data-href","data-url","data-download","onclick","action","data-idfile")):continue
                label=e.get_text(" ",strip=True)[:500]
                context=" ".join([label,str(e.attrs),e.parent.get_text(" ",strip=True)[:1500] if e.parent else ""])
                if not re.search(r"plan.{0,30}maestro.{0,30}movilidad|download file|descargar",context,re.I):continue
                if "pdfcoffee.com" in final and not re.search(r"download|plan-maestro-de-movilidad-para-el-municipio-de-san-gil",context,re.I):continue
                for k in ("href","data-href","data-url","data-download","action"):
                    val=e.get(k)
                    if isinstance(val,str):
                        u=urljoin(final,val);h=urlsplit(u)
                        if h.scheme in ("https","http") and h.hostname and (h.hostname in ("sangil.gov.co","www.sangil.gov.co","pdfcoffee.com") or h.hostname.endswith(".pdfcoffee.com")) and re.search(r"\.pdf(?:\?|$)|/download/|idFile=|exposeDocument",u,re.I):
                            links[u]=label
        except Exception as e:attempts.append({"url":url,"status":"failed","error":str(e)[:250]})
    if not result:
        for i,url in enumerate(list(links)[:12]):
            if url in PAGES:continue
            try:
                raw,final,typ=get(url,MAX)
                if not raw.startswith(b"%PDF-"):raise ValueError("Not a PDF")
                result=inspect(raw,final);break
            except Exception as e:attempts.append({"url":url,"status":"failed","error":str(e)[:250]})
    save("summary.json",{"report":result,"attempts":attempts,"public_download_candidates":links,"limitations":"No login or restricted downloads attempted. Only route-related page extracts retained; no entire third-party report redistributed. Map colors and route identity need visual review."})
    print(json.dumps({"report":result,"attempts":attempts,"candidate_count":len(links)},ensure_ascii=False,indent=2))
if __name__=="__main__":main()

"""Recover ordered historical centerline candidates from paired PMM vector strokes.
Usage: python scripts/extract_pmm_centerlines.py ORIGINAL.pdf OUTPUT.geojson
Requires pymupdf, numpy, shapely, pyproj. Not a current route or direction confirmation.
"""
import argparse,hashlib,json,math
from pathlib import Path
import fitz,numpy as np
from shapely.geometry import LineString
from pyproj import Transformer
EXPECTED="fd3e6d726c94f84b28e9e1a0a28ab024c553f6a91bd127f1c52821cb75ee3401"
LAYERS={1909:"José Antonio Galán – Ciudadela",1912:"Mateguadua",1915:"Terminal",1918:"Carrera 10 – Almendros",1921:"Libertad – Bosque",1924:"Villa Olímpica",1927:"Paloblanca",1930:"Bella Isla"}
CENTER=np.array([260.98599234542706,347.5351629591673])
UTM=np.array([705659.4561433494,724618.4646089929])
A,B=9.111903434338124,.035395304038322355
INV=Transformer.from_crs(32618,4326,always_xy=True).transform
def project(p):
    q=(np.asarray(p)-CENTER)*[1,-1]
    return q@np.array([[A,B],[-B,A]])+UTM+[-19.673018642825788,8.605932127223443]
def stroke(d):
    p=[tuple(d["items"][0][1])]
    for t,a,b in d["items"]:
        if t!="l" or math.dist(p[-1],a)>.001:raise ValueError("Non-contiguous stroke")
        p.append(tuple(b))
    return LineString(p)
def sample(g,n):
    return np.array([g.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)])
def align(a,b,band=100):
    n,m=len(a),len(b);offsets=[];history=[];prev=None;lo_prev=0
    for i in range(n):
        mid=round(i*(m-1)/(n-1));lo=max(0,mid-band);hi=min(m,mid+band+1)
        ds=np.sum((b[lo:hi]-a[i])**2,axis=1);cur=np.full(hi-lo,np.inf);dirs=np.full(hi-lo,255,dtype=np.uint8)
        for k,j in enumerate(range(lo,hi)):
            if i==0 and j==0:cur[k]=ds[k];dirs[k]=3;continue
            diag=prev[j-1-lo_prev] if i and 0<=j-1-lo_prev<len(prev) else np.inf
            up=prev[j-lo_prev] if i and 0<=j-lo_prev<len(prev) else np.inf
            left=cur[k-1] if k else np.inf
            if diag<=up and diag<=left:cur[k]=ds[k]+diag;dirs[k]=0
            elif up<=left:cur[k]=ds[k]+up;dirs[k]=1
            else:cur[k]=ds[k]+left;dirs[k]=2
        history.append(dirs);offsets.append(lo);prev=cur;lo_prev=lo
    if not np.isfinite(prev[m-1-lo_prev]):raise ValueError("No alignment")
    i,j=n-1,m-1;pairs=[]
    while True:
        pairs.append((i,j));d=history[i][j-offsets[i]]
        if d==3:break
        if d==0:i-=1;j-=1
        elif d==1:i-=1
        elif d==2:j-=1
        else:raise ValueError("Invalid alignment")
    pairs=np.array(pairs[::-1]);return (a[pairs[:,0]]+b[pairs[:,1]])/2,np.linalg.norm(a[pairs[:,0]]-b[pairs[:,1]],axis=1)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("pdf",type=Path);p.add_argument("output",type=Path);args=p.parse_args()
    with args.pdf.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=EXPECTED:raise ValueError("Unexpected source PDF")
    features=[]
    with fitz.open(args.pdf) as doc:
        ds=doc[154].get_drawings()
        for idx,name in LAYERS.items():
            a,b=map(stroke,ds[idx+1:idx+3]);aa,bb=sample(a,math.ceil(a.length/.4)),sample(b,math.ceil(b.length/.4))
            x,y=sample(a,1000),sample(b,1000)
            if np.mean(np.linalg.norm(x-y[::-1],axis=1))<np.mean(np.linalg.norm(x-y,axis=1)):bb=bb[::-1]
            center,gaps=align(aa,bb)
            g=LineString(project(center)).simplify(1,preserve_topology=False)
            props={"route_candidate":name,"pdf_path_index":idx,"source_page":155,"status":"historical_centerline_candidate","length_m":round(g.length,2),"closure_m":round(math.dist(g.coords[0],g.coords[-1]),2),"paired_edge_gap_p95_m":round(float(np.quantile(gaps*np.hypot(A,B),.95)),2),"orientation":"unverified_source_vector_order"}
            features.append({"type":"Feature","properties":props,"geometry":{"type":"LineString","coordinates":[INV(x,y) for x,y in g.coords]}})
    args.output.write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False),encoding="utf-8")
if __name__=="__main__":main()

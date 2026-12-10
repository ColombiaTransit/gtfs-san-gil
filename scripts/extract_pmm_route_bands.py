"""Reproduce the preliminary PMM p155 vector-band extraction from the supplied PDF.

These boundaries are not bus centerlines, ordered journeys, or current route geometry.
Requires the exact original PDF, PyMuPDF and pyproj.
"""
import argparse,hashlib,json,math
from pathlib import Path
import fitz
from pyproj import Transformer
EXPECTED="fd3e6d726c94f84b28e9e1a0a28ab024c553f6a91bd127f1c52821cb75ee3401"
LAYERS={
1909:("BF00FF","José Antonio Galán – Ciudadela","Cootraguanentá",1404),
1912:("00C700","Mateguadua","Cotrasangil",723),
1915:("FFB300","Terminal (historical label; match unconfirmed)","Cootraguanentá",695),
1918:("00BFFF","Carrera 10 – Almendros (historical terminal label)","Cotrasangil",1063),
1921:("F0F000","Libertad – Bosque","Cotrasangil",802),
1924:("ABABAB","Villa Olímpica","Cotrasangil",851),
1927:("66FFFF","Paloblanca","Cootrafonce",1900),
1930:("A3FF33","Bella Isla","Cootrafonce",1256)}
CENTER=(260.98599234542706,347.5351629591673)
UTM=(705659.4561433494,724618.4646089929)
A,B,TX,TY=9.111903434338124,0.035395304038322355,-19.673018642825788,8.605932127223443
INV=Transformer.from_crs(32618,4326,always_xy=True).transform
def project(p):
    u=p[0]-CENTER[0];v=-(p[1]-CENTER[1])
    return INV(UTM[0]+TX+A*u-B*v,UTM[1]+TY+B*u+A*v)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path);parser.add_argument("--output",type=Path,default=Path("san-gil-pmm-route-bands.geojson"))
    args=parser.parse_args()
    with args.pdf.open("rb") as f:actual=hashlib.file_digest(f,"sha256").hexdigest()
    if actual!=EXPECTED:raise ValueError("Unexpected PDF source; re-identify vector objects before extraction")
    with fitz.open(args.pdf) as doc:
        drawings=doc[154].get_drawings()
        features=[]
        for idx,(color,name,operator,count) in LAYERS.items():
            d=drawings[idx];actual_color="".join(f"{round(c*255):02X}" for c in d["fill"])
            if actual_color!=color:raise ValueError(f"Unexpected color {idx}")
            runs=[];run=[]
            for typ,p,q in d["items"]:
                if typ!="l":raise ValueError("Unexpected drawing command")
                p,q=tuple(p),tuple(q)
                if not run or math.dist(p,run[-1])>.001:
                    if len(run)>1:runs.append(run)
                    run=[p,q]
                else:run.append(q)
            if len(run)>1:runs.append(run)
            if sum(map(len,runs))!=count:raise ValueError(f"Unexpected number of vertices {idx}")
            features.append({"type":"Feature","geometry":{"type":"MultiLineString","coordinates":[[project(p) for p in r] for r in runs]},"properties":{"pdf_path_index":idx,"color":"#"+color,"status":"historical_ribbon_boundary_not_route_centerline","source_page":155,"route_candidate":name,"operator_candidate":operator,"identity_status":"inferred_from_terminal_map_not_color_legend"}})
    args.output.write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print(f"Extracted {len(features)} historical ribbon boundaries: {args.output}")
if __name__=="__main__":main()

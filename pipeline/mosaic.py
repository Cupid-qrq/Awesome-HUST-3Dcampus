"""Assemble the sixteen Cycles orthographic views in local east/north metres.
Includes a tiled RGB GeoTIFF, one JPEG and a five-level offline viewing pyramid.
"""
from pathlib import Path
import json,sys,time,math
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
import rasterio
from rasterio.transform import from_origin
from rasterio.enums import Resampling
ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'.work/tiles';O=ROOT/'output'
MAP=ROOT/'viewer/maptiles'
DEST=ROOT/'models/survey/HUST-Ortho.tif'
B=32;W,H=3776,2816
TW,TH=944,704
cv2.setNumThreads(3)
def read(p):
    a=cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_COLOR)
    if a is None:raise ValueError(p)
    return a
def jpeg(file,img,quality):
    cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,quality])[1].tofile(file)
def blend(left,right,diffs):
    assert left.shape==right.shape
    l=left.astype('f4');r=right.astype('f4')
    A=np.linspace(-1,1,2*B,dtype='f4')
    w=np.clip((A+.78)/1.56,0,1);w=w*w*(3-2*w)
    w=w.reshape(1,-1,1)if left.shape[1]==2*B else w.reshape(-1,1,1)
    mean=float(np.abs(l-r).mean())
    # Neighbouring borders sample the same world locations with independent noise.
    diffs.append(round(mean,3))
    if mean>11.:raise ValueError('Inconsistent orthographic camera borders '+str(mean))
    left[:]=np.rint(l*(1-w)+r*w)
def stitch():
    a=np.empty((H*4+2*B,W*4+2*B,3),'uint8')
    diffs=[]
    for j in range(4):
        strip=np.empty((H+2*B,W*4+2*B,3),'uint8')
        for i in range(4):
            img=read(T/f'r{j}c{i}.png')
            assert img.shape==(H+2*B,W+2*B,3)
            x=i*W;d=2*B if i else 0
            if i:blend(strip[:,x:x+d],img[:,:d],diffs)
            strip[:,x+d:x+W+2*B]=img[:,d:]
        y=j*H;d=2*B if j else 0
        if j:blend(a[y:y+d],strip[:d],diffs)
        a[y+d:y+H+2*B]=strip[d:]
    print('Matched borders',diffs,flush=True)
    return a[B:-B,B:-B],diffs
def pyramids(image):
    MAP.mkdir(exist_ok=True)
    sizes={};tasks=[]
    for z in range(4,-1,-1):
        n=2**z
        L=image if z==4 else cv2.resize(image,(TW*n,TH*n),interpolation=cv2.INTER_AREA)
        if z==2:
            jpeg(MAP/'poster.jpg',cv2.resize(L,(2360,1760),interpolation=cv2.INTER_AREA),93)
        def worker(ij):
            x,y=ij
            dest=MAP/f'{z}-{x}-{y}.jpg'
            jpeg(dest,L[y*TH:y*TH+TH,x*TW:x*TW+TW],92 if z<4 else 94)
            test=read(dest);assert test.shape==(TH,TW,3)
            return dest.stat().st_size
        with ThreadPoolExecutor(max_workers=4)as pool:
            cells=list(pool.map(worker,[(x,y)for y in range(n)for x in range(n)]))
        sizes[z]={'count':len(cells),'bytes':sum(cells)}
        print('Level',z,sizes[z],flush=True)
    return sizes
def geotiff(image):
    h,w=image.shape[:2]
    crs=rasterio.crs.CRS.from_wkt((ROOT/'models/survey/HUST-Local.prj').read_text(encoding='utf8'))
    tf=from_origin(-2208,1760,.25,.25)
    with rasterio.Env(GDAL_NUM_THREADS='3',GDAL_CACHEMAX=192*1024**2,COMPRESS_OVERVIEW='JPEG',JPEG_QUALITY_OVERVIEW='91',PHOTOMETRIC_OVERVIEW='YCBCR',GDAL_PAM_ENABLED='NO'):
        with rasterio.open(DEST,'w',driver='GTiff',height=h,width=w,count=3,dtype='uint8',tiled=True,
                 blockxsize=512,blockysize=512,compress='JPEG',jpeg_quality=95,photometric='YCBCR',
                 interleave='pixel',crs=crs,transform=tf) as dataset:
            for j in range(0,h,1024):
                img=image[j:j+1024,:,::-1]
                dataset.write(img.transpose(2,0,1).copy(),window=((j,j+len(img)),(0,w)))
            dataset.update_tags(AREA_OR_POINT='Area',TIFFTAG_IMAGEDESCRIPTION='HUST / Hongshan campus model. Rendered orthographic projection. Not aerial photography.',
              TIFFTAG_COPYRIGHT='Map data (c) OpenStreetMap contributors / ODbL. Includes GlobalBuildingAtlas, CC BY-NC 4.0.')
            dataset.build_overviews([2,4,8,16],Resampling.average)
        with rasterio.open(DEST)as ds:
            assert ds.crs==crs and ds.count==3 and ds.transform==tf and tuple(ds.bounds)==(-2208.,-1056.,1568.,1760.)
            assert ds.overviews(1)==[2,4,8,16]
            residuals=[]
            for x,y in [(-856,-553),(399,-139),(-424,644),(-1275,-807),(1015,60)]:
                iy,ix=ds.index(x,y)
                assert (iy,ix)==(4*(1760-y),4*(2208+x))
                v=ds.read(window=((iy,iy+32),(ix,ix+32))).transpose(1,2,0)[:,:,::-1]
                err=float(np.abs(v.astype('f4')-image[iy:iy+32,ix:ix+32]).mean())
                assert err<17,err
                residuals.append(round(err,4))
    print('TIFF',DEST.stat().st_size,'5 windows',residuals,flush=True)
    return residuals
def main():
    start=time.monotonic()
    image,diffs=stitch()
    sizes=pyramids(image)
    jpg=O/'HUST-Ortho.jpg'
    jpeg(jpg,image,95)
    small=cv2.imdecode(np.fromfile(jpg,'uint8'),cv2.IMREAD_REDUCED_COLOR_8)
    assert small.shape==(1408,1888,3) and small.std()>9
    err=geotiff(image)
    result=dict(valid=True,pixels=[15104,11264],pixel_size_m=.25,bounds=[-2208,-1056,1568,1760],
        composite='16 north-up Cycles views. 32 pixels of overlap per side.',source='models/HUST.blend',
        overlap_errors_mean_rgb=diffs,geotiff_test_mean_rgb=err,web_levels=sizes,
        tiff_bytes=DEST.stat().st_size,jpg_bytes=jpg.stat().st_size,elapsed_s=round(time.monotonic()-start,3))
    (ROOT/'.work/checks/mosaic.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('Completed',result['elapsed_s'])
if __name__=='__main__':main()

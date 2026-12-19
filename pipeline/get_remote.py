"""Download only intersecting row groups and GeoTIFF blocks from open datasets.
Run from repository root. The resulting small local subsets can be used offline.
"""
from pathlib import Path
import io, struct, sys, time, math, concurrent.futures
import requests, numpy as np
import pyarrow.parquet as pq
import pyarrow.compute as pc
import tifffile
from pyproj import Transformer

B = 114.391,30.501,114.450,30.535
BASE = Path('sources/dem')
GBA = 'https://data.source.coop/tge-labs/globalbuildingatlas-lod1/e110_n35_e115_n30.parquet'
CHM = 'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/132120030.tif'

class Partial(io.RawIOBase):
    def __init__(self, url, first=65536):
        self.url=url
        self.pos=0
        self.ranges=[]
        self.fetch(0,first)
    def fetch(self,a,b):
        for retry in range(4):
            try:
                with requests.get(self.url,headers={'Range':f'bytes={a}-{b-1}'},stream=True,timeout=75) as req:
                    if req.status_code!=206: raise ValueError('Range request failed '+str(req.status_code))
                    span,size=req.headers['content-range'].split('/')
                    self.size=int(size)
                    assert int(span.split(' ')[1].split('-')[0])==a,span
                    data=req.content
                    assert len(data)==min(b,self.size)-a
                    self.ranges.append((a,a+len(data),data))
                    return data
            except Exception:
                if retry==3:raise
                time.sleep(2**retry)
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.pos
    def seek(self,off,whence=0):
        self.pos=[0,self.pos,self.size][whence]+off
        return self.pos
    def read(self,n=-1):
        a=self.pos;b=self.size if n is None or n<0 else min(self.size,a+n)
        self.pos=b
        if a>=b:return b''
        for x,y,v in self.ranges:
            if a>=x and b<=y:return v[a-x:b-x]
        return self.fetch(a,b)
    def many(self,spans,gap=1000):
        chunks=[]
        for a,b in sorted(spans):
            if not chunks or chunks[-1][1]+gap<a or chunks[-1][1]-chunks[-1][0]>4000000:
                chunks.append([a,b])
            else:chunks[-1][1]=max(chunks[-1][1],b)
        print('Ranges',len(chunks),'MB',round(sum(b-a for a,b in chunks)/1e6,2),flush=True)
        with concurrent.futures.ThreadPoolExecutor(5) as p:list(p.map(lambda x:self.fetch(*x),chunks))
def gba():
    f=Partial(GBA)
    f.fetch(f.size-1600000,f.size)
    p=pq.ParquetFile(f)
    rows=[];spans=[]
    for i in range(p.num_row_groups):
        r=p.metadata.row_group(i)
        if r.column(5).statistics.min>B[2] or r.column(7).statistics.max<B[0] or r.column(6).statistics.min>B[3] or r.column(8).statistics.max<B[1]:continue
        rows.append(i)
        for j in range(r.num_columns):
            c=r.column(j);o=c.dictionary_page_offset if c.has_dictionary_page else c.data_page_offset
            spans.append((o,o+c.total_compressed_size))
    print('GBA blocks',rows,flush=True)
    f.many(spans)
    table=p.read_row_groups(rows)
    in_box=None
    for field,func,v in [('xmin',pc.less,B[2]),('ymin',pc.less,B[3]),('xmax',pc.greater,B[0]),('ymax',pc.greater,B[1])]:
        a=func(pc.struct_field(table['bbox'],field),v)
        in_box=pc.and_(in_box,a) if in_box is not None else a
    table=table.filter(in_box)
    print(table.num_rows,table.schema,flush=True)
    pq.write_table(table,BASE/'gba.parquet',compression='zstd')
def canopy():
    f=Partial(CHM,3*1024*1024)
    with tifffile.TiffFile(f) as t:
        pg=t.pages[0]
        print('CHM',t.geotiff_metadata,pg.shape,pg.dtype,pg.tilewidth,pg.tilelength,pg.nodata,flush=True)
        scale=t.geotiff_metadata['ModelPixelScale'][0]
        x0,y0=t.geotiff_metadata['ModelTiepoint'][3:5]
        x1,y1,x2,y2=Transformer.from_crs(4326,3857,always_xy=True).transform_bounds(*B)
        w,h=(pg.tilewidth,pg.tilelength) if pg.is_tiled else (pg.shape[1],pg.rowsperstrip)
        cols=math.ceil(pg.shape[1]/w)
        c0,c1=math.floor((x1-x0)/scale/w),math.ceil((x2-x0)/scale/w)
        r0,r1=math.floor((y0-y2)/scale/h),math.ceil((y0-y1)/scale/h)
        print(c0,c1,r0,r1,cols,flush=True)
        assert 0<=c0<c1<=cols and 0<=r0<r1<=math.ceil(pg.shape[0]/h)
        offset=math.floor((x1-x0)/scale)-c0*w
        stop=math.ceil((x2-x0)/scale)-c0*w
        arr=np.zeros(((r1-r0)*h,stop-offset),pg.dtype)
        tiles=[(r*cols+c,(r-r0)*h,(c-c0)*w) for r in range(r0,r1) for c in range(c0,c1)]
        f.many([(pg.dataoffsets[i],pg.dataoffsets[i]+pg.databytecounts[i]) for i,_,_ in tiles if pg.databytecounts[i]],gap=30000)
        for i,y,x in tiles:
            if pg.databytecounts[i]:
                f.seek(pg.dataoffsets[i]);block=pg.decode(f.read(pg.databytecounts[i]),i)[0]
                i0,i1=max(x,offset),min(x+w,stop)
                arr[y:y+h,i0-offset:i1-offset]=block.reshape(h,w)[:,i0-x:i1-x]
        print(arr.shape,np.nanpercentile(arr,[0,25,50,75,90,95,99,100]),flush=True)
        np.savez_compressed(BASE/'canopy.npz',height=arr,x0=x0+(c0*w+offset)*scale,y0=y0-r0*h*scale,scale=scale)
if __name__=='__main__':
    if 'gba' in sys.argv:gba()
    if 'canopy' in sys.argv:canopy()

"""Clip Sentinel 2 COGs to our study area, keep reflectance bands locally."""
from get_remote import *
from site_data import CRS
DATES=['S2A_50RKU_20261007_0_L2A','S2B_50RKU_20261129_0_L2A','S2C_50RKU_20260627_0_L2A']
channels=['B04','B03','B02','B08']
def band(task):
    date,ch=task
    day=date.split('_')[2]
    url=f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/50/R/KU/{day[:4]}/{int(day[4:6])}/{date}/{ch}.tif'
    file=Partial(url,64000)
    with tifffile.TiffFile(file) as f:
        t=f.geotiff_metadata;p=f.pages[0];w,h=p.tilewidth,p.tilelength
        scale=t['ModelPixelScale'][0];x0,y0=t['ModelTiepoint'][3:5]
        x1,y1,x2,y2=Transformer.from_crs(4326,32650,always_xy=True).transform_bounds(*B)
        c0,c1=math.floor((x1-x0)/scale/w),math.ceil((x2-x0)/scale/w)
        r0,r1=math.floor((y0-y2)/scale/h),math.ceil((y0-y1)/scale/h)
        cols=math.ceil(p.shape[1]/w)
        a=np.zeros(((r1-r0)*h,(c1-c0)*w),p.dtype)
        tiles=[(r*cols+c,(r-r0)*h,(c-c0)*w) for r in range(r0,r1) for c in range(c0,c1)]
        for i,y,x in tiles:
            if p.databytecounts[i]:
                file.seek(p.dataoffsets[i])
                a[y:y+h,x:x+w]=p.decode(file.read(p.databytecounts[i]),i)[0].reshape(h,w)
        print(date,ch,np.percentile(a,[0,10,50,90,100]),flush=True)
        return a,x0+c0*w*scale,y0-r0*h*scale
if __name__=='__main__':
    for dt in DATES:
        dst=BASE/(dt+'.npz')
        if dst.exists():continue
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            bands=list(pool.map(band,[(dt,ch) for ch in channels]))
        np.savez_compressed(dst,data=np.stack([b[0] for b in bands]),x0=bands[0][1],y0=bands[0][2],scale=10.)

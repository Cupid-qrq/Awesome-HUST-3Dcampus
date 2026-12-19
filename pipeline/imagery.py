"""Campus elevation, building heights and vegetation from the local raster subsets."""
from site_data import *
from scipy.ndimage import map_coordinates
import tifffile, pyarrow.parquet as pq

@lru_cache(None)
def canopy():
    d=np.load(SRC/'dem/canopy.npz')
    return d['height'],float(d['x0']),float(d['y0']),float(d['scale'])

def crown(x,y,off=(0,0)):
    a,b,c,s=canopy()
    mx,my=merc(x-off[0],y-off[1])
    return map_coordinates(a,[(c-my)/s-.5,(mx-b)/s-.5],order=1,mode='constant')

@lru_cache(None)
def copernicus():
    return tifffile.imread(SRC/'dem/Copernicus_N30E114.tif',maxworkers=3)
def dem(x,y):
    lon,lat=geo(x,y)
    return map_coordinates(copernicus(),[(31-lat)*3600,(lon-114)*3600],order=1,mode='nearest')

@lru_cache(None)
def geoatlas():
    p=pq.read_table(SRC/'dem/gba.parquet').to_pydict()
    polys=shapely.from_wkb(p['geometry'])
    geoms=shapely.transform(polys,proj,interleaved=False)
    return [Feature('g'+str(i),dict(typ=a,oid=b,height=h,var=v),g if g.is_valid else g.buffer(0)) for i,(a,b,h,v,g) in enumerate(zip(p['source'],p['id'],p['height'],p['var'],geoms)) if g.area>4]

utm=pyproj.Transformer.from_crs(CRS,32650,always_xy=True).transform

@lru_cache(None)
def bands(date):
    f=next((SRC/'dem').glob(f'S2*_{date}_*.npz'))
    d=np.load(f)
    return (d['data'],float(d['x0']),float(d['y0']))

def reflectance(x,y,date='20261007',off=(0,0)):
    xx,yy=utm(x-off[0],y-off[1])
    im,x0,y0=bands(date)
    coords=[(y0-yy)*.1-.5,(xx-x0)*.1-.5]
    return [map_coordinates(ch,coords,order=1,output=np.float32) for ch in im]

def recent_veg(x,y):
    v=[]
    for date in ['20261007','20260627','20261129']:
        red,green,blue,nir=reflectance(x,y,date)
        v.append((nir-red)/(nir+red+1))
    # Additional autumn sample helps flag newly cleared and paved areas
    return v[0]*.55+v[1]*.32+v[2]*.13

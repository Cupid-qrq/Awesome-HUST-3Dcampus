"""Metric campus survey, +E,+N,+up internally. WGS84 to local azimuthal equidistant."""
import os, sys, math, json, csv, re
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
from functools import lru_cache
import numpy as np
import pyproj
import shapely
from shapely.geometry import Point, Polygon, LineString, MultiPolygon, MultiLineString, box, mapping
from shapely.ops import polygonize, unary_union, transform, linemerge
from lxml import etree

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'sources'
WORK=ROOT/'.work'
OUT=ROOT/'viewer/data'
MODELS=ROOT/'models'
CENTER=(114.417,30.517)
CRS=f'+proj=aeqd +lat_0={CENTER[1]} +lon_0={CENTER[0]} +ellps=WGS84 +units=m +no_defs'
proj=pyproj.Transformer.from_crs('EPSG:4326',CRS,always_xy=True).transform
geo=pyproj.Transformer.from_crs(CRS,'EPSG:4326',always_xy=True).transform
merc=pyproj.Transformer.from_crs(CRS,'EPSG:3857',always_xy=True).transform

def parts(g,kind='Polygon'):
    if g.is_empty:return
    if g.geom_type==kind:yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from parts(p,kind)

def polygons(g):
    return list(parts(g))
def lines(g):
    return list(parts(g,'LineString'))

@dataclass
class Feature:
    id:str
    t:dict
    g:object
    def get(self,key,default=''):return self.t.get(key,default)
    @property
    def name(self):return self.get('name') or self.get('name:zh')
    @property
    def p(self):
        q=self.g.centroid
        return (q.x,q.y)
    def __repr__(self):
        x,y=self.p
        return f'{self.id}: {self.name} ({x:.0f},{y:.0f})'

def number(tag,default=None):
    if not tag:return default
    match=re.match(r'^\s*(-?\d+(?:\.\d+)?)',str(tag))
    return float(match[1]) if match else default

def tags(row):
    return {child.get('k'):child.get('v') for child in row.iterfind('tag')}

def geometry(coords):
    if len(coords)<2:return Point(coords[0]) if coords else Point()
    if len(coords)>=4 and coords[0]==coords[-1]:
        g=Polygon(coords)
        if not g.is_valid:g=g.buffer(0)
        return g
    return LineString(coords)

class Survey:
    def __init__(self,path=SRC/'osm/wuhan-campus.osm'):
        doc=etree.parse(str(path))
        coords={};self.nodes={};self.ways={};self.relations={}
        self.member_ids={}
        for n in doc.iterfind('node'):
            k=n.get('id')
            coords[k]=p=tuple(round(z,3) for z in proj(float(n.get('lon')),float(n.get('lat'))))
            if len(n):
                self.nodes[k]=Feature('n'+k,tags(n),Point(p))
        seq={}
        for w in doc.iterfind('way'):
            k=w.get('id')
            pts=seq[k]=[coords[x.get('ref')] for x in w.iterfind('nd') if x.get('ref') in coords]
            if len(pts)>1:self.ways[k]=Feature('w'+k,tags(w),geometry(pts))
        for r in doc.iterfind('relation'):
            t=tags(r)
            if t.get('type')!='multipolygon':continue
            k=r.get('id')
            rings={'outer':[],'inner':[]}
            self.member_ids[k]=[]
            for m in r.iterfind('member'):
                j=m.get('ref');role=m.get('role') or 'outer'
                if j in seq and role in rings and len(seq[j])>=2:
                    rings[role].append(LineString(seq[j]))
                    if role=='outer':self.member_ids[k].append(j)
            if not rings['outer']:continue
            def join(ls):
                return unary_union([p.buffer(0) for p in polygonize(ls)])
            outer=join(rings['outer'])
            if outer.is_empty:continue
            if k=='10717498':self.envelope=outer
            self.relations[k]=Feature('r'+k,t,outer.difference(join(rings['inner'])))
        self.bound=self.relations['10717498'].g
        self.index={x.id:x for coll in (self.nodes,self.ways,self.relations) for x in coll.values()}
        self.areas={k:v for k,v in self.index.items() if v.g.geom_type in ('Polygon','MultiPolygon') and not v.g.is_empty}
        mapped={j for k,f in self.relations.items() if f.get('building') for j in self.member_ids[k]}
        self.buildings=[v for v in self.areas.values() if v.get('building') and v.get('building')!='no' and not (v.id.startswith('w') and v.id[1:] in mapped)]
        self.roads=[v for v in self.ways.values() if v.get('highway') and not v.get('area')=='yes' and v.g.length>0]
        self.points=[v for v in self.nodes.values() if v.name]
        self.sports=[v for v in self.areas.values() if v.get('sport') or v.get('leisure') in ('pitch','track','sports_centre','stadium')]
        self.water=[v for v in self.areas.values() if v.get('natural')=='water' or v.get('water') or v.get('landuse')=='reservoir']
    def subset(self,fs,area=None,inside=False):
        if area is None:area=self.bound
        return [f for f in fs if area.intersects(f.g.representative_point() if inside else f.g)]
    def __getitem__(self,k):
        return self.index[str(k) if str(k)[0] in 'wnr' else 'w'+str(k)]

"""Compare the browser's day vectors to a second solar model at the AEQD origin.
'astral' is used only here, with refraction disabled for a like-for-like comparison.
"""
import datetime as dt, math,subprocess,json
from pathlib import Path
from astral import Observer
from astral.sun import azimuth,elevation
ROOT=Path(__file__).resolve().parents[1]
site=Observer(30.517,114.417,0)
command="import {sun} from './viewer/src/solar.mjs';const q=[];for(const d of ['2026-03-20','2026-06-21','2026-09-23','2026-12-22'])for(const m of [480,600,720,745,840,960,1020])q.push([d,m,sun(d,m)]);console.log(JSON.stringify(q))"
values=json.loads(subprocess.check_output(['node','--input-type=module','-e',command],cwd=ROOT))
rows=[]
for date,minutes,s in values:
    t=dt.datetime.fromisoformat(date+'T00:00:00+08:00')+dt.timedelta(minutes=minutes)
    theta=azimuth(site,t);e=elevation(site,t,with_refraction=False)
    ang=math.radians(theta);alt=math.radians(e)
    real=(math.sin(ang)*math.cos(alt),math.cos(ang)*math.cos(alt),math.sin(alt))
    virtual=(s['east'],s['north'],s['up'])
    delta=math.degrees(math.acos(min(1.,max(-1.,sum(x*y for x,y in zip(real,virtual))))))
    assert abs(math.hypot(*virtual)-1)<.0000001
    rows.append(dict(cst=t.isoformat(),alt_deg=s['elevation'],az_deg=s['azimuth'],shade_10m=s['shade'],
                     astral_alt_deg=e,astral_az_deg=theta,direction_difference_deg=delta))
maximum=max(q['direction_difference_deg']for q in rows)
print('Max vector difference',maximum,'deg in',len(rows),'cases')
assert maximum<1.
(ROOT/'.work/checks/sun.json').write_text(json.dumps(dict(verified_dates=len(rows),comparison_model='Astral 3.2, no refraction',max_direction_delta_deg=maximum,results=rows),indent=2),encoding='utf8')

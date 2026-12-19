"""Run project stages in dependency order from a PowerShell session with env.ps1.
No network activity. Writes into the current project tree. Use --dry-run to list commands.
"""
import subprocess,sys,os,shutil,argparse,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LOCAL=ROOT/'.work'
BLENDER=LOCAL/'blender-4.5.7-windows-x64/blender.exe'
PARSER=argparse.ArgumentParser()
STAGES=['mesh','app','portable','exchange','library','drawings','native','timeline','verify','survey','relief','plan','stills','ultra','pano','overhead','film','sound','movie','publish','core']
PARSER.add_argument('stages',choices=STAGES,nargs='+')
PARSER.add_argument('--dry-run',action='store_true')
PARSER.add_argument('--cpu',action='store_true')
PARSER.add_argument('--blender',default=str(BLENDER))
PARSER.add_argument('--resume',action='store_true',help='Resume an interrupted film/panorama render.')
PARSER.add_argument('--samples',type=int,default=None,help='Override the still and panorama samples only')
PARSER.add_argument('--pano-width',type=int,default=5120)
def run(a):
    os.chdir(ROOT)
    for sub in ('.work/tmp','.work/materials','.work/checks','models/survey','output/pdf','output/4K','output/360','.work/plates','viewer/assets','viewer/vendor','viewer/data','.work/pdfs'):
        if not a.dry_run:(ROOT/sub).mkdir(exist_ok=True,parents=True)
    def command(*items):
        args=[str(v)for v in items]
        print('>',subprocess.list2cmdline(args),flush=True)
        if not a.dry_run:subprocess.run(args,cwd=ROOT,check=True)
    def execute(script,*args):
        command(sys.executable,'-B','-u','pipeline/'+script+'.py',*args)
    def native(script,*args,read=False):
        was=['models/HUST.blend']if read else []
        command(a.blender,'-b','--factory-startup','-noaudio','-t','10',*was,'--python-exit-code','1',
            '--python','pipeline/'+script+'.py','--',*args,*(['--cpu']if a.cpu else []))
    def job(stage):
        started=time.monotonic()
        if stage=='mesh':
            command(sys.executable,'-B','-c',"import sys;sys.path.insert(0,'pipeline');import get_materials;get_materials.link()")
            order='terrain materials planting canopy fringe architecture axis landmarks gardens extras landmesh sports streets bridges works meadow mobility life catalog'.split()
            for name in order:execute(name,*(['--textures']if name=='canopy'else []))
        if stage=='app':
            command('node','pipeline/bundle.cjs')
            execute('offline')
        if stage=='portable':execute('portable')
        if stage=='exchange':
            execute('exchange')
            execute('geometry_audit')
            execute('walks')
        if stage=='library':
            if not (ROOT/'viewer/data/buildings.glb').exists():execute('offline','--restore')
            command('node','--max-old-space-size=4450','pipeline/library.mjs')
            execute('building_zip')
        if stage=='drawings':
            if not (ROOT/'models/HUST-Library.zip').exists():job('library')
            elif not (ROOT/'viewer/data/catalog.json').exists():execute('offline','--restore')
            execute('ortho');execute('check_ortho')
            execute('elevations');execute('check_elevations');execute('sheet_index')
        if stage=='overhead':
            native('ortho_ground','--samples',a.samples or 18,*(['--resume']if a.resume else []))
            execute('mosaic')
        if stage=='native':
            native('blender_scene','--output','models/HUST.blend','--width',3840,'--ratio',16/9,'--samples',64,'--world',1.12,'--exposure',.13)
            native('verify_native',read=True)
        if stage=='timeline':
            native('film','--open','models/HUST.blend','--samples',8,'--timeline','models/HUST-Film.blend')
            command(a.blender,'-b','--factory-startup','-noaudio','-t','7','models/HUST-Film.blend','--python-exit-code','1','--python','pipeline/verify_film_scene.py')
        if stage=='verify':
            command('node','--max-old-space-size=5112','pipeline/check.cjs')
            command('node','--max-old-space-size=5112','pipeline/check.cjs','models/HUST.glb','models/HUST-Standard.glb','models/HUST-Buildings.glb')
            execute('audit')
            native('verify_native',read=True);native('test_dcc')
        if stage=='survey':execute('geopackage');execute('cad')
        if stage=='relief':
            execute('relief')
            command(a.blender,'-b','--factory-startup','-noaudio','-t','6','--python-exit-code','1','--python','pipeline/relief_preview.py','--','--width',2400,'--samples',28)
        if stage=='plan':execute('planprint','--refresh')
        if stage=='stills':
            native('blender_scene','--open','models/HUST.blend','--render','views','--prefix','print','--width',3840,
                   '--samples',a.samples or 32,'--ratio',16/9,'--world',1.12,'--exposure',.13)
        if stage=='ultra':
            native('blender_scene','--open','models/HUST.blend','--render','all,axis,east9','--prefix','ultra','--width',7680,
                   '--samples',a.samples or 32,'--ratio',16/9,'--world',1.12,'--exposure',.13)
        if stage=='pano':
            opts=['--continue-existing']if a.resume else []
            native('panorama','--width',6144,'--samples',a.samples or 28,'--shots','pagoda',*opts)
            native('panorama','--width',a.pano_width,'--samples',a.samples or 24,'--continue-existing')
        if stage=='film':
            native('film','--open','models/HUST.blend','--samples',8,'--dir','.work/film',*([]if a.resume else ['--overwrite']))
        if stage=='sound':execute('score')
        if stage=='movie':execute('finish_film');execute('check_film')
        if stage=='publish':
            if not (ROOT/'viewer/data/catalog.json').exists():execute('offline','--restore')
            execute('thumbs','print');execute('publication');execute('book');execute('check_publication')
        print(stage,'complete',round(time.monotonic()-started,2),'s',flush=True)
    for name in a.stages:
        if name=='core':
            for stage in ['mesh','exchange','library','app','native','timeline','verify','survey','relief','plan']:job(stage)
        else:job(name)
if __name__=='__main__':run(PARSER.parse_args())

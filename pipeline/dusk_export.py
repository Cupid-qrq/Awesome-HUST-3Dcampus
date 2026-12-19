"""Export real 4K night plates from the offline viewer's regular camera tool.
Run after starting serve.py. Chromium is launched from the local Playwright CLI
configuration, using the project working directory and cache set in env.ps1.
"""
from pathlib import Path
import sys,subprocess,json,re,os,argparse,struct
ROOT=Path(__file__).resolve().parents[1]
CLI=ROOT/'.work/node_modules/.bin/playwright-cli.cmd'
OUT=ROOT/'output/Dusk'
VIEWS=json.loads((ROOT/'viewer/data/views.json').read_text(encoding='utf8'))
def pxcheck(path):
    if not path.exists() or path.stat().st_size<48000:return False
    with path.open('rb')as f:data=f.read(24)
    return data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==(3840,2160)
def cli(args,session):
    command=[str(CLI),'-s='+session,*args]
    p=subprocess.run(command,cwd=ROOT,capture_output=True,timeout=110,encoding='utf8',errors='replace')
    cap=p.stdout+'\n'+p.stderr
    with (ROOT/'.work/dusk-playwright.log').open('a',encoding='utf8')as f:f.write(cap)
    if p.returncode!=0 or '### Error' in cap:raise RuntimeError(cap[:900])
    return cap
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=18137)
    p.add_argument('--continue-existing',action='store_true')
    p.add_argument('--session',default='dusk')
    p.add_argument('--connected',action='store_true')
    a=p.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    def code(s):return cli(['run-code','async page => { '+s+' }'],a.session)
    if not a.connected:cli(['open',f'http://127.0.0.1:{a.port}/?light=dusk','--config=.work/pw.json'],a.session)
    try:
        result=code("await page.setViewportSize({width:1600,height:900});await page.emulateMedia({reducedMotion:'reduce'});await page.locator('body.dusk[data-ready=true]').waitFor();await page.locator('#loading').waitFor({state:'hidden'});return page.url()")
        if 'light=dusk' not in result:raise ValueError('Switch to dusk before exporting.')
        todo=[]
        for i,v in enumerate(VIEWS,1):
            name=str(i).zfill(2)+'_'+v['id']+'.png'
            if not a.continue_existing or not pxcheck(OUT/name):todo.append([v['id'],name])
        for j in range(0,len(todo),4):
            group=todo[j:j+4]
            items=json.dumps(group,separators=(',',':')).replace('"',"'")
            reply=code("const seen=[];for(const [key,fn] of "+items+"){"
               "await page.locator('#frames [data-view='+key+']').click();"
               "await page.locator('#frames .active[data-view='+key+']').waitFor();"
               "await page.waitForTimeout(810);"
               "const [d]=await Promise.all([page.waitForEvent('download'),page.locator('[data-action=shot]').first().click()]);"
               "await d.saveAs('output/Dusk/'+fn);seen.push(page.url())}return seen")
            for k,name in group:
                if not pxcheck(OUT/name):raise ValueError(name)
                if k!='all' and ('view='+k) not in reply:raise ValueError('missing marker '+k)
            print('Dusk',', '.join(v[0]for v in group),flush=True)
        status=cli(['console'],a.session).split('### Ran')[0][:280]
        print(status)
        counts=[]
        for i,v in enumerate(VIEWS,1):
            p=OUT/(str(i).zfill(2)+'_'+v['id']+'.png')
            assert pxcheck(p)
            counts.append(dict(id=v['id'],width=3840,height=2160,bytes=p.stat().st_size))
        (ROOT/'.work/checks/dusk.json').write_text(json.dumps(dict(images=counts,console=status),ensure_ascii=False,indent=2),encoding='utf8')
    finally:
        if not a.connected:cli(['close'],a.session)
if __name__=='__main__':run()

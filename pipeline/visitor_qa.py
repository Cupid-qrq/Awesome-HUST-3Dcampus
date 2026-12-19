"""Exercise the controls from the campus and gallery pages.
Requires the workspace Playwright CLI profile. The browser never leaves the project.
"""
from dusk_export import cli,ROOT,VIEWS
import json,sys,re
from pathlib import Path
def browser(code,session):
    answer=cli(['run-code','async page => { '+' '.join(code.splitlines())+' }'],session)
    found=re.search(r'### Result\s+([^\r\n]+)',answer)
    if not found:raise RuntimeError(answer[:320])
    return json.loads(found[1])
def start(name,session):
    url=(ROOT/name).as_uri()
    return browser(f"await page.setViewportSize({{width:1536,height:960}});await page.goto('{url}');await page.waitForTimeout(480);return page.url()",session)
def check(session):
    lines=cli(['console'],session)
    mat=re.search(r'Errors:\s*(\d+), Warnings:\s*(\d+)',lines)
    if not mat:raise RuntimeError(lines[:190])
    return dict(errors=int(mat[1]),warnings=int(mat[2]))
def test_app(s):
    report={}
    pageUrl=start('viewer/index.html',s)
    report['direct_file']=pageUrl.startswith('file:')
    intro=browser("await page.locator('body[data-ready=true]').waitFor({timeout:58000});await page.locator('#loading').waitFor({state:'hidden'});await page.emulateMedia({reducedMotion:'reduce'});return [page.url().includes('viewer/index.html'),await page.locator('#frames button').count()]",s)
    assert intro==[True,36],intro
    odd=[]
    for i in range(0,len(VIEWS),9):
        group=VIEWS[i:i+9]
        keys=json.dumps([v['id']for v in group]).replace('"',"'")
        values=browser("const result=[];for(const k of "+keys+"){await page.locator('#frames [data-view='+k+']').click();await page.locator('#frames [data-view='+k+'].active').waitFor();await page.waitForTimeout(270);result.push([k,await page.locator('#placeTitle').innerText()])}return result",s)
        odd.extend([v[0]for v,r in zip(values,group)if v[1]!=r['title']])
    report['bookmarks']=36;report['mismatched_titles']=odd;assert not odd
    print('36 viewer bookmarks',flush=True)
    ask=browser("const result=[];for(const word of ['东9楼','xishierlou','醉晚亭','光谷体育馆','喻家山','南一楼']){await page.locator('#query').fill(word);await page.locator('#query').press('Enter');await page.locator('#card').waitFor();result.push([word,await page.locator('#cardName').textContent()]);await page.locator('[data-action=discard]').click()}return result",s)
    report['search']=ask;print('Matches',ask,flush=True)
    assert ask[0][1]=='东九楼' and ask[1][1]=='西十二楼'
    ui=browser("await page.locator('[data-action=light]').click();for(const k of ['afternoon','dusk','day']){await page.locator('[data-light='+k+']').click();await page.waitForTimeout(510)}for(const k of ['autumn','spring','summer'])await page.locator('[data-season='+k+']').click();await page.keyboard.press('Escape');await page.locator('[data-action=layers]').click();const count=await page.locator('#checks input').count();for(let i=0;i<count;i++){let c=page.locator('#checks input').nth(i);await c.uncheck();await c.check()}await page.keyboard.press('Escape');await page.locator('[data-action=plan]').first().click();await page.locator('#map').waitFor();await page.locator('[data-map]').first().click();await page.keyboard.press('Escape');return [count,await page.locator('#map').isHidden()]",s)
    report['layers_and_map']=ui;assert ui[0]>=10 and ui[1]
    cuts=browser("const out=[];for(let j=0;j<3;j++){await page.locator('[data-action=measure]').click();await page.locator('#examples button').nth(j).click();await page.locator('#profile').waitFor();out.push(await page.locator('#sectionReading').innerText());await page.keyboard.press('Escape')}return out",s)
    report['section_peaks']=cuts
    tours=browser("const out=[];for(let i=0;i<8;i++){await page.locator('[data-action=walk]').click();await page.locator('#routeList button').nth(i).click();await page.locator('#rideHUD').waitFor();await page.waitForTimeout(395);await page.keyboard.press('Space');const range=page.locator('#ridePosition');out.push([await page.locator('#rideRoad').textContent(),Number(await range.inputValue())]);await page.locator('#rideFree').click();await page.locator('#pad').waitFor();await page.keyboard.press('Escape')}return out",s)
    report['routes']=tours;assert len(tours)==8
    small=browser("await page.setViewportSize({width:390,height:844});await page.locator('#brand').click();await page.locator('[data-action=walk]').click();await page.locator('#routeList button').nth(1).click();await page.locator('#routeHeight').click();await page.locator('#routeSpeed').click();await page.waitForTimeout(450);const b=await page.locator('#rideHUD').boundingBox();await page.keyboard.press('Escape');await page.locator('#query').fill('东九楼');await page.keyboard.press('Enter');await page.locator('#meshInfo summary').click();const a=await page.locator('#card').boundingBox();return {guided:b,card:a}",s)
    for box in small.values():assert 0<=box['x'] and box['x']+box['width']<=391
    report['narrow_390']=small
    studio=browser("""await page.locator('#singleView').click();
        const names=[];const title=page.locator('#singleTitle');
        await page.locator('#singleHUD').waitFor();names.push(await title.innerText());
        await page.locator('#singleSide').click();await page.locator('#singleTurn').click();
        await page.waitForTimeout(222);await page.locator('#singleBase').click();
        const deck=await page.locator('#singleBase').getAttribute('class');
        await page.locator('#query').fill('南一楼');await page.keyboard.press('Enter');
        await page.locator('#singlePlan').click();names.push(await title.innerText());
        const tools=await page.locator('.rail').boundingBox();
        const bar=await page.locator('.objectRow').boundingBox();
        const link=page.url().split('?')[1];
        await page.locator('#singleNext').click();names.push(await title.innerText());
        await page.locator('#singlePrevious').click();names.push(await title.innerText());
        const count=await page.locator('#singleIndex').innerText();
        await page.keyboard.press('Escape');await page.locator('#singleHUD').waitFor({state:'hidden'});
        return {names,tools,bar,link,count,deckOff:!(deck||'').includes('active'),restored:await page.locator('#cardName').innerText()}""",s)
    assert studio['names'][:2]==['东九楼','南一楼'] and studio['names'][2]!='南一楼' and studio['names'][3]==studio['restored']=='南一楼',studio
    assert studio['tools']['y']+studio['tools']['height']<140 and 0<=studio['bar']['x'] and studio['bar']['x']+studio['bar']['width']<=390
    assert studio['deckOff'] and studio['link'].startswith('building=w98869006') and studio['count'].endswith('638'),studio
    report['isolated_view']=studio
    report['console']=check(s);assert report['console']['errors']==0
    return report
def test_gallery(s,proof=False):
    report={}
    url=start('viewer/gallery.html',s)
    report['direct_file']=url.startswith('file:')
    for mode in ('plates','stations'):
        opts=['day','dusk'] if mode=='plates' else ['pano']
        for key in opts:
            count=36 if mode=='plates'else 18
            cmd="await page.locator('[data-mode="+mode+"]').click();"
            if key!='pano':cmd+="await page.locator('#"+key+"').click();"
            cmd+="const rows=page.locator('#entries button');const result=[];"
            cmd+="for(let i=0;i<await rows.count();i++){await rows.nth(i).click();"
            if key=='pano':cmd+="await page.locator('#room[aria-busy=false]').waitFor();"
            else:cmd+="await page.locator('#plate').evaluate(img=>img.decode());"
            cmd+="result.push(await page.locator('#title').innerText())}return result"
            r=browser(cmd,s)
            assert len(set(r))==count,(key,len(set(r)))
            report[key]=len(set(r));print(key,len(set(r)),flush=True)
    b=browser("await page.keyboard.press('h');const b=await page.locator('#media').boundingBox();await page.keyboard.press('h');return b",s)
    assert b['width']==1536 and b['height']==960
    report['immersive']=b
    if not proof:
        film=browser("await page.locator('[data-mode=chapters]').click();await page.locator('#entries button').nth(14).click();const video=page.locator('video');await video.evaluate(e=>e.play());await page.waitForTimeout(950);const state=await video.evaluate(e=>{e.pause();return [e.currentTime,e.duration,e.videoWidth,e.videoHeight,e.error===null]});return state",s)
        report['film']=film;assert film[0]>65 and film[1]>=97 and film[2:]==[1920,1080,True]
    report['mobile']=browser("await page.setViewportSize({width:390,height:844});await page.locator('[data-mode=plates]').click();await page.locator('#browse').click();await page.locator('#entries button').nth(7).click();await page.locator('#plate').evaluate(img=>img.decode());return [await page.locator('#title').textContent(),await page.locator('#locator').isVisible()]",s)
    report['console']=check(s);assert report['console']['errors']==0,report['console']
    return report
if __name__=='__main__':
    mode=sys.argv[1]
    if mode not in ('app','gallery'):raise SystemExit('app or gallery')
    s=sys.argv[2]
    r=test_app(s)if mode=='app'else test_gallery(s,'--proof'in sys.argv)
    (ROOT/'.work/checks'/('browser-'+mode+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    print('VISITOR PASS',mode,r['console'],flush=True)

"""Verify map selection, coordinates of a known on-screen test triangle, and comparison controls."""
from visitor_qa import ROOT,browser,start,check
from pathlib import Path
import sys,json,math
import pymupdf as fitz
def run(s):
    report={}
    url=start('viewer/overhead.html',s)
    report['direct_file']=url.startswith('file:')
    report['map']=browser("""await page.setViewportSize({width:1520,height:960});
     const out=[];for(const k of ['west','middle','east','hill','all']){
       await page.locator('[data-key='+k+']').click();await page.waitForTimeout(160);
       await page.locator('canvas[data-pending=\\'0\\']').waitFor();out.push(await page.locator('canvas').getAttribute('data-level'))}
     await page.locator('#query').fill('东九楼');await page.keyboard.press('Enter');
     await page.waitForTimeout(230);await page.locator('canvas[data-pending=\\'0\\']').waitFor();
     const sheet=await page.locator('#sheet').getAttribute('href');
     const data=await page.locator('#info').innerText();
     await page.locator('#ruler').click();
     for(const [x,y]of [[640,355],[965,355],[965,548]])await page.mouse.click(x,y);
     await page.locator('#loop').click();
     const a=await page.locator('#area').innerText(),b=await page.locator('#distance').innerText();
     await page.locator('#undo').click();const after=await page.locator('#area').innerText();
     await page.keyboard.press('Escape');
     await page.locator('#outline').click();await page.locator('#label').click();
     await page.setViewportSize({width:390,height:844});
     await page.locator('#query').fill('西十二楼');await page.keyboard.press('Enter');
     const box=await page.locator('#info').boundingBox();
     const narrow=await page.locator('#sheet').getAttribute('href');
     await page.keyboard.press('h');const hidden=await page.locator('#info').isHidden();
     await page.keyboard.press('h');return {out,sheet,data,a,b,after,box,narrow,hidden}""",s)
    m=report['map']
    assert m['hidden'] and m['sheet'].endswith('page=522') and m['narrow'].endswith('page=27') and '东九楼'in m['data']
    assert m['box']['x']>=0 and m['box']['x']+m['box']['width']<=390
    index=json.loads((ROOT/'viewer/ortho-data.js').read_text(encoding='utf8').split('=',1)[1].strip()[:-1])
    d=next(p['size'][1]for p in index if p['id']=='w1023544717')
    scale=(960-170)/(d*1.5)
    area=325*193/2/scale**2;perimeter=(325+193+math.hypot(325,193))/scale
    assert abs(float(m['a'].split()[1])-area)<.006 and abs(float(m['b'].split()[1])-perimeter)<.006
    assert m['after'].startswith('3 ')
    m['independent_area_m2']=round(area,5);m['independent_perimeter_m']=round(perimeter,5)
    report['map_console']=check(s)
    assert report['map_console']['errors']==0
    start('viewer/buildings.html',s)
    report['comparison']=browser("""await page.locator('canvas[data-projection=a]').waitFor();
     const directions={};for(const k of ['s','e','n','w','p','a']){
       await page.locator('[data-v='+k+']').click();await page.locator('canvas[data-projection='+k+']').waitFor();
       directions[k]=await page.locator('canvas').getAttribute('data-pixels-per-meter')}
     await page.locator('#q').fill('zuiwanting');await page.locator('article[data-id=w103495743] button').click();
     const rows=await page.locator('.unit').count();
     await page.locator('#q').fill('');await page.locator('#zone').selectOption('韵苑');
     const z=await page.locator('#total').innerText();await page.locator('#type').selectOption('学生宿舍');
     const t=await page.locator('#total').innerText();
     await page.locator('#sorting').selectOption('x');await page.locator('#reset').click();
     await page.locator('[data-v=s]').click();await page.locator('#paper[data-projection=s]').waitFor();
     await page.pdf({path:'.work/pdfs/webprint.pdf',printBackground:true,preferCSSPageSize:true});
     await page.setViewportSize({width:390,height:844});const bar=await page.locator('#views').boundingBox();
     const link=await page.locator('.unit h3 a').nth(1).getAttribute('href');
     return {directions,rows,z,t,link,bar}""",s)
    t=report['comparison'];d=t['directions']
    assert d['s']==d['n'] and d['w']==d['e'] and t['rows']==4
    assert t['z']=='46 / 638' and t['t']=='27 / 638' and t['link'].endswith('w98869006')
    assert t['bar']['x']>=0 and t['bar']['x']+t['bar']['width']<=390
    pdf=fitz.open(ROOT/'.work/pdfs/webprint.pdf')
    assert len(pdf)==1 and '南一楼' in pdf[0].get_text()
    report['print_sheet_pages']=len(pdf)
    report['compare_console']=check(s)
    assert report['compare_console']['errors']==0
    report['valid']=True
    (ROOT/'.work/checks/browser-map.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('Map and six-view comparison PASS',flush=True)
if __name__=='__main__':run(sys.argv[1])

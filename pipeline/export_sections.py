"""Write the three editable, sampled mesh sections using the same viewer UI as the user."""
from dusk_export import cli,ROOT
import argparse
s='survey'
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=18137)
a=p.parse_args()
cli(['open',f'http://127.0.0.1:{a.port}/','--config=.work/pw.json'],s)
try:
    job="""async page => {
    await page.locator('body[data-ready=true]').waitFor({timeout:58000});
    await page.locator('#loading').waitFor({state:'hidden'});
    await page.emulateMedia({reducedMotion:'reduce'});
    for(let i=0;i<3;i++){
      await page.locator('[data-action=measure]').click();
      await page.locator('#examples button').nth(i).click();
      await page.locator('#sectionBox').waitFor();
      const [d]=await Promise.all([page.waitForEvent('download'),page.locator('#saveProfile').click()]);
      await d.saveAs('models/survey/profile-'+(i+1)+'.csv');
      await page.keyboard.press('Escape');
    }return 'exported'
    }"""
    reply=cli(['run-code',' '.join(job.splitlines())],s);assert 'exported'in reply
    for i in range(1,4):
        assert len((ROOT/'models/survey'/f'profile-{i}.csv').read_text(encoding='utf-8-sig').splitlines())==1538
    print('Three profiles written.')
finally:cli(['close'],s)

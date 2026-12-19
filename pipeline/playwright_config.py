"""Make the project's local Chromium CLI configuration after installing Playwright."""
from pathlib import Path
import subprocess,json,os,sys
root=Path(__file__).resolve().parents[1]
folder=root/'.work'
browser=Path(subprocess.check_output(['node','-p',"require('./.work/node_modules/playwright').chromium.executablePath()"],cwd=root,encoding='utf8').strip())
if not browser.is_file():raise RuntimeError(f'Install the local Playwright Chromium package first. Missing {browser}')
cfg={'browser':{'browserName':'chromium','launchOptions':{'executablePath':str(browser),'headless':True,
        'args':['--enable-webgl','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling',
        '--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']},
        'contextOptions':{'viewport':{'width':1600,'height':1000},'deviceScaleFactor':1,'locale':'zh-CN'}},
        'outputDir':'screenshots'}
(folder/'pw.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf8')
print('Local Chromium',browser)

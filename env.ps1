$root = $PSScriptRoot
$scratch = Join-Path $root '.work'
foreach ($sub in @('tmp','cache','home','pylib','browsers','home/AppData/Local','home/AppData/Roaming','checks','pdfs')) {
    $dirPath = Join-Path $scratch $sub
    if (-not (Test-Path -LiteralPath $dirPath)) { New-Item -ItemType Directory -Path $dirPath -Force | Out-Null }
}
$env:TEMP = $env:TMP = $env:TMPDIR = Join-Path $scratch 'tmp'
$env:PYTHONPATH = Join-Path $scratch 'pylib'
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PIP_CACHE_DIR = Join-Path $scratch 'cache/pip'
$env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
$env:npm_config_cache = Join-Path $scratch 'cache/npm'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $scratch 'browsers'
$env:PLAYWRIGHT_CLI_HOME = Join-Path $scratch 'home'
$env:HOME = $env:USERPROFILE = Join-Path $scratch 'home'
$env:APPDATA = Join-Path $scratch 'home/AppData/Roaming'
$env:LOCALAPPDATA = Join-Path $scratch 'home/AppData/Local'
$env:XDG_CACHE_HOME = Join-Path $scratch 'cache'
$env:MPLCONFIGDIR = Join-Path $scratch 'cache/mpl'
$env:BLENDER_USER_RESOURCES = Join-Path $scratch 'blender-profile'
$env:BLENDER_USER_CONFIG = Join-Path $scratch 'blender-profile/config'
$env:BLENDER_USER_SCRIPTS = Join-Path $scratch 'blender-profile/scripts'
$env:BLENDER_USER_DATAFILES = Join-Path $scratch 'blender-profile/data'
$env:BLENDER_USER_EXTENSIONS = Join-Path $scratch 'blender-profile/extensions'
$env:BLENDER_USER_CACHE = Join-Path $scratch 'cache/blender'
$env:CUDA_CACHE_PATH = Join-Path $scratch 'cache/cuda'
$env:OPENBLAS_NUM_THREADS = '4'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

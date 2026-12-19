"""Collect individually designed landmark shells, grouped by object for editing."""
from west import *
from wutong import wutong
from teaching import east9,west12
from modern import cs,optics,engineering,east17,pulsed,gravity,eastcomplex,market_deck,eastgate
from venues import arena,arenabase,pool,eastgym,bleachers
from pavilions import pagoda,waterside
MAPPING={'libcore':library,'libold':library,'libnew':library,'history':museum,'historyAnnex':museum,
    'wutong':wutong,'yifu':yifu,'management':management,'activity':activity,'canteen':canteen,
    'zigong':zi_space,'south4':south_four,'east9':east9,'west12':west12,'cs':cs,'optics':optics,
    'pulsed':pulsed,'gravity':gravity,'east17':east17,'eastComplex':eastcomplex,'engineering':engineering,
    'arena':arena,'arenabase':arenabase,'pool':pool,'eastgym':eastgym,'bleachers':bleachers,
    'pagoda':pagoda,'waterside':waterside,'deck':market_deck,'eastgate':eastgate}
def build(g,functions=MAPPING,outfile='landmarks'):
    gl=BinaryGLTF('Hongshan · landmark architecture')
    keep=[]
    for k,b in g.c.specs.items():
        if b.custom not in functions:continue
        f,b,m=building_mesh(g,k)
        functions[b.custom](m,b,f,g)
        if not m.tris:raise ValueError('empty geometry '+k)
        print(k,b.name,m.tris,flush=True)
        gl.mesh(m)
        keep.append(k)
    gl.write(OUT/(outfile+'.glb'))
    return keep
if __name__=='__main__':build(ground())

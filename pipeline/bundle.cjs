const es = require('../.work/node_modules/esbuild'),path=require('path'),fs=require('fs')
const src=process.argv[2]||'viewer/src/main.js', dest=process.argv[3]||'viewer/vendor/campus.js';
es.buildSync({entryPoints:[src],outfile:dest,bundle:true,minify:true,legalComments:'eof',format:'iife',target:'es2022',nodePaths:[path.resolve('.work/node_modules')],logLevel:'info'});
fs.copyFileSync('.work/node_modules/three/LICENSE','viewer/vendor/THREE-LICENSE.txt');

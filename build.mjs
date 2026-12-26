// Сборка игры: src/ -> game/. Запуск: npm install && npm run build
import {build} from 'esbuild';
import {createHash} from 'node:crypto';
import {gzipSync} from 'node:zlib';
import {readFileSync,writeFileSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
const V='game/';
await build({entryPoints:['src/js/game.js'],bundle:true,minify:true,format:'esm',target:'es2022',legalComments:'none',outfile:V+'js/ayaz.js'});
// у каждого файла адрес с отпечатком содержимого: браузер хранит файл год, меняется файл, меняется адрес
const VH={},walk=d=>{for(const e of readdirSync(V+d,{withFileTypes:true})){const k=d+e.name;if(e.isDirectory())walk(k+'/');else if(k!=='index.html'&&k!=='vercel.json'&&!k.startsWith('api/')){const b=readFileSync(V+k);VH[k]=[createHash('sha1').update(b).digest('hex').slice(0,8),/\.(json|js)$/.test(k)?gzipSync(b,{level:6}).length:b.length]}}};walk('');
const keys=Object.keys(VH).sort(),u=p=>p+'?v='+VH[p][0],TV=createHash('sha1').update(keys.filter(k=>k.startsWith('w/t/')).map(k=>VH[k][0]).join('')).digest('hex').slice(0,8);
const list=JSON.stringify(Object.fromEntries(keys.filter(k=>!/^(js|app|w\/t)\//.test(k)).map(k=>[k,VH[k]])));
let h=readFileSync('src/index.html','utf8');
h=h.replace(/<script type="importmap">.*?<\/script>\n/s,'').replace('url(w/menu.webp)',()=>`url(${u('w/menu.webp')})`).replace('<script type="module" src="./js/game.js"></script>','');
if(!h.includes('<!--VH-->'))throw new Error('В src/index.html нет метки <!--VH-->');
h=h.replace('<!--VH-->',()=>`<link rel="preload" as="image" href="${u('w/menu.webp')}" fetchpriority="high"><script type="module" src="${u('js/ayaz.js')}"></script>\n<script>window.VH=${list};window.AU=p=>VH[p]?p+"?v="+VH[p][0]:p.startsWith("w/t/")?p+"?v=${TV}":p;window.PRE={};{const low=matchMedia("(pointer:coarse)").matches&&Math.min(screen.width,screen.height)<900||/[?&]low/.test(location.search);for(const p of["w/a.bin","w/level.json","w/r/guns.bin"]){const q=PRE[p]=fetch(AU(p),{priority:"low"});q.catch(()=>{})}}</script>`);
writeFileSync(V+'index.html',h);
console.log('Готово. Дальше: npm start');

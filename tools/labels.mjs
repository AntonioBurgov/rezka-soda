// Етикетите за 3D кена: node tools/labels.mjs -> labels/<вкус>.png
import {join} from 'node:path';import {pathToFileURL,fileURLToPath} from 'node:url';import {chrome,wait} from './chrome.mjs';import {FL} from '../js/data.js';
const R=join(fileURLToPath(import.meta.url),'../..'),b=await chrome(),g=await b.newPage();await g.setViewport({width:2600,height:1260,deviceScaleFactor:2});await g.goto(pathToFileURL(R+'/tools/label.html').href);
for(const f of FL){await g.evaluate(async d=>{draw(d);await document.fonts.ready},{n:f.n,...f.label});await wait(400);await g.screenshot({path:`${R}/labels/${f.id}.png`})}
await b.close();

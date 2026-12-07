// node capturer.mjs <port> <sortie.png> <requête de vue.html>…  (plusieurs paires sortie/requête)
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
const puppeteer = createRequire(process.env.VUE3D_IGN ? resolve(process.env.VUE3D_IGN, 'package.json') : new URL('../../../vue-3d-ign/package.json', import.meta.url))('puppeteer-core');
const [port, ...paires] = process.argv.slice(2);
const b = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--use-angle=metal', '--enable-gpu']});
for (let i = 0; i < paires.length; i += 2) {
  const p = await b.newPage(); await p.setViewport({width: 1200, height: 800});
  p.on('pageerror', e => console.error('erreur', e.message));
  await p.goto(`http://127.0.0.1:${port}/scripts/rendu/vue.html?${paires[i+1]}`);
  await p.waitForFunction('window.PRET === true', {timeout: 120000});
  await (await p.$('canvas')).screenshot({path: paires[i]});
  await p.close(); console.log(paires[i]);
}
await b.close();

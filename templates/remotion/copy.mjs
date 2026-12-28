// node copy.mjs ../../ads/my-ad/out     puts that ad's timeline.json and base.mp4, and the fonts, into public/
import {copyFileSync, existsSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';

const folder = process.argv[2];
if (!folder || !existsSync(join(folder, 'timeline.json'))) {
  console.error('Usage: node copy.mjs ../../ads/my-ad/out   (the folder with timeline.json and base.mp4)');
  process.exit(1);
}
mkdirSync('public', {recursive: true});
for (const file of ['timeline.json', 'base.mp4']) copyFileSync(join(folder, file), join('public', file));
for (const file of ['Poppins-SemiBold.ttf', 'Poppins-ExtraBold.ttf']) copyFileSync(join('..', '..', 'fonts', file), join('public', file));
console.log('Ready. npm start shows it, npm run render writes out.mp4');

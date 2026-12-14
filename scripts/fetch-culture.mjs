// Optional: cache the four externally hosted images locally, then rebuild.
// No credentials needed. Does not modify source until a valid image is downloaded.
import {readFile,writeFile,mkdir} from 'node:fs/promises';
const source='src/culture.ts';let content=await readFile(source,'utf8'); 
// Read each object separately so the ID cannot accidentally match a preceding local item.
const items=JSON.parse(content.slice(content.indexOf('= [')+2,content.lastIndexOf(';')));
await mkdir('public/assets/culture',{recursive:true});let failed=0;
for(const item of items){if(!item.url.startsWith('https://'))continue;try{const response=await fetch(item.url,{headers:{'User-Agent':'HimantaCV/8.0 (personal portfolio image cache; https://himanta.cv)'},signal:AbortSignal.timeout(25000)});if(!response.ok)throw Error(`HTTP ${response.status}`);const data=Buffer.from(await response.arrayBuffer());const type=response.headers.get('content-type')||'';if(data.length<1000||data.length>15000000||!type.startsWith('image/'))throw Error('Not a valid image response');const extension=type.includes('webp')?'webp':type.includes('png')?'png':type.includes('jpeg')?'jpg':null;if(!extension)throw Error(`Unsupported format ${type}`);const path=`/assets/culture/${item.id}.${extension}`;await writeFile('public'+path,data);content=content.replace(JSON.stringify(item.url),JSON.stringify(path));await writeFile(source,content);console.log('Saved',item.id);}catch(e){failed++;console.error(item.id,e.message,'— retaining original source URL');}}
if(failed){process.exitCode=1;console.error('Some sources failed. Their verified URLs remain in the site.');}

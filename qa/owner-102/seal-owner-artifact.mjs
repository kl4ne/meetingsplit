import { constants, createCipheriv, publicEncrypt, randomBytes } from 'node:crypto';
import { createReadStream, createWriteStream } from 'node:fs';
import { readFile, appendFile } from 'node:fs/promises';
import { pipeline } from 'node:stream/promises';

const [publicKeyPath,input,output]=process.argv.slice(2);
if (!publicKeyPath || !input || !output || input===output) throw Error('Expected public key, input ZIP and new sealed output.');
const publicKey=await readFile(publicKeyPath);
const key=randomBytes(32);
const iv=randomBytes(12);
const wrapped=publicEncrypt({key:publicKey,oaepHash:'sha256',padding:constants.RSA_PKCS1_OAEP_PADDING},key);
const size=Buffer.alloc(2);
size.writeUInt16BE(wrapped.length);
const header=Buffer.concat([Buffer.from('MS101QA1'),size,iv,wrapped]);
const cipher=createCipheriv('aes-256-gcm',key,iv);
cipher.setAAD(header);
await pipeline((async function*(){yield header;yield* createReadStream(input).pipe(cipher);})(),createWriteStream(output,{flags:'wx'}));
await appendFile(output,cipher.getAuthTag());
console.log('Owner package sealed with authenticated encryption.');

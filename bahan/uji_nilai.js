// Setiap jawaban resmi dan contoh jawaban santai harus dinilai "tepat", dan jawaban asal tidak boleh lolos.
const N=require("./tampilan/nilai.js"),fs=require("fs"),d=__dirname+"/praktik/";let n=0,buruk=[];
for(const f of fs.readdirSync(d))for(const m of fs.readFileSync(d+f,"utf8").matchAll(/^\?\? (.+)\n=> (.+)\n=! (.+)\n=\? (.+)$/gm)){n++;const s=m[3].match(/^\[(\w+)\] /),R={sikap:s?s[1]:"",poin:m[3].slice(s?s[0].length:0).split(" ;; ").map(p=>{const i=p.indexOf(" | ");return[p.slice(0,i),p.slice(i+3)]})};
 const k=N(m[2].replace(/<[^>]+>|\*\*|`|\$/g,"").replace(/\{,\}/g,","),R),c=N(m[4],R);if(k.hasil!=="tepat")buruk.push([f,"KUNCI",m[1].slice(0,60),k]);if(c.hasil!=="tepat")buruk.push([f,"CONTOH",m[4],c]);
 for(const x of ["ga tau","setuju dong","hmm bingung","entah ya","mungkin 5"]){const h=N(x,R);if(h.hasil==="tepat")buruk.push([f,"SALAH LOLOS",x,m[1].slice(0,60)])}}
console.log(n,"pertanyaan");buruk.forEach(b=>console.log(JSON.stringify(b)));
if(!n||buruk.length)process.exit(1);

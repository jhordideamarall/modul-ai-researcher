// ---- Menilai jawaban tertulis dari poin yang disebut, tanpa bertanya balik ke pembaca.
const NILAI=(()=>{
  const TOLAK=/\b(tidak|nggak|enggak|ngga|gak|ga|tak|belum|jangan|bukan|kurang|no)\b/,SETUJU=/\b(setuju|iya|boleh|pasti|benar|betul|bener|bisa|yes|sepakat|cukup|aman|sudah)\b/;
  const angka=t=>{const H=[];for(const [m] of t.matchAll(/-?\d[\d.,]*/g)){const s=m.replace(/[.,]+$/,""),i=Math.max(s.lastIndexOf("."),s.lastIndexOf(","));H.push(+s.replace(/[.,]/g,""));if(i>0)H.push(+(s.slice(0,i).replace(/[.,]/g,"")+"."+s.slice(i+1)))}return H};
  const kena=(pola,t,N)=>pola.includes("#")?pola.split("|").some(p=>p[0]==="#"?N.some(n=>Math.abs(n-+p.slice(1))<=Math.abs(+p.slice(1))*(Number.isInteger(+p.slice(1))?.005:.03)):new RegExp(p).test(t)):new RegExp(pola).test(t);
  return(jawab,{sikap,poin})=>{const t=jawab.toLowerCase().replace(/−/g,"-").replace(/\s+/g," "),N=angka(t),a=t.search(TOLAK),b=t.search(SETUJU),arah=a<0&&b<0?"":b<0||a>=0&&a<b?"tidak":"ya";
    const ada=poin.filter(([,p])=>kena(p,t,N)).map(p=>p[0]),kurang=poin.map(p=>p[0]).filter(p=>!ada.includes(p)),salah=!!sikap&&!!arah&&arah!==sikap;
    return{hasil:salah||(!ada.length&&!(sikap&&arah===sikap))?"belum":kurang.length?"hampir":"tepat",salah,ada,kurang}}
})();
if(typeof module!=="undefined")module.exports=NILAI;

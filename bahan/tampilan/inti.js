const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)];
const TENANG=matchMedia("(prefers-reduced-motion:reduce)").matches;
const tidur=ms=>new Promise(r=>setTimeout(r,TENANG?0:ms));
const keluar=t=>t>=1?1:1-2**(-10*t);
const gerak=(ms,f)=>new Promise(r=>{if(TENANG){f(1);return r()}const a=performance.now(),k=n=>{const t=Math.min(1,(n-a)/ms);f(keluar(t),t);t<1?requestAnimationFrame(k):r()};requestAnimationFrame(k)});
const acak=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const aman=s=>String(s).replace(/[&<>"']/g,c=>`&#${c.charCodeAt(0)};`);
const kelihatan=(el,f)=>{const o=new IntersectionObserver(e=>{if(e.some(x=>x.isIntersecting)){o.disconnect();f()}},{threshold:.35});o.observe(el)};
const warna=n=>{const e=document.createElement("i");e.style.color=`var(${n})`;document.body.append(e);const c=getComputedStyle(e).color;e.remove();return c};
const BIRU="#2546e0",OREN="#f2681b";
const MAIN={},siap=new WeakSet();
let ingat={bab:{},skor:{},beres:{},tulis:{}};try{ingat={...ingat,...JSON.parse(localStorage.getItem("mesin-belajar-2")||"{}")}}catch{}
const simpan=b=>{ingat={...ingat,...b};try{localStorage.setItem("mesin-belajar-2",JSON.stringify(ingat))}catch{}};
const skor=(k,v)=>simpan({skor:{...ingat.skor,[k]:v}});

// ---- Satu langkah = satu layar. Kiri teks, kanan panggung. "Lanjut" terkunci sampai langkahnya dikerjakan.
const bab=$$(".bab"),urut=bab.map(b=>b.id.slice(4)),sampul=$("#sampul"),atas=$("#atas"),peta=$("#peta-bab"),kaki=$("#kaki"),bLanjut=$("#lanjut"),bMundur=$("#mundur"),bLewati=$("#lewati"),perlu=$("#perlu"),ruas=$("#rel");
const LEBAR=matchMedia("(min-width:900px)");let di={b:-1,i:0,h:0,H:[]},jamLewati=0;
const L=b=>$$(".layar",b),nama_=j=>urut[j],status=(k,i)=>(ingat.beres[k]||{})[i];
const pasang=e=>$$("[data-main]",e).forEach(m=>{if(!siap.has(m)){siap.add(m);MAIN[m.dataset.main](m)}});
const tandai=(k,i,v)=>simpan({beres:{...ingat.beres,[k]:{...ingat.beres[k],[i]:v}}});
function selesai(m){const l=m.closest(".layar"),b=l?.closest(".bab");if(!b||!l.dataset.perlu)return;const k=b.id.slice(4),i=L(b).indexOf(l);if(status(k,i)===1)return;tandai(k,i,1);if(bab[di.b]===b&&di.i===i){tombol();bLanjut.animate?.([{transform:"scale(.94)"},{transform:"scale(1)"}],{duration:TENANG?0:420,easing:"cubic-bezier(.16,1,.3,1)"})}daftar()}
// teks yang lebih tinggi dari layar dibagi menjadi beberapa halaman, bukan di-scroll
function bagi(l){const t=$(".teks",l),C=[...t.children].filter(c=>c.tagName!=="SCRIPT");C.forEach(c=>c.hidden=false);t.classList.remove("panjang");if(!LEBAR.matches)return[C];
  t.classList.add("ukur");const g=getComputedStyle(t),T=t.clientHeight-parseFloat(g.paddingTop)-parseFloat(g.paddingBottom),y=C.map(c=>[c.offsetTop,c.offsetTop+c.offsetHeight]);t.classList.remove("ukur");
  const H=[];let k=[],a=0;C.forEach((c,i)=>{if(k.length&&y[i][1]-a>T){const s=[];while(k.length>1&&k.at(-1).matches("h2,h3,.gampang,.kepala-bab"))s.unshift(k.pop());H.push(k);k=s;a=y[C.indexOf(s[0]||c)][0]}else if(!k.length)a=y[i][0];k.push(c)});H.push(k);return H}
function pas(l){$$(".rumus",l).forEach(r=>{r.style.fontSize="";const m=$("math",r);if(!m||r.scrollWidth<=r.clientWidth+1)return;r.style.fontSize=parseFloat(getComputedStyle(r).fontSize)*Math.max(.5,r.clientWidth/r.scrollWidth*.97)+"px"});const p=$(".panggung",l),x=p?.firstElementChild;if(!x)return;x.style.transform="";p.classList.remove("gulir-y");if(!LEBAR.matches)return;const g=getComputedStyle(p),r=(p.clientHeight-parseFloat(g.paddingTop)-parseFloat(g.paddingBottom))/x.offsetHeight;if(r<.995){if(r>=.72)x.style.transform=`scale(${r})`;else p.classList.add("gulir-y")}}
const amat=new ResizeObserver(v=>v.forEach(e=>{const l=e.target.closest(".layar");if(l&&!l.hidden)pas(l)}));
function tombol(){const b=bab[di.b],S=L(b),l=S[di.i],k=nama_(di.b),st=status(k,di.i),kunci=!!l.dataset.perlu&&!st&&di.h===di.H.length-1,ujung=di.h===di.H.length-1&&di.i===S.length-1,brk=bab[di.b+1];
  bLanjut.disabled=kunci;bLanjut.textContent=!ujung?"Lanjut":!brk?"Kembali ke depan":brk.dataset.bagian!==b.dataset.bagian&&b.dataset.bagian==="cerita"?"Masuk ke praktik":"Bab berikutnya";perlu.textContent=kunci?l.dataset.perlu:st===1&&l.dataset.perlu?"Selesai.":st===2?"Dilewati. Kamu bisa mengerjakannya kapan saja.":ujung&&brk?brk.dataset.judul:"";perlu.classList.toggle("ok",st===1);
  clearTimeout(jamLewati);bLewati.hidden=true;if(kunci){if(l.dataset.nanti)bLewati.hidden=false;else jamLewati=setTimeout(()=>bLewati.hidden=false,40000)}bLewati.textContent=l.dataset.nanti?"Kerjakan nanti":"Aku buntu, lewati";
  bMundur.disabled=di.b===0&&di.i===0&&di.h===0;ruas.innerHTML=S.map((x,i)=>`<i class="${i<di.i?"lalu":i===di.i?"kini":""}${status(k,i)===2?" lewat":""}"></i>`).join("");$("#judul-bab").textContent=b.dataset.label===b.dataset.judul?b.dataset.judul:`${b.dataset.label}: ${b.dataset.judul}`}
function tampil(h=0){const b=bab[di.b],S=L(b),l=S[di.i];S.forEach(x=>x.hidden=x!==l);const cv=$("canvas.seni",b),seni=!$(".panggung",l);cv.classList.toggle("ada",seni);b.classList.toggle("bergambar",seni);pasang(l);if(nama_(di.b)==="jalan"&&$("[data-main=rekap]",l))MAIN.rekap($("[data-main=rekap]",l));if(seni)SENI.pasang(cv);
  di.H=bagi(l);di.h=h<0?di.H.length-1:Math.min(h,di.H.length-1);halaman();const x=$(".panggung",l)?.firstElementChild;if(x){pas(l);amat.observe(x)}
  const k=nama_(di.b);if((ingat.bab[k]||0)<di.i+1)simpan({bab:{...ingat.bab,[k]:di.i+1}});daftar();if(!LEBAR.matches)scrollTo({top:0,behavior:"instant"})}
function halaman(){const l=L(bab[di.b])[di.i],t=$(".teks",l);di.H.forEach((g,i)=>g.forEach(c=>c.hidden=i!==di.h));di.H[di.h].forEach((c,j)=>{c.style.setProperty("--i",j);c.style.animation="none";c.offsetWidth;c.style.animation=""});t.classList.toggle("panjang",LEBAR.matches&&t.scrollHeight>t.clientHeight+2);tombol()}
const alamat=()=>history.replaceState(null,"",`#${nama_(di.b)}${di.i?"/"+(di.i+1):""}`);
function maju(){if(bLanjut.disabled||di.b<0)return;const S=L(bab[di.b]);if(di.h<di.H.length-1){di.h++;return halaman()}if(di.i<S.length-1){di.i++;alamat();return tampil()}location.hash=di.b+1<bab.length?nama_(di.b+1)+"/1":"awal"}
function mundur(){if(di.b<0)return;if(di.h>0){di.h--;return halaman()}if(di.i>0){di.i--;alamat();return tampil(-1)}if(di.b>0)location.hash=nama_(di.b-1)+"/"+L(bab[di.b-1]).length}
function daftar(){$$("#peta-bab [data-k]").forEach(a=>{const k=a.dataset.k,S=L($("#bab-"+k)),g=S.map((l,i)=>[l,i]).filter(([l])=>l.dataset.perlu),n=g.filter(([,i])=>status(k,i)===1).length,habis=(ingat.bab[k]||0)>=S.length;a.classList.toggle("sudah",habis&&n===g.length);$("small",a).textContent=!ingat.bab[k]?"":habis&&n===g.length?"Selesai":g.length?`${n} dari ${g.length} tugas`:"Sedang dibaca"})}
function rute(){const[k,n]=location.hash.slice(1).split("/"),j=urut.indexOf(k);tutupPeta();sampul.hidden=j>=0;kaki.hidden=atas.hidden=j<0;bab.forEach((b,q)=>b.classList.toggle("aktif",q===j));document.body.dataset.bab=j<0?"":k;if(j<0){di.b=-1;SENI.pasang($("canvas",sampul));daftar();return}
  const N=L(bab[j]).length,lama=ingat.bab[k]||1;di={b:j,i:Math.max(0,Math.min(N-1,(n?+n:lama>=N?1:lama)-1||0)),h:0,H:[]};alamat();tampil()}
function tutupPeta(){peta.classList.remove("buka");$("#t-peta").setAttribute("aria-expanded","false");$("#t-peta").textContent="Daftar bab"}
$("#t-peta").onclick=()=>{const b=peta.classList.toggle("buka");$("#t-peta").setAttribute("aria-expanded",b);$("#t-peta").textContent=b?"Tutup":"Daftar bab"};
bLanjut.onclick=maju;bMundur.onclick=mundur;bLewati.onclick=()=>{tandai(nama_(di.b),di.i,2);tombol();maju()};
addEventListener("keydown",e=>{if(e.key==="Escape")return tutupPeta();if(peta.classList.contains("buka")||di.b<0||e.metaKey||e.ctrlKey||e.altKey||e.target.closest?.("input,textarea,.panggung"))return;if(e.key==="ArrowRight")maju();if(e.key==="ArrowLeft")mundur()});
addEventListener("hashchange",rute);let jamUkur=0,lebarLama=innerWidth;addEventListener("resize",()=>{if(!LEBAR.matches&&innerWidth===lebarLama)return;lebarLama=innerWidth;clearTimeout(jamUkur);jamUkur=setTimeout(()=>di.b>=0&&tampil(di.h),140)});document.fonts?.ready.then(()=>di.b>=0&&tampil(di.h));

// ---- Bab 1: memilah chat dengan tangan
MAIN.sortir=m=>{
  const S=[5,24,18,26,12,38,2,46].map(i=>DATA.uji[i]);let i=0,benar=0,mulai=0,sibuk=false;
  m.innerHTML=`<div class="tumpuk"></div><div class="dua"><button class="t b" data-j="1">Pesanan</button><button class="t o" data-j="0">Bukan pesanan</button></div><p class="info" aria-live="polite">Chat 1 dari ${S.length}. Tekan tombol, atau geser kartunya ke kiri dan kanan.</p>`;
  const T=$(".tumpuk",m),info=$(".info",m);
  function kartu(){T.innerHTML="";if(i>=S.length)return;for(let k=Math.min(2,S.length-i-1);k>=0;k--){const c=document.createElement("div");c.className="chat";c.textContent=S[i+k][0];c.style.transform=`translateY(${k*12}px) scale(${1-k*.05})`;if(k){c.style.opacity=.55;c.setAttribute("aria-hidden","true")}T.append(c);if(!k)seret(c)}}
  function seret(c){let x0=null;c.onpointerdown=e=>{x0=e.clientX;c.setPointerCapture(e.pointerId);c.style.transition="none"};c.onpointermove=e=>{if(x0===null)return;const d=e.clientX-x0;c.style.transform=`translateX(${d}px) rotate(${d/18}deg)`;c.style.boxShadow=`0 0 0 3px ${d<0?BIRU:OREN}`};
    c.onpointerup=c.onpointercancel=e=>{if(x0===null)return;const d=e.clientX-x0;x0=null;c.style.transition="";c.style.boxShadow="";if(Math.abs(d)>70&&e.type==="pointerup")jawab(d<0?1:0);else c.style.transform=""}}
  async function jawab(j){if(sibuk||i>=S.length)return;sibuk=true;mulai||=performance.now();const ok=j===S[i][1];benar+=ok;const c=T.lastElementChild;c.style.boxShadow=`0 0 0 4px ${ok?(j?BIRU:OREN):"#d3203f"}`;await tidur(ok?130:480);
    c.style.transform=`translate(${j?-130:130}%,${ok?40:110}px) rotate(${j?-16:16}deg)`;c.style.opacity=0;info.textContent=ok?"Betul!":`Ups. Itu ${S[i][1]?"pesanan":"bukan pesanan"}.`;await tidur(330);i++;kartu();sibuk=false;
    if(i>=S.length){const d=(performance.now()-mulai)/1000,n=Math.max(1,Math.round(d/S.length*187/60));skor("sortir",`${benar} dari ${S.length}`);$(".dua",m).hidden=true;selesai(m);
      T.innerHTML=`<div class="angka" style="width:100%"><div><b>${benar} dari ${S.length}</b>jawabanmu benar</div><div><b>${Math.round(d)} detik</b>untuk 8 chat</div><div><b>± ${n} menit</b>untuk 187 chat, setiap malam</div></div>`;info.textContent=benar===S.length?"Sempurna. Bu Ratna senyum lebar.":"Lumayan! Beberapa chat memang menjebak."}}
  $$(".dua button",m).forEach(b=>b.onclick=()=>jawab(+b.dataset.j));kartu();
};
// ---- Bab 2: mesin aturan
MAIN.aturan=m=>{
  const K=["mau","pesen","ambil","aku","kirim","kotak","satu","buat","biji","tf","ya","bu","berapa","besok","deh","jadi"],P=new Set(),kt=DATA.uji.map(u=>u[0].toLowerCase().split(/[^a-z0-9-]+/)),r=acak(3),U=DATA.uji.map((_,i)=>i).sort(()=>r()-.5);
  m.innerHTML=`<div class="baris">${K.map(k=>`<button class="chip" aria-pressed="false">${k}</button>`).join("")}</div><div class="ubin">${U.map(i=>`<button data-i="${i}" style="--w:${DATA.uji[i][1]?BIRU:OREN}" aria-label="${DATA.uji[i][1]?"pesanan":"bukan pesanan"}: ${aman(DATA.uji[i][0])}"></button>`).join("")}</div>
  <p class="catatan" style="margin:12px 0 0">Bingkai biru: pesanan. Bingkai oranye: bukan. Kotak terisi berarti ditandai mesin. Ketuk kotak untuk membaca chatnya.</p><div class="angka"><div><b class="a"></b>pesanan tertangkap</div><div><b class="b"></b>salah tandai</div><div><b class="c"></b>benar (accuracy)</div></div><p class="info" aria-live="polite"></p>`;
  const info=$(".info",m);let top=0;
  function hitung(){let a=0,b=0;$$(".ubin button",m).forEach((u,n)=>{const i=+u.dataset.i,k=kt[i].some(w=>P.has(w));u.style.setProperty("transition-delay",n*6+"ms");u.classList.toggle("kena",k);if(k)DATA.uji[i][1]?a++:b++});const c=a+36-b;
    $(".a",m).textContent=`${a} dari 24`;$(".b",m).textContent=`${b} dari 36`;$(".c",m).textContent=`${c} dari 60`;if(P.size&&c>36)selesai(m);if(P.size&&c>top){top=c;skor("aturan",`${top} dari 60`)}
    info.textContent=!P.size?"Belum ada kata kunci. Sekarang nilaimu sama dengan baseline: 36 dari 60.":c<36?`Di bawah baseline (36). Coba lepas satu kata.`:c===36?`Sama dengan baseline (36). Belum berguna.`:c<42?`Di atas baseline! Skor terbaikmu ${top}. Coba kejar 42.`:`Hebat, ${c}! Skor terbaikmu ${top}. Dapat 60 hampir mustahil dengan cara ini.`}
  $$(".chip",m).forEach(b=>b.onclick=()=>{const k=b.textContent;P.has(k)?P.delete(k):P.add(k);b.setAttribute("aria-pressed",P.has(k));hitung()});
  $$(".ubin button",m).forEach(u=>u.onclick=()=>{const[t,y]=DATA.uji[u.dataset.i];info.textContent=`"${t}" (${y?"pesanan":"bukan pesanan"})`});hitung();
};
// ---- papan titik dengan tali yang bisa digeser
const sisi=(g,x,y)=>(g[2]-g[0])*(y-g[1])-(g[3]-g[1])*(x-g[0]);
function papan(m,P,awal,saat){
  m.innerHTML=`<svg viewBox="0 0 640 400" role="img" aria-label="Titik biru dan oranye dengan garis pemisah"><g class="ti">${P.map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r="11" fill="${p[2]?BIRU:OREN}" stroke="#d3203f" stroke-width="0" style="transition:stroke-width .3s"/>`).join("")}</g><line class="tali" stroke="var(--ink)" stroke-width="5" stroke-linecap="round"/><g class="pg"></g></svg><p class="info" aria-live="polite"></p>`;
  const svg=$("svg",m);let g=[...awal];
  function gambar(){const[a,b,c,d]=g,l=Math.hypot(c-a,d-b)||1,u=(c-a)/l*900,v=(d-b)/l*900;const L=$(".tali",m);Object.entries({x1:a-u,y1:b-v,x2:c+u,y2:d+v}).forEach(([k,n])=>L.setAttribute(k,n));
    let s=0;P.forEach(p=>{if((sisi(g,p[0],p[1])>0)==!!p[2])s++});const balik=s<P.length/2;let n=0;$$(".ti circle",m).forEach((c,i)=>{const x=((sisi(g,P[i][0],P[i][1])>0)==!!P[i][2])===balik;c.setAttribute("stroke-width",x?5:0);n+=x});$$(".pg circle",m).forEach((h,i)=>{h.setAttribute("cx",g[i*2]);h.setAttribute("cy",g[i*2+1])});return n}
  function pegang(){$(".pg",m).innerHTML=[0,1].map(i=>`<circle r="20" fill="var(--kartu)" stroke="var(--ink)" stroke-width="5" style="cursor:grab;touch-action:none" tabindex="0" role="button" aria-label="Ujung garis ${i+1}, geser dengan tombol panah"/>`).join("");
    $$(".pg circle",m).forEach((h,i)=>{const set=(x,y)=>{g[i*2]=Math.max(14,Math.min(626,x));g[i*2+1]=Math.max(14,Math.min(386,y));saat(gambar(),true)};
      h.onpointerdown=e=>{h.setPointerCapture(e.pointerId);h.onpointermove=e=>{const r=svg.getBoundingClientRect();set((e.clientX-r.left)/r.width*640,(e.clientY-r.top)/r.height*400)}};h.onpointerup=h.onpointercancel=()=>h.onpointermove=null;
      h.onkeydown=e=>{const d={ArrowLeft:[-12,0],ArrowRight:[12,0],ArrowUp:[0,-12],ArrowDown:[0,12]}[e.key];if(d){e.preventDefault();set(g[i*2]+d[0],g[i*2+1]+d[1])}}})}
  return{gambar,pegang,info:t=>$(".info",m).textContent=t,set:v=>{g=v;return gambar()},ambil:()=>g};
}
const TITIK=(()=>{const r=acak(11),P=[];while(P.length<26){const x=40+r()*560,y=36+r()*328,d=(y-(330-.42*x))/1.08;if(Math.abs(d)>26&&Math.abs(d)<190&&P.every(p=>Math.hypot(p[0]-x,p[1]-y)>34))P.push([x,y,d<0?1:0])}return P})();
MAIN.garis=m=>{const p=papan(m,TITIK,[190,70,250,340],(n,ubah)=>{p.info(n?`${n} error, yaitu titik bercincin merah.`:"Rapi! Semua titik ada di sisi yang benar.");if(ubah&&!n){skor("tali","berhasil");selesai(m)}});p.pegang();const n=p.gambar();p.info(`${n} error, yaitu titik bercincin merah. Geser dua bulatan di garisnya.`)};
MAIN.perceptron=m=>{
  const p=papan(m,TITIK,[320,0,320,400],()=>{});m.insertAdjacentHTML("beforeend",`<div class="baris"><button class="t">Mulai training</button></div>`);p.info("Mesin belum tahu apa-apa.");p.gambar();
  const b=$("button",m),C=$$(".ti circle",m);let jalan=0;
  const tali=w=>{const[a,c,d]=w;if(Math.abs(c)>Math.abs(a))return[60,((-d-a*(60-320)/300)/c)*300+200,580,((-d-a*(580-320)/300)/c)*300+200];return[((-d-c*(40-200)/300)/a)*300+320,40,((-d-c*(360-200)/300)/a)*300+320,360]};
  b.onclick=async()=>{const id=++jalan;b.disabled=true;const r=acak(Date.now()&65535);let w=[r()*2-1,r()*2-1,r()*.4-.2],kali=0;p.set(tali(w));
    for(let e=0;e<400&&id===jalan;e++){const s=TITIK.map((q,i)=>i).filter(i=>{const q=TITIK[i],z=w[0]*(q[0]-320)/300+w[1]*(q[1]-200)/300+w[2];return(z>0)!==!!q[2]});if(!s.length)break;
      const i=s[Math.floor(r()*s.length)],q=TITIK[i],a=q[2]?1:-1,L=.22,w0=[...w],w1=[w[0]+L*a*(q[0]-320)/300,w[1]+L*a*(q[1]-200)/300,w[2]+L*a*.5];kali++;
      C[i].setAttribute("r",17);p.info(`Error ke-${kali}. Garisnya geser sedikit. Tersisa ${s.length} error.`);const cepat=kali<12?430:90;await gerak(cepat,t=>p.set(tali(w0.map((v,k)=>v+(w1[k]-v)*t))));w=w1;C[i].setAttribute("r",11);await tidur(cepat/4)}
    const n=p.set(tali(w));p.info(n?`Setelah ${kali} kali salah, tersisa ${n} error. Coba lagi dari awal.`:`Berhasil setelah ${kali} kali salah. Tidak ada yang memberi tahu caranya.`);if(!n)selesai(m);b.disabled=false;b.textContent="Ulangi dari nol"};
};
// ---- Bab 4: gunung berkabut
MAIN.gunung=m=>{
  const f=x=>.075*(x-7)**2+.12*Math.sin(1.9*x+.6),df=x=>.15*(x-7)+.228*Math.cos(1.9*x+.6);let mn=0;for(let x=0;x<=10;x+=.01)if(f(x)<f(mn))mn=x;
  const X=x=>20+x*60,Y=x=>336-f(x)*78;let t="";for(let x=-.4;x<=10.41;x+=.05)t+=`L${X(x).toFixed(1)},${Y(x).toFixed(1)}`;
  m.innerHTML=`<svg viewBox="0 0 640 390" role="img" aria-label="Lereng berkabut, posisimu, dan letak desa"><defs><clipPath id="kg"><rect width="640" height="390" rx="18"/></clipPath><radialGradient id="lb"><stop offset=".25" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient><mask id="mk"><rect width="640" height="390" fill="#fff"/><circle class="lub" r="80" fill="url(#lb)"/></mask></defs>
  <g clip-path="url(#kg)"><rect width="640" height="390" fill="var(--bidang2)"/>${[60,120,180,240,300].map(y=>`<path d="M0,${y}H640" stroke="var(--garis)"/>`).join("")}<path d="M0,390${t}L640,390Z" fill="#1b1d22"/><g transform="translate(${X(mn)},${Y(mn)})"><path d="M0,0v-64" stroke="${BIRU}" stroke-width="3"/><circle r="6" fill="${BIRU}"/><text y="-74" text-anchor="middle" style="fill:var(--ink);font-weight:700">desa</text></g><path class="jj" fill="none" stroke="${OREN}" stroke-width="2" stroke-linejoin="round" opacity=".7"/>
  <g mask="url(#mk)" class="kab" style="transition:opacity 1.4s"><rect width="640" height="390" fill="var(--kabut)"/></g>
  <g class="org"><circle cy="-11" r="11" fill="${OREN}" stroke="var(--bg)" stroke-width="3"/></g></g></svg>
  <label class="geser">Learning rate (panjang langkah)<input id="langkah" type="range" min="0" max="100" value="25"><span><i>kecil</i><i>besar</i></span></label><div class="baris"><button class="t mulai">Mulai turun</button></div><p class="info" aria-live="polite">Kamu punya tenaga untuk 15 langkah.</p>`;
  const o=$(".org",m),lub=$(".lub",m),kab=$(".kab",m),jj=$(".jj",m),info=$(".info",m),b=$(".mulai",m);
  const taruh=(x,h=0)=>{const a=X(x),c=Y(x);o.setAttribute("transform",`translate(${a},${c-h})`);lub.setAttribute("cx",a);lub.setAttribute("cy",c-10)};taruh(.6);
  b.onclick=async()=>{b.disabled=true;kab.style.opacity=1;jj.setAttribute("d","");const v=+$("input",m).value,lr=.15*(12/.15)**(v/100);let x=.6,n=0,ok=false,d=`M${X(x)},${Y(x)-6}`;taruh(x);await tidur(500);
    while(n<15){const a=x;x=Math.max(0,Math.min(10,x-lr*df(x)));n++;const h=Math.min(90,Math.abs(x-a)*16);info.textContent=`Langkah ${n} dari 15`;await gerak(420,(k,l)=>taruh(a+(x-a)*k,h*Math.sin(Math.PI*Math.min(1,k))));d+=`L${X(x)},${Y(x)-6}`;await tidur(60);if(Math.abs(x-mn)<.35&&Math.abs(df(x))*lr<.35){ok=true;break}}
    jj.setAttribute("d",d);kab.style.opacity=0;info.textContent=ok?`Sampai di desa dalam ${n} langkah! Kabutnya hilang, itu jalur yang kamu lewati.`:lr<2?"Tenagamu habis sebelum sampai. Learning rate terlalu kecil. Coba besarkan sedikit.":"Kamu melompati desa berkali-kali. Learning rate terlalu besar. Coba kecilkan.";if(ok)selesai(m);if(ok&&(!ingat.skor.gunung||n<parseInt(ingat.skor.gunung)))skor("gunung",`${n} langkah`);b.disabled=false;b.textContent="Coba lagi"};
};
// ---- Bab 5: donat dan jaringan
const DONAT=(()=>{const r=acak(4),P=[];for(let i=0;i<60;i++){const d=i%2,a=r()*6.283,R=d?.28*Math.sqrt(r()):.68+.22*r();P.push([Math.cos(a)*R,Math.sin(a)*R,d])}return P})();
MAIN.donat=m=>{let min=99;const P=DONAT.map(p=>[320+p[0]*195,200+p[1]*195,p[2]]),p=papan(m,P,[150,330,330,70],n=>{min=Math.min(min,n);p.info(`${n} error. Paling sedikit sejauh ini: ${min}.`)});p.pegang();min=p.gambar();p.info(`${min} error. Bisa sampai nol?`);let k=0;["pointerup","keyup"].forEach(v=>m.addEventListener(v,q=>{if(q.target.closest(".pg")&&++k>=3)selesai(m)}))};
MAIN.jaringan=m=>{
  m.innerHTML=`<div style="position:relative;max-width:460px;margin:auto"><canvas width="92" height="92" style="width:100%;display:block;border-radius:12px;image-rendering:auto" role="img" aria-label="Decision boundary"></canvas><svg viewBox="-1 -1 2 2" style="position:absolute;inset:0">${DONAT.map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r=".034" fill="${p[2]?BIRU:OREN}" stroke="#fff" stroke-width=".014"/>`).join("")}</svg></div>
  <div class="baris tengah">${[1,2,3,8].map(n=>`<button class="chip" data-n="${n}" aria-pressed="${n===1}">${n} neuron</button>`).join("")}<button class="t">Latih</button></div><p class="info" aria-live="polite">Pilih jumlah neuron, lalu tekan Latih.</p>`;
  const cv=$("canvas",m),c=cv.getContext("2d"),im=c.createImageData(92,92),info=$(".info",m);let n=1,jalan=0,w=[];
  const tebak=(x,y)=>{let z=w[4*n];for(let i=0;i<n;i++)z+=w[4*i+3]*Math.tanh(3*(w[4*i]*x+w[4*i+1]*y)+w[4*i+2]);return 1/(1+Math.exp(-z))};
  const lukis=()=>{for(let j=0;j<92;j++)for(let i=0;i<92;i++){const p=tebak(i/45.5-1,j/45.5-1),k=(j*92+i)*4;im.data[k]=246*(1-p)+178*p;im.data[k+1]=206*(1-p)+192*p;im.data[k+2]=182*(1-p)+246*p;im.data[k+3]=255}c.putImageData(im,0,0)};
  const awal=()=>{const r=acak(n*31+7);w=Array.from({length:4*n+1},()=>(r()-.5)*2)};awal();lukis();
  $$(".chip",m).forEach(b=>b.onclick=()=>{jalan++;n=+b.dataset.n;$$(".chip",m).forEach(x=>x.setAttribute("aria-pressed",x===b));awal();lukis();$(".t",m).disabled=false;info.textContent=`${n} neuron siap. Tekan Latih.`});
  $(".t",m).onclick=async()=>{const id=++jalan,b=$(".t",m);b.disabled=true;awal();const N=w.length,M=Array(N).fill(0),V=Array(N).fill(0);let ak=0;
    for(let t=1;t<=420&&id===jalan;t++){const g=Array(N).fill(0);ak=0;for(const[x,y,d]of DONAT){const h=[];let z=w[4*n];for(let i=0;i<n;i++){h[i]=Math.tanh(3*(w[4*i]*x+w[4*i+1]*y)+w[4*i+2]);z+=w[4*i+3]*h[i]}const p=1/(1+Math.exp(-z)),e=(p-d)/60;ak+=(p>.5)==d;g[4*n]+=e;for(let i=0;i<n;i++){g[4*i+3]+=e*h[i];const q=e*w[4*i+3]*(1-h[i]**2);g[4*i]+=3*q*x;g[4*i+1]+=3*q*y;g[4*i+2]+=q}}
      for(let i=0;i<N;i++){M[i]=.9*M[i]+.1*g[i];V[i]=.999*V[i]+.001*g[i]**2;w[i]-=.05*(M[i]/(1-.9**t))/(Math.sqrt(V[i]/(1-.999**t))+1e-8)}if(t%3===0){lukis();info.textContent=`Belajar... benar ${ak} dari 60 titik`;await new Promise(r=>requestAnimationFrame(r))}}
    if(id!==jalan)return;if(ak===60)selesai(m);lukis();b.disabled=false;info.textContent=ak===60?`${n} neuron: semua 60 titik benar. Lihat, batasnya melengkung.`:`${n} neuron: mentok di ${ak} dari 60. Tambah neuronnya.`};
};

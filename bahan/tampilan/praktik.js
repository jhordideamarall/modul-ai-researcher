// di layar HP, tabel lebar disusun ke bawah supaya tidak terpotong
$$(".gulir table").forEach(t=>{const h=$$("thead th",t).map(x=>x.textContent),B=$$("tbody tr",t);if(h.length>2&&B.some(b=>[...b.children].some((c,i)=>i&&c.textContent.length>14)))t.classList.add("bersusun");B.forEach(b=>[...b.children].forEach((c,i)=>c.dataset.l=h[i]))});
// ---- Bagian praktik: soal, salin kode, latihan Colab, dan alat interaktif
{
const salin=async(t,b,kembali)=>{try{await navigator.clipboard.writeText(t);b.textContent="Tersalin"}catch{b.textContent="Tidak bisa menyalin otomatis"}setTimeout(()=>b.textContent=kembali,1800)};
MAIN.jawab=m=>{const k=m.dataset.k,T=$("template",m),kunci=T.innerHTML,R=JSON.parse(T.dataset.nilai);m.innerHTML=`<label for="j-${k}">Jawabanmu</label><textarea id="j-${k}" rows="4" placeholder="Tulis dengan kata-katamu sendiri"></textarea><div class="baris"><button class="t c">Periksa jawaban</button></div><div class="kunci" aria-live="polite" hidden><p class="putusan"></p><p class="rinci"></p><b>Jawaban yang tepat</b><p>${kunci}</p></div>`;
  const a=$("textarea",m),b=$(".c",m),K=$(".kunci",m),cek=()=>b.disabled=!a.value.trim();a.value=ingat.tulis[k]||"";a.oninput=()=>{cek();simpan({tulis:{...ingat.tulis,[k]:a.value}})};cek();
  b.onclick=()=>{const h=NILAI(a.value,R),P=$(".putusan",m),kurang=h.kurang.join("; ");P.textContent=h.hasil==="tepat"?"Tepat.":h.hasil==="hampir"?"Sebagian benar.":"Belum tepat.";P.dataset.h=h.hasil;$(".rinci",m).textContent=h.hasil==="tepat"?"":h.salah?(R.sikap==="tidak"?"Seharusnya tidak setuju. ":"Seharusnya setuju. ")+(kurang?`Alasannya: ${kurang}.`:""):h.hasil==="hampir"?`Yang belum kamu sebut: ${kurang}.`:`Intinya: ${kurang}.`;K.hidden=false;b.textContent="Periksa lagi";selesai(m)}};
$$(".alat:not([data-ketat])").forEach(a=>["input","click"].forEach(v=>a.addEventListener(v,e=>e.target.closest("input,button")&&selesai(a))));
$$(".salin").forEach(b=>b.onclick=()=>salin($("pre",b.parentElement).textContent.trim(),b,"Salin"));
$$(".tugas input").forEach((c,i)=>{c.checked=!!ingat.skor["cek"+i];c.onchange=()=>skor("cek"+i,c.checked)});
const KODE=JSON.parse($("#kode-latihan").textContent);
// latihan: Google Colab, Terminal di Mac, atau PowerShell di Windows. Pilihannya diingat untuk semua bab.
const TEMPAT=[["colab","Google Colab"],["mac","Terminal Mac"],["win","PowerShell Windows"]],PASANG={mac:"curl -LsSf https://astral.sh/uv/install.sh | sh",win:'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"'};
const kepala=n=>`# /// script\n# requires-python = ">=3.11,<3.13"\n# dependencies = [${KODE.paket[n].map(p=>`"${p}"`).join(", ")}]\n# ///\n`,berkas=n=>!n?"pertama.py":n===21?"lab-python.py":`lab${String(n).padStart(2,"0")}.py`;
const buat={mac:f=>`mkdir -p ~/kelas-ai; cd ~/kelas-ai; touch ${f}; open -e ${f}`,win:f=>`mkdir ~\\kelas-ai -Force | Out-Null; cd ~\\kelas-ai; if (!(Test-Path ${f})) { New-Item ${f} | Out-Null }; notepad ${f}`},jalankan={mac:f=>`cd ~/kelas-ai; uv run ${f}`,win:f=>`cd ~\\kelas-ai; uv run ${f}`};
const LAT=$$(".latihan"),gambarLab=e=>{const n=+e.dataset.lab,kode=n?KODE.lab[n-1]:KODE.siap,w=ingat.skor.tempat||"colab",f=berkas(n),nama=n?"Salin kode latihan":"Salin kode pertama",A=$(".cara",e),perintah=(t)=>`<div class="perintah"><code>${aman(t)}</code><button class="salin-p">Salin</button></div>`;
  $$(".tempat button",e).forEach(b=>b.setAttribute("aria-pressed",b.dataset.v===w));
  A.innerHTML=w==="colab"?`<div class="baris"><button class="t s">${nama}</button><a class="t l" href="https://colab.research.google.com/#create=true" target="_blank" rel="noopener">Buka Google Colab</a></div><p class="ket">Pakai satu notebook untuk semua latihan: tekan <b>+ Code</b> untuk kotak baru. Kalau muncul "Too many sessions", tekan <b>Manage sessions</b>, lalu hentikan yang lama.</p>`
    :`<ol class="langkah">${n?"":`<li><p>Pasang uv, cukup sekali. Setelah selesai, tutup lalu buka lagi ${w==="mac"?"Terminal":"PowerShell"}.</p>${perintah(PASANG[w])}</li>`}<li><p>Buka berkas kosong bernama ${f}.</p>${perintah(buat[w](f))}</li><li><p>Tempel kodenya ke berkas itu${n?", kerjakan,":""} lalu simpan.</p><button class="t s kecil">${nama}</button></li><li><p>Jalankan. Yang pertama agak lama karena mengunduh Python${n?" dan paketnya":""}.</p>${perintah(jalankan[w](f))}</li></ol>`;
  $(".s",A).onclick=v=>salin(w==="colab"?kode:kepala(n)+"\n"+kode,v.currentTarget,nama);$$(".salin-p",A).forEach(b=>b.onclick=()=>salin($("code",b.parentElement).textContent,b,"Salin"))};
LAT.forEach(e=>{const n=+e.dataset.lab,kode=n?KODE.lab[n-1]:KODE.siap;
  e.innerHTML=`<div class="tempat pilih" role="group" aria-label="Tempat mengerjakan">${TEMPAT.map(([v,x])=>`<button data-v="${v}">${x}</button>`).join("")}</div><div class="cara"></div><div class="intip"><button aria-expanded="false" data-x="lab">Lihat kodenya</button>${n?`<button aria-expanded="false" data-x="kunci">Lihat kunci jawaban</button>`:""}</div><div class="kode" hidden><button class="salin">Salin</button><pre><code></code></pre></div><div class="kodeselesai"><label for="ks-${n}">Kode selesai</label><input class="isian" id="ks-${n}" maxlength="6" autocomplete="off" spellcheck="false"><span aria-live="polite"></span></div>`;
  const isi=$(".isian",e);isi.oninput=()=>{const v=isi.value.trim().toUpperCase(),ok=v===KODE.kodeselesai[n];$("span",isi.parentElement).textContent=ok?"Cocok. Latihan ini selesai.":v.length>=4?"Belum cocok. Kodenya muncul setelah semua tes lulus.":"";if(ok)selesai(e)};
  $$(".tempat button",e).forEach(b=>b.onclick=()=>{skor("tempat",b.dataset.v);LAT.forEach(gambarLab)});const K=$(".kode",e),B=$$(".intip button",e);let buka="";
  B.forEach(b=>b.onclick=()=>{const x=b.dataset.x;buka=buka===x?"":x;K.hidden=!buka;$(".cara",e).hidden=!!buka;B.forEach(q=>q.setAttribute("aria-expanded",q.dataset.x===buka));if(buka)$("code",K).textContent=buka==="kunci"?KODE.kunci[n-1]:kode});
  $(".salin",K).onclick=v=>salin((ingat.skor.tempat||"colab")==="colab"?$("code",K).textContent:kepala(n)+"\n"+$("code",K).textContent,v.currentTarget,"Salin");gambarLab(e)});
const id=(n,d=2)=>n.toFixed(d).replace(".",",");

{ // learning rate: bola yang melangkah menuruni lembah
  const w=$("#w-lr"),r=$("input",w),B=$$(".pilih button",w),W=640,x=v=>W/2+v*225,y=v=>252-v*v*140,coba=new Set();let jalan=0,kurva="";
  for(let v=-1.3;v<=1.301;v+=.05)kurva+=`${kurva?"L":"M"}${x(v)},${y(v)}`;
  const jejak=lr=>{const p=[-1];while(p.length<15&&Math.abs(p.at(-1))<=1.3)p.push(p.at(-1)*(1-25*lr));return p.map(v=>Math.max(-1.3,Math.min(1.3,v)))};
  const gambar=(p,n,f)=>{const i=Math.min(n,p.length-1),q=p[Math.min(i+1,p.length-1)],bx=x(p[i])+(x(q)-x(p[i]))*f,by=y(p[i])+(y(q)-y(p[i]))*f-Math.sin(f*Math.PI)*Math.min(46,Math.abs(q-p[i])*60);let lama=-99,s="";
    for(let k=0;k<=i;k++){const X=x(p[k]),Y=y(p[k]);s+=`<circle cx="${X}" cy="${Y}" r="5" fill="var(--aksen)" opacity=".75"/>`;if(Math.abs(X-lama)>20&&k){lama=X;s+=`<text x="${X}" y="${Y-15}" text-anchor="middle" style="fill:var(--ink);font-weight:700">${k}</text>`}}
    $("svg",w).innerHTML=`<text x="14" y="18">loss tinggi</text><text x="${W/2}" y="288" text-anchor="middle">dasar lembah: loss paling kecil</text><path d="${kurva}" fill="none" stroke="var(--redup)" stroke-width="3" opacity=".5"/>${s}<circle cx="${bx}" cy="${by-11}" r="11" fill="var(--oren)"/>`};
  const arti=lr=>{const f=Math.abs(1-25*lr);return f>=.999?["besar","Terpental. Setiap langkah melompat lebih jauh dari dasar, jadi loss makin besar. Istilahnya: diverge."]:lr>.045?["pantul","Sampai, tapi bolak-balik menyeberangi lembah dulu. Langkahnya sedikit kepanjangan."]:f>.8?["kecil","Arahnya benar, tapi 14 langkah habis sebelum sampai dasar."]:["pas","Loss turun cepat sampai dasar. Istilahnya: converge."]};
  const main=()=>{const id0=++jalan,lr=+r.value,p=jejak(lr),[jenis,kal]=arti(lr),h=$(".hasil",w);$("output",w).textContent=id(lr,3);B.forEach(b=>b.setAttribute("aria-pressed",+b.dataset.v===lr));h.textContent="Melangkah...";
    const beres=()=>{gambar(p,p.length-1,0);h.textContent=kal;coba.add(jenis);if(["kecil","pas","besar"].every(k=>coba.has(k)))selesai(w)};if(TENANG)return beres();
    const t0=performance.now(),L=230,g=()=>{if(id0!==jalan)return;const t=(performance.now()-t0)/L,n=Math.floor(t);if(n>=p.length-1)return beres();const f=t-n;gambar(p,n,f<.5?2*f*f:1-2*(1-f)*(1-f));requestAnimationFrame(g)};g()};
  B.forEach(b=>b.onclick=()=>{r.value=b.dataset.v;main()});r.oninput=()=>{jalan++;$("output",w).textContent=id(+r.value,3);gambar(jejak(+r.value),99,0)};r.onchange=main;
  $("output",w).textContent=id(+r.value,3);gambar([-1],0,0);$(".hasil",w).textContent="Bola ada di posisi awal. Tekan salah satu tombol.";
}
{ // suhu softmax
  const w=$("#w-suhu"),r=$("input",w),z=[2,1.2,.3,-1],b=$$(".batang",w);
  const g=()=>{const t=+r.value,e=z.map(v=>Math.exp((v-2)/t)),s=e.reduce((a,c)=>a+c),p=e.map(v=>v/s);
    b.forEach((el,i)=>{$("i",el).style.transform=`scaleX(${Math.max(p[i],.003)})`;$("b",el).textContent=id(p[i]*100,1)+"%"});
    $("output",w).textContent=id(t,1);const H=-p.reduce((a,v)=>a+(v>0?v*Math.log(v):0),0);$(".hasil",w).textContent=`${p[0]>.9?"Hampir selalu memilih yang teratas.":H>1.25?"Semua pilihan hampir sama. Tebakannya jadi nekat.":"Yang teratas masih unggul, tapi yang lain punya kesempatan."} Entropy ${id(H)} dari maksimum ${id(Math.log(4))}.`};
  r.oninput=g;g();
}
{ // attention asli dari GPT kecil
  const w=$("#w-atensi"),D=JSON.parse($("#data-atensi").textContent),kal=$(".huruf",w);let lk=[0,0],pos=17;
  const pil=$(".pilih",w);
  for(let l=0;l<2;l++)for(let h=0;h<4;h++){const b=document.createElement("button");b.textContent=`Layer ${l+1}, head ${h+1}`;b.onclick=()=>{lk=[l,h];g()};b.dataset.k=[l,h];pil.append(b)}
  [...D.teks].forEach((c,i)=>{const b=document.createElement("button"),s=document.createElement("span");s.textContent=c===" "?"␣":c;b.append(s);b.setAttribute("aria-label",`posisi ${i+1}, huruf ${c===" "?"spasi":c==="↵"?"baris baru":c}`);b.onclick=()=>{pos=i;g()};kal.append(b)});
  const nm=c=>c===" "?"spasi":c==="↵"?"baris baru":`"${c}"`;
  const g=()=>{const a=D.w[lk[0]][lk[1]][pos];[...kal.children].forEach((b,i)=>{b.style.setProperty("--w",i<=pos?a[i]:0);b.classList.toggle("kini",i===pos);b.classList.toggle("nanti",i>pos);b.classList.toggle("kuat",i<=pos&&a[i]>.55)});
    $$("button",pil).forEach(b=>b.setAttribute("aria-pressed",b.dataset.k===lk.join()));
    const t=a.map((v,i)=>[v,i]).slice(0,pos+1).sort((p,q)=>q[0]-p[0]).slice(0,3);
    $(".hasil",w).textContent=`Posisi ${pos+1} (${nm(D.teks[pos])}) mengambil dari: `+t.map(([v,i])=>`${nm(D.teks[i])} posisi ${i+1} ${Math.round(v*100)}%`).join(", ")};
  g();
}
{ // interval Wilson
  const w=$("#w-interval"),[n,p]=$$("input",w),[on,op]=$$("output",w);
  const N=[10,20,30,50,75,100,150,200,300,500,750,1000,2000,5000];
  const g=()=>{const m=N[n.value],q=Math.round(p.value/100*m)/m,z=1.96,d=1+z*z/m,c=(q+z*z/2/m)/d,s=z/d*Math.sqrt(q*(1-q)/m+z*z/4/m/m),a=c-s,b=c+s,x=v=>10+v*620;
    $("svg",w).innerHTML=`<line x1="10" x2="630" y1="34" y2="34" stroke="var(--garis)" stroke-width="4" stroke-linecap="round"/><line x1="${x(a)}" x2="${x(b)}" y1="34" y2="34" stroke="var(--aksen)" stroke-width="14" stroke-linecap="round" opacity=".45"/><circle cx="${x(q)}" cy="34" r="8" fill="var(--aksen)"/>`+[0,.25,.5,.75,1].map(v=>`<text x="${x(v)}" y="70" text-anchor="${v===0?"start":v===1?"end":"middle"}">${v*100}%</text>`).join("");
    on.textContent=m.toLocaleString("id-ID");op.textContent=id(q*100,0)+"%";$(".hasil",w).textContent=`Nilai aslinya kemungkinan besar antara ${id(a*100,0)}% dan ${id(b*100,0)}%. ${b-a>.2?"Masih terlalu lebar untuk menyebut pemenang.":b-a>.08?"Cukup untuk melihat perbedaan besar.":"Sempit. Perbedaan kecil pun mulai terlihat."}`};
  n.oninput=p.oninput=g;g();
}
}

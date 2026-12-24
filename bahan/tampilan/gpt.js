// GPT kecil: menghitung sendiri di browser, tanpa server.
const GPT=(()=>{
  const erf=x=>{const s=x<0?-1:1,a=Math.abs(x),t=1/(1+.3275911*a);return s*(1-((((1.061405429*t-1.453152027)*t+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-a*a))};
  const gelu=x=>x*.5*(1+erf(x/Math.SQRT2));
  let W,H,D=64,K=4,L=2,C=48;
  function muat(j){const b=atob(j.b64);let o=0;W={};H=[...j.huruf];
    for(const[n,s,k]of j.meta){const z=s.reduce((a,c)=>a*c,1),a=new Float32Array(z);for(let i=0;i<z;i++)a[i]=(b.charCodeAt(o++)<<24>>24)*k;W[n]=a}}
  const lin=(x,T,n,a,b)=>{const w=W[n+".weight"],c=W[n+".bias"],y=new Float32Array(T*b);for(let t=0;t<T;t++)for(let i=0;i<b;i++){let s=c[i];for(let j=0,p=i*a,q=t*a;j<a;j++)s+=w[p+j]*x[q+j];y[t*b+i]=s}return y};
  const norm=(x,T,n)=>{const g=W[n+".weight"],c=W[n+".bias"],y=new Float32Array(T*D);for(let t=0;t<T;t++){let m=0,v=0;for(let i=0;i<D;i++)m+=x[t*D+i];m/=D;for(let i=0;i<D;i++)v+=(x[t*D+i]-m)**2;v=1/Math.sqrt(v/D+1e-5);for(let i=0;i<D;i++)y[t*D+i]=(x[t*D+i]-m)*v*g[i]+c[i]}return y};
  function maju(ids){ids=ids.slice(-C);const T=ids.length,x=new Float32Array(T*D),att=[],d=D/K;
    ids.forEach((k,t)=>{for(let i=0;i<D;i++)x[t*D+i]=W["token.weight"][k*D+i]+W["posisi.weight"][t*D+i]});
    for(let l=0;l<L;l++){const n=`blok.${l}.`,q=lin(norm(x,T,n+"n1"),T,n+"qkv",D,3*D),y=new Float32Array(T*D),A=[];
      for(let h=0;h<K;h++){const M=[];for(let t=0;t<T;t++){const s=[];let m=-1e9;for(let u=0;u<=t;u++){let z=0;for(let i=0;i<d;i++)z+=q[t*3*D+h*d+i]*q[u*3*D+D+h*d+i];z/=Math.sqrt(d);s.push(z);m=Math.max(m,z)}
          let j=0;for(let u=0;u<=t;u++)j+=s[u]=Math.exp(s[u]-m);for(let u=0;u<=t;u++){s[u]/=j;for(let i=0;i<d;i++)y[t*D+h*d+i]+=s[u]*q[u*3*D+2*D+h*d+i]}M.push(s)}A.push(M)}
      att.push(A);const o=lin(y,T,n+"keluar",D,D);for(let i=0;i<x.length;i++)x[i]+=o[i];
      const g=lin(norm(x,T,n+"n2"),T,n+"mlp.0",D,4*D);for(let i=0;i<g.length;i++)g[i]=gelu(g[i]);const r=lin(g,T,n+"mlp.2",4*D,D);for(let i=0;i<x.length;i++)x[i]+=r[i]}
    return{logit:lin(norm(x,T,"norm").slice(-D),1,"kepala",D,H.length),att}}
  const id=s=>[..."\n"+s.toLowerCase()].map(c=>H.indexOf(c)).filter(i=>i>=0);
  const peluang=(lg,suhu=1)=>{const m=Math.max(...lg),e=[...lg].map(v=>Math.exp((v-m)/suhu)),s=e.reduce((a,c)=>a+c);return e.map(v=>v/s)};
  return{muat,maju,id,peluang,huruf:()=>H};
})();
if(typeof module!=="undefined")module.exports=GPT;

// packaging textures, drawn from the supplied packaging reference and the exact traced logo
const {chromium}=require('playwright');const L=require('./logo.json');
const J='#4A1C40',P='#CBD8B4',B='#D9A94E',R='#8f3f55';
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
function leaf(x,y,a,s,c){return `<g transform="translate(${x} ${y}) rotate(${a}) scale(${s})"><path fill="${c}" d="M0 0C6-14 22-20 30-12C36-20 50-16 62-2C50 0 48 10 38 9C34 18 16 16 0 0Z"/><path d="M4-1C20-5 36-4 54-2M16-4L22-12M28-4L36-11M22-3L28 8M36-3L41 5" stroke="${J}" stroke-width="1.5" fill="none"/></g>`}
function flower(x,y,s){let o='';for(let r=0;r<2;r++)for(let i=0;i<8;i++)o+=`<path transform="rotate(${i*45+r*22.5}) scale(${1-r*.35})" d="M0 0C-16-14-13-34 0-46C13-34 16-14 0 0Z" fill="${r?'#b98282':R}" stroke="${P}" stroke-width="2.2"/>`;return `<g transform="translate(${x} ${y}) scale(${s})">${o}<circle r="7" fill="${B}"/></g>`}
function band(w,h){let o=`<rect width="${w}" height="${h}" fill="${J}"/>`;const per=w*1.7,n=Math.ceil(h/per)+1;
 for(const m of [1,-1]){let d='';for(let y=0;y<=h;y+=6){const x=w/2+m*w*.33*Math.sin(y/per*2*Math.PI);d+=(y?'L':'M')+x+' '+y}o+=`<path d="${d}" stroke="${P}" stroke-width="${w*.018}" fill="none"/>`;
  for(let y=0;y<h;y+=w*.115){const t=y/per*2*Math.PI,x=w/2+m*w*.33*Math.sin(t),a=Math.atan2(per,m*w*.33*2*Math.PI*Math.cos(t))*57.3;for(const q of [1,-1])o+=leaf(x,y,a+q*(42+rnd()*30),w/290*(.8+rnd()*.5),P)}}
 for(let i=0;i<=n*2;i++)o+=flower(w/2+(i%2?1:-1)*w*.0,(i+.25+.0)*per/2,w/230*(i%2?.7:1.05));
 return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${o}</svg>`}
const logo=(keys,c)=>`<path fill-rule="evenodd" fill="${c}" d="${keys.map(k=>L[k]).join('')}"/>`;
// lid wrap: unit = px. top 1600x1500, front/back 420 each => 1600x2340
const W=1600,D=1500,S=420,H=D+2*S,bw=270;
const b=i=>band(bw,H).replace('<svg ',`<svg x="${i}" y="0" `);
const lid=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="${J}"/>${b(0)}${b(W-bw)}<rect x="${bw}" width="11" height="${H}" fill="${B}"/><rect x="${W-bw-11}" width="11" height="${H}" fill="${B}"/><g transform="translate(${W/2} ${H/2}) scale(.86) translate(-627 -637)">${logo(['emblem','word','tag'],P)}</g></svg>`;
const foil=lid.replace(/<rect width="1600" height="2340" fill="#4A1C40"\/>/,'<rect width="1600" height="2340" fill="#000"/>').replace(/<svg x=.*?<\/svg>/gs,'').replace(new RegExp(P,'g'),'#777').replace(new RegExp(B,'g'),'#fff');
const inner=`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1500"><rect width="1600" height="1500" fill="${P}"/><g transform="translate(800 750) scale(.8) translate(-627 -637)">${logo(['emblem','tag'],J)}</g></svg>`;
const card=`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800"><rect width="1200" height="800" fill="#F5EFE4"/><g transform="translate(600 640) scale(.42) translate(-627 -475)">${logo(['emblem'],J)}</g></svg>`;
let jal='';for(let y=0;y<8;y++)for(let x=0;x<8;x++){const c=128;let s='';for(let k=0;k<8;k++)s+=`<path transform="rotate(${k*45})" d="M0-8L13-40L0-60L-13-40Z" fill="#fff"/>`;jal+=`<g transform="translate(${x*c+64} ${y*c+64})">${s}</g><g transform="translate(${x*c} ${y*c})"><path d="M0-26L26 0L0 26L-26 0Z" fill="#fff"/></g>`}
const jali=`<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024"><rect width="1024" height="1024" fill="#000"/>${jal}</svg>`;
let fl='';for(let k=0;k<16;k++)fl+=`<g transform="translate(1024 1024) rotate(${k*22.5})"><path d="M0-120C-90-330-60-520 0-640C60-520 90-330 0-120Z" fill="none" stroke="#fff" stroke-width="9"/><path d="M0-200C-34-330-26-430 0-500C26-430 34-330 0-200Z" fill="#fff"/><path d="M0-690C-60-760-50-830 0-890C50-830 60-760 0-690Z" fill="#fff"/></g>`;
const floor=`<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048"><rect width="2048" height="2048" fill="#000"/><circle cx="1024" cy="1024" r="930" fill="none" stroke="#fff" stroke-width="12"/><circle cx="1024" cy="1024" r="660" fill="none" stroke="#fff" stroke-width="7"/><rect x="8" y="8" width="2032" height="2032" fill="none" stroke="#fff" stroke-width="14"/>${fl}</svg>`;
(async()=>{const br=await chromium.launch();const go=async(n,s,w,h)=>{const p=await br.newPage({viewport:{width:w,height:h}});await p.setContent(`<body style="margin:0">${s}`);await p.screenshot({path:`tex/${n}.png`});await p.close()};
await Promise.all([go('lid',lid,W,H),go('foil',foil,W,H),go('band',band(512,1536),512,1536),go('inner',inner,1600,1500),go('card',card,1200,800),go('jali',jali,1024,1024),go('floor',floor,2048,2048)]);await br.close()})()

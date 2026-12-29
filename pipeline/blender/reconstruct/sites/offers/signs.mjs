const S={}
export default S
S.Mega=[800,190,'background:radial-gradient(#4896ce,#08214b);',`<svg width="800" height="190">${Array.from({length:15},(_,i)=>`<path d="M${i*54} 0l-45 67 54 34 -22 95" fill="none" stroke="#72baef" stroke-width="3"/>`).join('')}<text x="80" y="137" textLength="640" lengthAdjust="spacingAndGlyphs" font-family="Liberation Sans" font-size="120" font-weight="900" fill="#cd2b37" stroke="white" stroke-width="4">MEGA OFFER</text></svg>`]
S.Prices=[520,185,'background:#131621;color:white;font:bold 46px/58px Liberation Sans','<div style="float:right;color:#ffea47">300-350-400<br>600-650<br>200-250-300</div>SHIRT<br>JEAN<br>T-SHIRT']
const items=[['SHIRT','350<br>400','#ffec38'],['JEAN','600<br>650','#ff6bab'],['T-SHIRT','250<br>300','#fb3945'],['T-SHIRT','200<br>250','#1baaff'],['SHIRT','300<br>350','#30ce66']]
items.forEach(([k,p,h],i)=>S['Tag'+i]=[180,280,'background:white;text-align:center;font:bold 54px/58px Liberation Sans',`<div style="margin:6px;background:${h};height:268px"><small style="font-size:37px">${k}</small><br>${p}<br><i style="color:white;font-size:34px">Only</i></div>`])
S.Check=[256,256,'background:repeating-linear-gradient(0deg,#86233196 0 51px,#f3e1cf99 51px 55px,#21163366 55px 64px),repeating-linear-gradient(90deg,#822739 0 48px,#fff 48px 54px,#391427 54px 64px)','']
S.Stripe=[256,256,'background:repeating-linear-gradient(#bbbdb6 0 48px,#292a31 48px 55px,#efefe1 55px 64px)','']

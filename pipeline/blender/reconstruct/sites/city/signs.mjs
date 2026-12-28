const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
const blue='#172e5b'
sign('HiMark','linear-gradient(#c8e2ea 87%,#33833d 88%)',[['Hi- MARK',131,206,754,189,'#921e25','Liberation Serif'],['FLOWERS & GIFTS',256,286,564,49],['MG ROAD, KASARAGOD',324,327,425,29,blue],['WHOLESALE & RETAIL',413,371,286,26]],'<path fill="#1c273a" d="M111 229H906V297H111Z"/><path fill="#a32830" d="M390 338H728V378H390Z"/>'+[42,975,1095].map(x=>`<path d="M${x-39} 323v-129h82v129Z" fill="#a33b67"/>`+Array.from({length:15},(_,i)=>`<circle cx="${x+47*Math.sin(i)}" cy="${181-5*i}" r="16" fill="${i%2?'#ae1949':'#f3bbd3'}"/>`).join('')).join(''))
for(const k of ['Family','Right']){
 sign(k,'#d4e7e2',[['FAMILY PLASTICS',48,257,1104,92,blue,'Liberation Serif'],['The Virgin Moulders',283,311,634,43,'#464847','Liberation Serif',400]],Array.from({length:9},(_,i)=>`<rect x="${33+i*128}" y="${31+(i%3)*21}" rx="17" width="104" height="${103-i%3*21}" fill="${['#a7cdc0','#b8d6d9','#bcc6af'][i%3]}"/>`).join('')+'<path fill="#89aeba" d="M450 139L600 8L750 139Z"/><path fill="#ded6a7" d="M511 89L595 19L658 57L617 89Z"/><text x="531" y="123" font-size="33" fill="#eef1d9">FAMILY</text>')
}
sign('City','#092958',[['CITY STORES',93,151,1014,115],['MARK TRADE CENTRE, MG ROAD',151,206,898,31],['KASARAGOD',50,350,245,27],['കാസർകോട്',856,350,296,31]],'<path d="M668 241l342 74l-235-62Z" fill="#16172c"/>')

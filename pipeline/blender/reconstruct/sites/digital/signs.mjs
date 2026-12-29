const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('digital','#172630',[['DIGITAL',344,269,585,142],['COMPLETE MOBILE SOLUTION',612,318,314,38],['M.G. ROAD',987,296,155,38],['KASARAGOD',990,343,155,38]],'<path d="M410 106Q615 -8 764 123L729 252Q778 92 410 106M0 350L980 357L0 366" fill="#c73541"/>')
sign('fancy','#a94e54',[['F A N C Y',348,355,530,85,'#e3ded9']])
sign('mat','#c6d48c',[['MAT',42,212,202,172,'#db6141'],['&amp;',251,215,64,137,'#144666'],['CARPET',319,212,368,170,'#db6141'],['CENTRE',713,214,447,177,'#203468'],['M.G. ROAD, KASARAGOD',788,278,354,49,'#2e3343']],Array.from({length:23},(_,i)=>`<rect x="${39+i*29}" y="251" width="27" height="111" fill="${['#66c6ce','#386479','#83a8c4','#5186ac'][i%4]}"/>`).join(''))
sign('kh','#c63844',[['asianpaints',337,165,680,119],['K.H. TRADERS',142,326,929,100],['M.G. ROAD  KASARAGOD',273,375,619,42,'#231f21']],'<path fill="#efc849" d="M0 342H1200V384H0Z"/><path d="M124 102C258 33 255 214 157 162C97 129 257 21 294 111Q321 183 244 171" stroke="#d8964c" stroke-width="22" fill="none"/>')
sign('phone','#bad0d4',[['MOBILE',242,260,694,83,'#162331'],['ACCESSORIES',531,329,426,50,'#162331']],Array.from({length:9},(_,i)=>`<rect x="${42+i*126}" y="${23+i%2*36}" width="67" height="95" stroke="#293948" stroke-width="15" fill="none" transform="rotate(${i%2?25:-27},${42+i*126},84)"/>`).join(''))
sign('side','#9aa59c',[['K.H. TRADERS',89,340,914,73]],'<rect width="1200" height="141" y="243" fill="#24518a"/>')

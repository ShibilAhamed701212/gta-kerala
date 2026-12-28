const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
const bag=(x,y,m,b)=>`<g transform="translate(${x},${y})"><rect width="217" height="223" fill="${b}"/><path d="M53 104Q92 -29 157 99" fill="none" stroke="#4e3c46" stroke-width="12"/><path d="M37 79L171 61L203 188L13 193Z" fill="${m}"/><path d="M37 79L115 131L171 61 M20 177L183 171" fill="none" stroke="#a3a2b4" stroke-width="6"/><rect x="99" y="120" width="29" height="13" fill="#d4b178"/></g>`
sign('Panels','#eaeaef',[['CHOCLaTE',76,84,462,78,'#81172c'],["FANCY ‘N’ BAGS",609,83,508,59]],'<path fill="#ddb52e" d="M581 17H1140V99H581Z"/>'+['#361e46','#253a56','#c2795d','#182d66','#433848'].map((c,i)=>bag(19+236*i,134,c,['#ad7987','#cbd1ef','#bbb8ce','#a32228','#c4b6b0'][i])).join(''))
sign('Left','#eeeef3',[['CHOCLaTE',75,101,1023,99,'#821528'],["FANCY ‘N’ BAGS",174,169,871,59]],'<path fill="#dcb029" d="M109 111H1093V191H109Z"/><path fill="#922432" d="M0 231H1200V289H0Z"/>'+[88,480,880].map(x=>bag(x,193,'#8a4278','#ddd')).join(''))
sign('LED','#181519',[['CHOCLATE',33,189,1133,206,'#e52028'],["FANCY ‘N’ BAGS",109,338,989,119,'#e52028']],'<defs><pattern id="grid" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="3" fill="#522128"/></pattern></defs><rect width="1200" height="384" fill="url(#grid)"/>')

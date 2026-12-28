const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
const dress=(x,y,c)=>`<path transform="translate(${x} ${y})" d="M0 0L23 19L46 0L81 85L55 97L100 282H-64L-12 99L-32 83Z" fill="${c}" stroke="#dca38a" stroke-width="5"/>`
sign('Nice','linear-gradient(172deg,#e74060,#da7892,#bd1931)',[['NICE',212,189,203,137],['WEDDING',205,285,223,64],['DESIGNER',510,178,290,91],['STUDIO',542,262,231,85]],'<rect x="192" y="13" width="245" height="325" fill="none" stroke="white" stroke-width="5"/>'+dress(930,56,'#a96765')+dress(1036,53,'#ce1640'))
sign('Model','#924148',[['NEW',383,138,407,111,'#eee39d'],['MODEL',263,267,599,148,'#f6df92'],['LADIES STITCHING CENTER',62,354,1099,62]],dress(152,38,'#e09386')+dress(974,55,'#ffa827'))
sign('Insta','#573535',[['◎ INSTA FANCY',99,199,1015,113],['& TAILORING',383,284,523,63]])
sign('Marketing','linear-gradient(90deg,#bbe6ea,#548397)',[['Digital',139,115,231,52,'#152a47'],['Marketing',90,206,402,79,'#153356'],['ഡിജിറ്റൽ മാർക്കറ്റിംഗ്',537,287,596,56]],'<path d="M0 239H554V273H0Z" fill="#108ab1"/>')
sign('Reception','#aba596',[['✥ RECEPTION  ➜',89,288,1015,229,'#6c171e']])
sign('Ribbon','linear-gradient(#343436 72%,#c72b27 72%)',[['WONDERLA GARMENTS',128,359,910,64]],Array.from({length:8},(_,i)=>dress(i*150+46,17,['#e6bf91','#a11f35','#515356'][i%3])).join(''))

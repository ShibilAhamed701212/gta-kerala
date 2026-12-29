const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('jewel','#1f2c28',[['Nakshathra',61,252,1080,161,'#dfeb89','Liberation Sans'],['J E W E L L E R Y',462,321,298,47,'#f7e7a3'],['MG Road, Kasaragod',920,352,227,24,'#eeeccc'],['nj',563,91,53,54,'#dedaae']],'<rect x="14" y="10" width="1172" height="362" rx="14" stroke="#b5b798" stroke-width="7" fill="none"/><circle cx="590" cy="64" r="43" stroke="#efedba" stroke-width="5" fill="none"/>')

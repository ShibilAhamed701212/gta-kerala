const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('Medica','#4493d4',[['MEDICA',68,225,460,160],['✚',530,230,142,165,'#42bc54'],['MEDICAL',675,225,473,160],['മെഡിക്ക മെഡിക്കൽ',300,356,600,54,'#37558a']],'<rect y="282" width="1200" height="102" fill="#eee"/>')
sign('Brothers','#eeefee',[['C.K. BROTHERS',40,193,859,165,'#1b1e29'],['M.G. ROAD, KASARAGOD',138,320,637,45,'#151522']],'<path d="M40 234H890" stroke="#292638" stroke-width="20"/>'+['#258fba','#d9793a','#2c3644'].map((c,i)=>`<rect x="${923+i*89}" y="${90+30*i}" width="76" height="149" fill="${c}"/>`).join(''))
sign('CKH','linear-gradient(16deg,#e49f00 43%,#eee 44%)',[['pavan',666,278,244,93,'#bc2023'],['CKH',1010,145,142,96],['STORE',985,232,188,95],['പവൻ',421,101,177,66,'#951921']],'<rect x="955" width="245" height="384" fill="#a1101e"/><path stroke="#fff" stroke-width="5" d="M985 264H1167 M1005 296H1148 M1021 317H1132"/><circle cx="785" cy="230" r="139" fill="white" stroke="#bd2324" stroke-width="16"/>'+[83,234,412].map((x,i)=>`<g transform="translate(${x} ${95+i*20})"><path fill="#e7b513" stroke-width="4" stroke="#ab7519" d="M0 225V68L36 19V0H72V19L111 68V225Z"/><path fill="#bd8222" d="M26 0H82V23H26ZM5 165H105V173H5ZM15 184H92V191H15ZM21 202H93V207H21Z"/><ellipse cx="55" cy="123" rx="50" ry="34" fill="white"/><text x="15" y="130" font-size="30" fill="red">pavan</text></g>`).join(''))

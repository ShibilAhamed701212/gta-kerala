const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('Nav','#b32625',[['navarathna',121,219,962,206,'#ffbb23','Liberation Serif'],['J E W E L L E R S',188,341,837,110]],'<path d="M222 53Q409 93 583 46T995 47" stroke="#ffbf1d" stroke-width="18" fill="none"/>')
sign('Gold','#d8e1d8',[['Ⓟ',485,178,211,163,'#50524d'],['Puthiyapura Gold',48,333,1107,157,'#4d4d46','Liberation Serif',400]])
sign('Ananda','#125093',[['ANANDA',214,143,821,155],['AYURVEDA AUSHADA SHALA',49,225,1105,92],['ആനന്ദ ആയുർവേദ ഔഷധ ശാല',130,304,949,49],['ಆನಂದ ಆಯುರ್ವೇದ ಔಷಧ ಶಾಲಾ',149,360,918,42]],'<path d="M31 35h122v146H31ZM1047 19h111v127h-111Z" fill="#b2d5f1"/>')
sign('Fruit','linear-gradient(115deg,#dad9ab,#d8e5c2)',[['MANGALORE',146,145,902,122,'#cf9869'],['Fruit Stall',300,272,610,126,'#777a50','Liberation Serif'],['WHOLESALE &amp; RETAIL',371,338,491,47,'#606337']],Array.from({length:18},(_,i)=>`<circle cx="${i<7?45+i*22:947+i*9}" cy="${231+111*Math.sin(3.7*i)}" r="38" fill="${['#73baa5','#ebbf52','#c3d674'][i%3]}"/>`).join(''))
sign('Soumya','#dce2d7',[['MEDIMIX',256,112,308,66,'#656960','Liberation Serif'],['MEDIMIX',779,151,247,46,'#687866'],['SOUMYA TRADING CO.',40,337,1121,81]],'<path fill="#38ab86" d="M0 258H1200V384H0Z"/><path fill="#c1d6bd" d="M654 78L1093 64L1105 193L684 220Z"/><path fill="#556560" d="M32 240Q41 145 73 127Q16 24 112 15Q201 41 138 134Q200 152 215 241Z"/><ellipse cx="106" cy="83" rx="46" ry="61" fill="#e0e5d9"/>')
sign('Canara','linear-gradient(163deg,#c6cebd,#f6f4d1,#b0ce72)',[['Canara',562,194,576,165,'#898e49','Liberation Serif'],['ICE CREAM &amp; JUICE',529,298,622,58,'#a6a54f'],['M.G. Road, Kasaragod',572,353,454,39,'#737447']],'<ellipse cx="805" cy="158" rx="327" ry="131" fill="#dddb75"/><path fill="#e6e1ae" d="M67 53H308L241 244H103Z"/><circle cx="124" cy="324" r="66" fill="#bace74"/><circle cx="255" cy="339" r="47" fill="#d9e08a"/>')
sign('Pudi','#a8abac',[['PUDIYAPURA',167,196,918,143,'#deddd1','Liberation Serif'],['M.G. Road, Kasaragod',334,328,510,48]],'<path fill="#77797a" d="M0 32H1200V216H0Z"/><path fill="#dadbcf" d="M0 0H1200V161ZM61 0L206 308L311 316L191 0"/>')
sign('Counter','#664323',[['CANARA',500,234,643,110,'#f4e788'],['Ice Cream Parlor',562,335,556,74]],'<path fill="#efcb96" d="M0 0H1200V103H0Z"/>')
sign('Home','#533758',[["FASHION’S",16,178,1169,158,'#e6dfb3'],['HOUSE HOLDS &amp; GIFTS',175,269,976,86]],'<path fill="#7fbeca" d="M231 285h208v81H231ZM800 299h78v68H800Z"/>')

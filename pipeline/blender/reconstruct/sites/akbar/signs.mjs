const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('Money','#b82a30',[['MONEY EXCHANGE',120,161,978,138,'#f3e6d4','Liberation Serif'],['വിദേശ കറൻസി വിനിമയം',40,318,1112,129]])
sign('BannerPrint','linear-gradient(120deg,#61949e,#96bec1) ',[['F Com',81,376,1031,330,'#c5cdbd','Liberation Serif',400]],'<path stroke="#a5c4c1" stroke-width="9" fill="none" d="M0 0L258 383L90 21L1066 350L1200 0"/>')
sign('Iata','#d0383d',[['IATA',147,354,909,139,'#164684']],'<circle fill="#205d99" cx="600" cy="111" r="106"/><path fill="none" stroke="#96dbe7" stroke-width="9" d="M496 86H705M496 139H705M600 5V213M600 5Q444 115 600 213Q756 115 600 5"/>'+[0,1,2].map(i=>`<path d="M${71+96*i} ${88+i*34}H481 M721 ${88+i*34}H${1129-i*96}" stroke="#85c2de" stroke-width="24"/>`).join(''))
sign('Flight','linear-gradient(#882523,#bd4934)',[['Akbar Travels of India',65,61,1067,51,'#ffefe4','Liberation Serif']],'<path fill="#b1c9d1" d="M0 387L175 305L652 268L826 130L914 128L839 263L1105 221Q1280 212 1104 270L796 323L686 382L627 361L172 367Z"/><path fill="#235976" d="M830 76h287v117H830Z"/>')
sign('Fares','linear-gradient(#7d2923,#71a6bf)',[['LOWEST',84,75,993,87],['AIRFARES',98,139,952,74]],Array.from({length:22},(_,i)=>`<rect fill="#275268" x="${i*55}" y="${241+Math.sin(i*3.9)*52}" width="51" height="200"/>`).join(''))
sign('Carriers','#cac5b3',[],Array.from({length:20},(_,i)=>`<g transform="translate(${i%4*300} ${Math.floor(i/4)*77})"><rect stroke="#746964" fill="none" width="300" height="77"/><path fill="${['#923f35','#404762','#52786a'][i%3]}" d="M31 60L99 12L87 61Z"/><path stroke="#504033" stroke-width="8" d="M111 42H244M114 53H213"/></g>`).join(''))
sign('Notice','#8b2221',[['FIRST FLOOR',103,152,982,129],['Akbar Travels',100,305,1000,97,'#efd7b7','Liberation Serif']])
sign('JetTag','#1d2226',[['international',16,316,1168,373]])
sign('Tours','linear-gradient(#003467,#73a2c8,#c6c3a5)',[['TOURS & TRAVELS',65,310,1061,58]],'<path fill="#2c445d" d="M0 263L470 81L611 153L741 73L1200 251Z"/>')

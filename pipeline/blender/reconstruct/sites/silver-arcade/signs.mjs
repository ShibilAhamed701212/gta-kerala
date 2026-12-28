const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
const navy='#152162', burg='#774250', sky='#529ac1', milk='#f5f1f1'
sign('Bank',burg,[['1',33,207,73,188,'#f87e63'],['KERALA',112,191,147,65],['BANK',113,257,104,65],['Kerala State Co-operative Bank',57,316,219,35],['കേരള ബാങ്ക്',626,119,270,70],['KERALA STATE CO-OPERATIVE BANK',349,217,667,81],['കേരള സംസ്ഥാന സഹകരണ ബാങ്ക്',407,289,551,58],['Kasaragod Branch',805,349,194,36]])
sign('Lottery','#ffce04',[['LOTTERY',158,227,884,221,'#ac151e'],['RETAIL COUNTER',150,313,882,72,'#25222d']])
sign('Malabar','#e6eee5',[['മലബാർ',167,159,826,145,'#c52232'],['ലോട്ടറി ഏജൻസീസ്',205,251,784,70,'#fdd02e'],['കണ്ണൂർ  |  തളശ്ശേരി  |  കാഞ്ഞങ്ങാട്',217,333,752,51,navy]],'<rect x="175" y="176" width="850" height="97" fill="#008aca"/><rect x="175" y="286" width="850" height="65" fill="#ffcf31"/>')
sign('Tickets','#f5a719',[['MALABAR',42,150,436,120,navy],['മലബാർ',627,153,531,117,navy],['LOTTERY',86,292,351,102,burg]])
function bowls(x,y){
 return ['#bd699a','#257abc','#d68298','#3678ac','#b1c8c7','#d27592','#6b9ed6','#d0d8e1'].map((c,i)=>`<g transform="translate(${x+i%3*95-i*6} ${y+Math.floor(i/3)*83})"><path d="M0 0L18 89H104L119 0Z" fill="${c}" stroke="white"/><ellipse cx="59" rx="60" ry="23" fill="${c}" stroke="white" stroke-width="4"/></g>`).join('')
}
for(const key of ['Kamaliya','Gem']){
 const gem=key==='Gem'
 sign(key,milk,[...(gem?[['GEMPLAST',205,175,633,165,'#cb4484']]:[]),['THE REAL GEM IN PLASTIC',309,241,411,54,'#17161b'],['KAMALIYA AGENCIES',199,356,657,105,navy]],bowls(912,70))
}
sign('Pans','#aaaec3',[],[0,1,2].map(i=>`<ellipse cx="600" cy="${105+i*104}" rx="519" ry="80" fill="#3a4664" stroke="white" stroke-width="16"/>`).join(''))
sign('Bismillah','linear-gradient(167deg,#0369aa,#144585 38%,#edecff 57%,#024887 75%)',[['BISMILLAH DRESS LAND',105,196,991,155],['COTTON CHURIDAR MATERIALS  •  READYMADE GARMENTS',104,253,997,36],['M.G. Road, Kasaragod',871,345,277,29]])
sign('Shoes','#f8f8fa',[['GLOBAL SHOES',72,238,1080,173,navy],['WHOLESALE SUPPLIER OF FANCY CHAPPALS & SHOES',100,306,995,52],['SILVER ARCADE, M.G. ROAD, KASARAGOD',230,359,771,31,navy]],'<rect y="250" width="1200" height="72" fill="#c12226"/>')
sign('Santhwanam','#c0c5b5',[['✚ SANTHWANAM ELECTRICIAN KOOTTAYMA',40,248,1121,216,'#121826'],['OLD BUS STAND     M.G. ROAD     KASARAGOD',354,340,483,63,'#434142']])
sign('General','linear-gradient(white 88%,#28bada 88%)',[['MNZ',416,156,383,158,'#00a0c9'],['MNZ GENERAL TRADING',69,303,1060,118,sky]])
sign('Design','#e2edec',[['Design',204,233,633,189,'#667582','Liberation Sans',400],['Print   Mementos   Gifts   Frames   Trophy',198,343,849,53,'#697982']],'<path d="M0 0H154V384H0 M1073 0H1200V384H1073" fill="#788a9d"/>')
sign('Cards',sky,[['◎',56,280,205,275],['GLOBAL',412,153,471,122],['CARDS & BADGES',330,269,709,89],['SILVER ARCADE    •    KASARAGOD',122,351,572,35]])
sign('YouMe','linear-gradient(#e0eff1 88%,#40c2d9 88%)',[['♧ YouMe',166,217,870,198,'#41b6cf'],['Surprise Gift',585,290,433,66,'#515973']])
sign('ToolsList','#e6e6ed',[['Mr.Light',99,33,992,32],['TOTAL',133,60,939,22,navy]],'<rect width="1200" height="42" fill="red"/>'+Array.from({length:9},(_,i)=>`<path d="M218 ${76+i*33}h654v13H600v12H380v-12H218Z" fill="#245286"/>`).join(''))
sign('Mr','#ba1820',[['Ⓜ Light',98,258,987,219],['LIGHTS YOUR LIFE',467,340,609,49]])
sign('Goldmedal','#ca4944',[['◩ Goldmedal',76,257,1064,195],['SWITCHES & SYSTEMS',299,348,684,58]])
sign('Banner','#a2d6dd',[['TROPHY   MEMENTO   AWARDS   FRAMES   GIFTS   ARTICLES',43,63,904,55],['EM     TO    | Design',152,291,984,188,sky]])
sign('Cookware','#eee6d8',[],Array.from({length:6},(_,i)=>`<g transform="translate(${200*i},0)">
<path fill="${['#ccb89d','#a8271d','#ae3224','#e5d3c3','#a62423','#bb4935'][i]}" d="M0 0H197V384H0Z"/>
<path fill="#f1eddd" d="M14 73H179V313H14Z"/>
<path stroke="#d7bd96" stroke-width="13" d="M19 34H139M23 346H164"/>
<path fill="${i%2?'#8a2e27':'#4d525c'}" d="M40 148H160L148 271H55ZM28 142Q91 69 166 142Z"/>
<path stroke="#31343a" stroke-width="13" d="M17 163H59M138 163H184M89 99H110"/>
<path stroke="#c9c6b9" stroke-width="6" d="M67 161L75 241M87 161L92 241"/></g>`).join(''))

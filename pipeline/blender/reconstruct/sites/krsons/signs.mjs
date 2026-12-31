const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('kr','#4a5052',[['KR',40,216,129,96,'#f6bd12']],'<circle cx="105" cy="181" r="97" fill="#1a2426" stroke="#288779" stroke-width="8"/><path d="M22 228Q89 166 179 231Q87 209 22 228" fill="#71ab49"/>')
sign('med','#184684',[['MADEENA',347,123,821,111],['MEDICALS',352,220,820,100],['മദീന മെഡിക്കൽസ്',348,318,807,82,'#e4d653','Noto Sans Malayalam'],['MG ROAD KASARAGOD',484,366,606,37]],'<path fill="#eee" d="M0 0H390L276 384H0Z"/><g transform="rotate(-33 149 170)"><rect x="41" y="122" width="245" height="92" rx="46" fill="#993333"/><path d="M160 122h70a46 46 0 0 1 0 92h-70Z" fill="#a3baca"/></g><circle cx="347" cy="72" r="63" fill="#127846"/><path d="M347 29v85M304 72h85" stroke="white" stroke-width="23"/>')
sign('th','#098253',[['THAHIRA',26,148,650,122],['MEDICALS',708,148,478,102],['താഹിറ മെഡിക്കൽസ്',42,291,1093,115,'white','Noto Sans Malayalam'],['M.G. ROAD   KASARAGOD',69,369,650,34,'#206454']],'<path d="M0 322H1200V384H0Z" fill="white"/><circle cx="697" cy="99" r="45" stroke="white" fill="#087441"/><path stroke="#fff" stroke-width="13" d="M697 64v70M663 99h68"/>')
sign('suit','#097896',[['SUIT WELL',44,221,938,190],['TAILORS',520,355,426,117]],'<path d="M1000 0H1200L1100 384H909Z" fill="#ede9db"/><path d="M1011 340L1043 118L1087 83L1109 122L1111 342Z" fill="#233a4b"/>')
sign('key','#ece2cf',[['KM',100,148,134,80,'#247683'],['KeyeM',310,194,867,173,'#d67a37'],['STORES',556,307,600,108,'#24496c'],['HOME APPLIANCES',548,367,610,41,'#97362a']],'<circle cx="166" cy="116" r="88" fill="none" stroke="#268089" stroke-width="9"/><path d="M50 363V234H154V363M179 363V280H248V363M283 363V217H370V363" fill="#46899c"/>')
sign('ar','#c7c6b7',[['A.R',414,183,489,170,'#477676'],['SNUFF MERCHANT',87,338,1067,106,'#887045']])
sign('old','#ad7758',[['K R &amp; SONS',354,280,580,202,'#5d4239']],'<path fill="#638050" d="M0 45H1200V130H0Z M0 256H1200V384H0Z"/>')
sign('counter','#e1ece8',[['MADEENA MEDICALS',30,254,1134,196,'#1e5369']])
sign('tailor','#eeecda',[['SUIT WELL',51,162,1096,146,'#ae5742'],['TAILORS',84,345,1044,160,'#386a85']])

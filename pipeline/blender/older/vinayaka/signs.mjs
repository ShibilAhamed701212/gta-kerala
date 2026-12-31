const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('vin','#b35b58',[['916 GOLD',295,71,320,63,'#f5d588'],['Vinayaka',70,208,760,143,'#f1d28a','Liberation Serif'],['JEWELLERY',69,321,763,116,'#f9ebe3','Liberation Serif']],'<path d="M832 370L930 88L1021 48L1133 131L1181 370Z" fill="#784344"/><path fill="#eccb72" d="M918 137Q1017 489 1119 137L1096 310L1020 370L913 271Z"/><path stroke="#f5d193" fill="none" stroke-width="7" d="M45 26H1150V359H45Z"/>')
sign('tail','#231e23',[['DIFFERENT',37,137,797,124,'#f8e3b6'],['TAILOR',162,266,591,126]],'<path fill="#a72724" d="M26 287H784V369H26Z"/><path fill="#eae8e7" d="M825 0H1200V384H810Z"/><path fill="#201d30" d="M843 384L855 71L941 19L1012 199L1085 19L1164 75L1180 384Z"/><path fill="#812631" d="M1012 199L980 77L1010 25L1038 71Z"/>')
sign('script','#40373c',[['വിനായക ജ്വല്ലറി',48,163,1104,156,'#ffe67d','Noto Sans Malayalam'],['സ്വർണ്ണം വെള്ളി ആഭരണങ്ങൾ',39,309,1111,92,'#f3ebdf','Noto Sans Malayalam']])

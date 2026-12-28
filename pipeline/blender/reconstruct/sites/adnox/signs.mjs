const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('Flag','#a91f2c',[['CROWN DESIGN',49,251,1101,87],['♛',425,148,350,145,'gold','DejaVu Sans']],'<path stroke="#ffc681" d="M0 331H1200" stroke-width="9"/>')
sign('Pylon','#272730',[['ANTIQUE',393,329,416,48],['GOLD & DIAMONDS',396,367,408,29]],'<path d="M451 173H755M614 261A150 97 0 1 0 579 261M542 68L574 29H644L678 68" stroke="#fcfcff" stroke-width="23" fill="none"/>')
sign('Poster','#dfc443',[], '<path d="M811 49h300M773 86h340M758 129h356" stroke="#373334" stroke-width="13"/><path stroke="#2a2430" stroke-width="34" fill="none" d="M160 255l195-94 250 80-211-119-130 116Z"/><circle cx="175" cy="262" r="74"/><circle cx="612" cy="262" r="74"/>')
sign('Zeiko','#1f2128',[['ZEIKO T',45,306,1095,271]])
sign('SaleReturn','#17161a',[['BIG',35,318,423,300,'#c51620'],['SALE',493,318,671,300]])

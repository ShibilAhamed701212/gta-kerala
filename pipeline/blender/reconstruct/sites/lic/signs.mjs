const S={}
function sign(key,bg,rows,art=''){
const content=rows.map(([s,x,y,w,h,c='white',f='Liberation Sans',weight=800])=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${h}" font-weight="${weight}" fill="${c}" textLength="${w}" lengthAdjust="spacingAndGlyphs">${s}</text>`).join('')
S[key]=[1200,384,'background:'+bg,`<svg width="1200" height="384">${art}${content}</svg>`]
}
export default S
sign('logo','#213e69',[['LIC',543,189,603,173,'#172e56'],['ലൈഫ് ഇൻഷുറൻസ് കോർപ്പറേഷൻ ഓഫ് ഇന്ത്യ',35,259,1106,28,'white','Noto Sans Malayalam'],['भारतीय जीवन बीमा निगम',45,307,1100,42,'white','Noto Sans Devanagari'],['LIFE INSURANCE CORPORATION OF INDIA',30,344,1140,28]],'<path fill="#e4a642" d="M494 0H1200V213H494Z"/><ellipse cx="244" cy="102" rx="152" ry="83" stroke="white" fill="none" stroke-width="6"/><path fill="white" d="M218 157Q94 115 157 50L173 98L218 117L264 117L315 98L330 50Q389 115 275 157ZM211 114L193 88H293L270 114ZM243 42Q192 90 249 85Q279 85 243 42"/><path d="M0 214H1200M0 355H1200" stroke="white" stroke-width="5"/>')
sign('notice','#cdc9c0',[['LIC',950,257,199,154,'#86867a']],'<path d="M144 67H614V305H144Z" fill="#468396"/><path stroke="white" stroke-width="13" d="M163 144H579 M191 219H564"/>')

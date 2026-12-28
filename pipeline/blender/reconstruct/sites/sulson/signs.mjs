// Hand-set print. All dimensions in the board's own pixel coordinates.
const at=(x,y,font,text,style='')=>`<div style="position:absolute;left:${x}px;top:${y}px;font:${font};${style}">${text}</div>`
const line=(y,size,text,style='')=>at(0,y,'bold '+size+'px Liberation Sans',text,'text-align:center;width:100%;'+style)
// Poster figures have blank faces. The clothes and limbs are SVG silhouettes.
const person=(x,y,s,shirt,pants,angle=0)=>`<svg width="250" height="600" style="position:absolute;left:${x}px;top:${y}px;transform-origin:top center;transform:scale(${s}) rotate(${angle}deg)">
<ellipse cx="124" cy="63" rx="42" ry="54" fill="#b89171"/><path d="M82 84Q52 3 125 4T163 92L146 36 91 49Z" fill="#473a31"/>
<path d="M78 142L39 285 34 371 M175 143L215 295 217 369" stroke="#bb906a" fill="none" stroke-width="24"/>
<path fill="${pants}" d="M64 287H185L213 561H145L118 352 98 561H36Z"/>
<path fill="${shirt}" d="M94 100Q126 134 149 100L185 114 206 175 182 181 190 305Q110 315 58 299L68 180 42 171 65 115Z"/>
<path d="M65 219Q135 197 179 221M62 244Q122 229 179 245" stroke="#ffffff4a" stroke-width="13" fill="none"/></svg>`
const star=line(22,52,'V<br>V STAR','color:#a1493b;line-height:1')
const band=at(0,245,'italic 42px serif','Just right for Me','color:white;width:100%;text-align:center')
export default {
 kids:[900,630,'background:linear-gradient(95deg,#3692bd 48%,#b6d7df 49%)',star+person(36,130,.84,'#67be77','#145463',13)+person(202,130,.86,'#b25270','#26477f',-15)+person(530,267,.58,'#deb140','#2f4571',-17)+person(662,269,.61,'#f5e787','#d1af67',8)+band],
 women:[980,630,'background:linear-gradient(90deg,transparent 52%,#a9d2df 53%),linear-gradient(#b6d9e5 47%,#9cc75d 58%,#638932 85%,#d9e1c8 94%)',star+person(192,233,.8,'#8aacc3','#9aabb2',-12)+person(575,76,1.22,'#f5f1e7','#232630',4)+band],
 fresh:[900,630,'background:linear-gradient(90deg,#2e6a9f 49%,#c8dce6 53%);color:white',at(550,46,'italic bold 58px serif','VIP Fresh')+`<svg width="900" height="600"><path fill="#d0e3e2" d="M83 92H145Q184 247 268 92H320L367 390H86Z"/><path fill="#3471aa" d="M581 288L793 284 833 467H719L691 388 670 468H538Z"/></svg>`+at(122,213,'900 70px/.9 sans-serif','QUICK<br>DRY','color:#28679d')+at(39,450,'bold italic 82px serif','VIP Fresh','color:#dae077')]
}

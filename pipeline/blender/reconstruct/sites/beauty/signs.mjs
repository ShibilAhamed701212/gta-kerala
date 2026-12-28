// Hand-set print. All dimensions in the board's own pixel coordinates.
const at=(x,y,font,text,style='')=>`<div style="position:absolute;left:${x}px;top:${y}px;font:${font};${style}">${text}</div>`
const line=(y,size,text,style='')=>at(0,y,'bold '+size+'px Liberation Sans',text,'text-align:center;width:100%;'+style)
const logo='<svg width="400" height="400" viewBox="0 0 400 400"><rect x="18" y="18" width="364" height="364" fill="none" stroke="#ddd" stroke-width="9"/><path fill="none" stroke="#9f3d56" stroke-width="34" d="M68 65V169Q68 267 190 267Q283 153 148 117V242M311 181V134Q159 130 159 228Q159 311 330 310"/></svg>'
const people=Array.from({length:7},(_,i)=>'<g transform="translate('+(i<4?80+i*68:879+(i-4)*69)+' '+(55-13*(i%3))+')"><ellipse cy="121" rx="35" ry="48" fill="#383739"/><ellipse cy="116" rx="24" ry="32" fill="#ccaa97"/><path fill="'+['#f6ede3','#637aa1','#739789'][i%3]+'" d="M-47 266L-36 162Q0 138 36 162L50 266Z"/></g>').join('')
const print=(offset)=>[1000,365,'background:#e9d7be','<svg width="1000" height="365">'+[0,1,2,3,4,5].map((i)=>'<g transform="translate('+(i%3*333)+' '+Math.floor(i/3)*181+')"><rect width="330" height="28" fill="'+['#893d3b','#254963','#547052'][(i+offset)%3]+'"/><path d="M20 60Q167 120 311 54Q230 249 20 60" fill="#b57064"/>'+Array.from({length:9},(_,k)=>'<rect x="'+(57+24*k)+'" y="'+(79+25*Math.sin(k*.39))+'" width="22" height="32" rx="7" fill="#f8eed7"/>').join('')+(offset?'':'<path d="M65 100Q154 154 255 101" fill="none" stroke="#776b59" stroke-width="6"/>')+'</g>').join('')+'</svg>']
export default {
badge:[400,400,'background:#21232d',logo],
small:[1400,154,'background:#88a8b6;color:#fbf3de',line(-6,122,'Beauty　◩　Centre')],
tooth:[360,300,'background:#2b3342','<svg width="360" height="300"><path fill="#e7dabc" stroke="#b2b2a9" stroke-width="9" d="M180 44Q23 10 98 148Q142 346 167 216Q182 173 198 216Q224 343 262 148Q344 9 180 44"/><path d="M12 243Q28 159 349 47" fill="none" stroke="#48938a" stroke-width="18"/></svg>'],
braces:print(0),smile:print(1),
college:[1160,316,'background:linear-gradient(#de9684 38%,#a9def8 38% 59%,#61b594 59%);color:white',line(3,74,'AMRUTHA COLLEGE','font-family:Liberation Serif')+line(81,30,'KASARAGOD')+line(124,47,'LEADER ENTERPRISE','color:#245588')+line(194,27,'ONLINE SERVICE')+'<svg width="1160" height="316">'+people+'</svg>'],
duck:[370,622,'background:linear-gradient(120deg,#d7684c 52%,#e6c43b 52%);color:white',line(106,33,'DRC')+line(147,54,'Duckback')+'<svg width="370" height="622"><ellipse cx="202" cy="264" rx="34" ry="48" fill="#a87853"/><path fill="#303a50" d="M90 480L143 318H245L298 470L244 449V578H148V450Z"/></svg>'],
awning:[1270,105,'background:#e9e7df;color:#5d5855',line(0,94,'CASROD DENTAL CLINIC')]
}

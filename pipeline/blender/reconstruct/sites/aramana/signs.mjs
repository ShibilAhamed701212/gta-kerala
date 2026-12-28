// Hand-set print. All dimensions in the board's own pixel coordinates.
const at=(x,y,font,text,style='')=>`<div style="position:absolute;left:${x}px;top:${y}px;font:${font};${style}">${text}</div>`
const line=(y,size,text,style='')=>at(0,y,'bold '+size+'px Liberation Sans',text,'text-align:center;width:100%;'+style)
const block=(x,w,bg,html)=>at(x,110,'bold 30px sans-serif',html,'width:'+w+'px;height:335px;background:'+bg)
export default {
services:[1800,445,'background:#1e2229;color:white',line(12,81,'PENTA SQUARE COMPUTER EDUCATION','font-family:Liberation Serif')+
 block(0,432,'#dddfe1',line(96,23,'Common Service Centre','color:#234')+line(192,71,'CSC','color:#21334a'))+
 block(432,680,'#357ac1',line(84,56,'AKSHAYA ⓔ CENTRE')+line(190,25,'അക്ഷയ സേവന കേന്ദ്രം　 ಜನಸೇವಾ ಕೇಂದ್ರ')+line(251,18,'NEW BUSSTAND & OLD BUS STAND · KASARAGOD'))+
 block(1112,223,'#242741',line(30,77,'ⓔ','color:#65b1ee')+line(153,34,'കേന്ദ്രം')+line(250,15,'COMMON SERVICE CENTRE'))+
 block(1335,465,'#eee',line(16,122,'◉','color:#ac4643')+line(144,44,'आधार','color:#962722')+line(240,29,'AADHAAR SEVA KENDRA','color:#333'))],
tailor:[1600,300,'background:#eeeee9;color:#282f33',at(97,140,'bold 56px Liberation Serif','DRESS CODE','color:#a45056')+at(201,202,'bold 37px sans-serif','TAILORING')+line(15,155,'TOP','color:#328b95')+line(171,73,'Fashion','font-style:italic')+at(1190,76,'bold 36px sans-serif','READYMADE<br>STICHING<br>SHOES')],
date:[600,110,'background:#26303a;color:#d9dfdc',line(4,89,'SINCE 1996')],
arha:[540,580,'background:#eee;color:#9b3035',line(85,103,'ARHA')+line(245,27,'JEWELLERY')+'<svg width="540" height="580"><circle cx="444" cy="205" r="39" fill="#ad8561"/><path fill="#9b323a" d="M350 570L400 266Q450 221 489 256L540 570Z"/></svg>'],
toys:[1200,154,'background:#202547;color:#eee',line(31,67,'പൂക്കട KITCHEN PLASTICS & TOYS')],
hotel:[510,195,'background:#5b191a;color:white',line(17,69,'HOTEL')+line(91,77,'DARBAR')],
left:[720,145,'background:#242323;color:#eee',line(15,92,'MANAVATTY','font-family:Liberation Serif')]
}

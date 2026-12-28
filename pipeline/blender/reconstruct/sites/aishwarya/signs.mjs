// Hand-set print. All dimensions in the board's own pixel coordinates.
const at=(x,y,font,text,style='')=>`<div style="position:absolute;left:${x}px;top:${y}px;font:${font};${style}">${text}</div>`
const line=(y,size,text,style='')=>at(0,y,'bold '+size+'px Liberation Sans',text,'text-align:center;width:100%;'+style)
const studio = (wide) => [1300,250,'background:linear-gradient(115deg,#d9dee2,#faf9f2);color:#2880b5',
at(22,36,'900 103px Liberation Sans','AISHWARYA','transform:scaleX(1.05);transform-origin:left')+
at(806,125,'bold 101px Liberation Sans','ST<span style="opacity:.15">UDIO</span>')+
(wide?at(25,189,'bold 38px serif','M.G. Road Kasaragod','color:#888'):'')+
'<svg width="1300" height="250"><g opacity=".42" fill="#686266"><ellipse cx="1190" cy="65" rx="42" ry="53"/><path d="M1137 230L1154 122L1233 108L1283 232Z"/><rect x="1110" y="160" width="90" height="55" rx="6"/><circle fill="#eee" cx="1154" cy="186" r="19"/></g></svg>']
const packet = '<svg width="190" height="210"><path fill="#854734" d="M0 0H190L176 128L189 210H0L12 128Z"/><rect x="16" y="8" width="158" height="189" fill="#ede8de"/><text x="35" y="72" font-family="Arial" font-size="46" fill="#264436" font-weight="bold">AVT</text><rect x="24" y="92" width="142" height="18" fill="#953f2b"/></svg>'
const vi=(dark)=>[560,378,'background:'+(dark?'#9e2635':'#b53249')+';color:#ddd',line(0,312,'Vi','letter-spacing:-29px')+at(302,289,'bold 70px sans-serif','●','color:#ffb638')]
export default {
 studio:studio(true),side:studio(false),
 xerox:[820,520,'background:#dce6eb;color:#fff',at(0,28,'51px sans-serif','PASSPORT SIZE PHOTO','background:#448fba;padding:4px 24px')+line(131,63,'PHOTO FRAME')+at(0,239,'bold 60px sans-serif','LAMINATION','background:#367697;padding:18px 54px')+line(371,113,'XEROX','color:#171b1f')],
 tea:[1120,360,'background:linear-gradient(#e8e4da 63%,#bb5130 63% 82%,#dec536 82%);color:#253f37',at(26,7,'italic bold 132px Arial','AVT')+at(39,139,'bold 34px Arial','P R E M I U M','background:#ae4d33;color:white')+at(46,183,'bold 30px Arial','CTC DUST TEA')+at(909,6,'22px serif',packet)+line(237,32,'ഏറ്റവും കടുപ്പമുള്ള ചായ. സ്ട്രോങ്ങായി.','color:white')+line(294,59,'CHEMNAD TRADERS','color:#211913')+'<svg width="910" height="220"><circle cx="714" cy="61" r="38" fill="#a3775d"/><path d="M620 220L661 108H756L833 220Z" fill="#b38143"/><circle cx="595" cy="92" r="31" fill="#bda080"/><path d="M543 220L553 132H632L688 220Z" fill="#dfded8"/></svg>'],
 traders:[1170,332,'background:linear-gradient(96deg,#e6ded5 38%,#d3a445 38.4%,#9d3733 39%);color:white',at(104,42,'22px Arial',packet)+at(565,29,'bold 34px sans-serif','ഏറ്റവും കടുപ്പമുള്ള ചായ.')+at(609,75,'bold 33px sans-serif','സ്ട്രോങ്ങായി.')+at(481,129,'bold 87px Arial','CHEMNAD TRADERS','transform-origin:left;transform:scaleX(.736)')+at(488,284,'bold 23px Arial','M.G. ROAD, KASARAGOD')],
 pumps:[760,520,'background:linear-gradient(#bdd353 78%,#242328 78%);color:#263525',at(21,17,'bold 38px Arial','KIRLOSKAR BROTHERS LIMITED')+at(27,70,'29px Arial','A Kirloskar Group Company')+line(427,29,'M/s. എ കെ ബ്രദേഴ്സ്　　 M/s. A.K. Brothers','color:white')+'<svg width="760" height="398"><g fill="#373678"><rect x="339" y="163" width="34" height="229"/>'+[50,187,407,597].map(x=>'<g transform="translate('+x+' 275)"><rect width="107" height="72" rx="8"/><rect x="41" y="-28" width="23" height="45"/><circle fill="#524e96" cx="18" cy="39" r="36"/></g>').join('')+'</g></svg>'],
 supernet:[560,720,'background:linear-gradient(#a93635 86%,#cfcbc6 86%);color:#eee',at(41,121,'48px Arial','Vodafone')+at(38,208,'bold 69px Arial','SuperNet')+at(386,164,'bold 69px Arial','4G','border:6px solid #782a34;border-radius:50%;padding:20px 8px')+line(641,41,'MOBILE CENTRE','color:#222')],
 vi:vi(false),farvi:vi(true),
 phone:[974,266,'background:#24266b;color:#eee',line(49,118,'PHONE ZONE')],
 vivo:[540,379,'background:#344887;color:#b1b8cb',line(83,169,'vivo')],
 ali:[992,184,'background:#87756a;color:#4e2620',at(120,12,'bold 145px serif','Ali')+at(665,25,'70px sans-serif','അലി','background:#34665f;color:#eee')],
 smart:[1000,249,'background:#151320;color:#f74940',line(1,114,'SMART CITY')+line(139,88,'ACCESSORIES','color:white')]
}

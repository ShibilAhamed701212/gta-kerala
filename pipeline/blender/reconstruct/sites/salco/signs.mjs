// Hand-set print. All dimensions in the board's own pixel coordinates.
const at=(x,y,font,text,style='')=>`<div style="position:absolute;left:${x}px;top:${y}px;font:${font};${style}">${text}</div>`
const line=(y,size,text,style='')=>at(0,y,'bold '+size+'px Liberation Sans',text,'text-align:center;width:100%;'+style)
export default {
 tag:[1230,131,'background:#e9e8dd;color:#363533',line(9,96,'FOOTWEARS & BAGS')],
 man:[1500,261,'background:#181619;color:#c1c8da',at(99,15,'italic 175px serif','M')+at(302,4,'bold 166px serif','MANAVATTY')+at(947,185,'52px serif','I M I T A T I O N')],
 den:[1460,317,'background:#998779;color:#883627',at(93,37,'149px serif','◉','color:#252222')+at(320,28,'bold 166px serif','','transform:scaleX(.71);transform-origin:left')+at(927,109,'bold 88px serif','JEWELLERY','color:#1b492d;transform:scaleX(.87);transform-origin:left')]
}

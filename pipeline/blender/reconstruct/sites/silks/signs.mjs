// Hand-set print. All dimensions in the board's own pixel coordinates.
const at=(x,y,font,text,style='')=>`<div style="position:absolute;left:${x}px;top:${y}px;font:${font};${style}">${text}</div>`
const line=(y,size,text,style='')=>at(0,y,'bold '+size+'px Liberation Sans',text,'text-align:center;width:100%;'+style)
export default {sale:[468,160,'background:#c8543d;color:white',at(14,34,'bold 78px sans-serif','ONLY')+at(242,20,'bold 99px sans-serif','₹350','color:#ffe45f')]} 

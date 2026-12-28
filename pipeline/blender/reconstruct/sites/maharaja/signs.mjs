const block=(w,h,text,size,style='background:#a53335;color:white')=>[w,h,style,`<div style="font:bold ${size}px/${h}px Liberation Sans;text-align:center">${text}</div>`]
const upright=text=>[150,600,'background:#3d3944;color:#ecdfbf',`<div style="font:bold 50px/1.2 sans-serif;text-align:center;padding-top:45px">${[...text].join('<br>')}</div>`]
export default {
 net:block(580,170,'INTERNET',100), cafe:block(500,160,'CAFE',95),
 xerox:upright('XEROX'),facebook:upright('FACEBOOK'),
 self:[800,400,'background:#e3e0dc;color:#363139',`<div style="position:absolute;left:40px;top:100px;color:#254674;font:italic 900 150px sans-serif">S</div><div style="margin:65px 0 0 184px;font:148px serif">SELF</div><div style="margin-left:190px;font:bold 40px serif">Growth Nidhi Ltd</div>`],
 office:[460,360,'background:#34363a;border:10px solid #eee',`<div style="height:80px;background:#dbd5c9"></div><div style="margin:16px 45px;height:202px;background:repeating-linear-gradient(#b3b0ab 0 9px,transparent 10px 25px)"></div>`],
 tailor:[1060,300,'background:#deddda;color:#302f3b',`<div style="text-align:center;font:bold 76px/.9 Liberation Sans;transform:rotate(-6deg);padding:16px">WORLD<br>　FASHION<br><small>　　　　 TAILORS</small></div><div style="background:#26283b;color:white;text-align:center;font:bold 40px sans-serif;margin:0 300px">LADIES TAILORING</div>`],
 faded:[1420,144,'background:linear-gradient(95deg,#e1dfe4,#edeaeb,#dddce4)',`<div style="margin:14px;border:3px solid #dad9df;height:110px"></div>`],
 strip:block(1520,80,'MAHARAJA　　 TEXTILE SUPER MARKET',50,'background:#201f23;color:#962d2d'),
 side:block(920,320,'MAHARAJA',123,'background:#6a3132;color:#ebded3')
}

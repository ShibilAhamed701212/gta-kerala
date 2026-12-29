const S={}
export default S
// Simplified enamel mascot. Two-tone silhouette with raised hands and crossed ankles.
function emblem(bg){
 return [480,560,'background:'+bg,`<svg width="480" height="560" fill="#e2e9e6" stroke="#172530" stroke-width="6" stroke-linejoin="round">
 <path d="M198 328L242 438L196 470L213 496L279 453L243 325Z M240 340L278 487L265 506L280 524L315 500L281 340Z"/>
 <path d="M164 235L44 103L23 103L9 79L50 88L51 74L66 96L209 188L286 186L403 49L407 33L418 43L462 27L447 54L422 63Q305 211 288 296L141 273Z"/>
 <path fill="#243242" stroke="#a5b7bb" d="M143 261L287 290L294 373L217 362L215 332L202 357L130 328Z"/>
 <ellipse cx="221" cy="158" rx="69" ry="77"/>
 <path d="M150 143Q169 53 250 96Q300 113 277 148L238 107L242 125L193 115Z" fill="#172530"/>
 <circle cx="196" cy="154" r="5"/><circle cx="243" cy="148" r="5"/>
 <path fill="none" d="M194 184Q228 215 253 171 M220 152L212 168L223 168 M170 221Q229 287 269 207"/>
 </svg>`]
}
S.Boy=emblem('#142632')
S.Crown=emblem('#e7b536')
S.Band=[768,180,'background:#eadba2;text-align:center;font:italic bold 112px/172px Liberation Serif;color:#332723','JEWELLERS']

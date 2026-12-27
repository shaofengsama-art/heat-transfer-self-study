"""正文中的量值与常用单位保持同一行，不改 MathML、样式、脚本和标签。"""
import re
skip=re.compile(r'(<(?:script|style|math)\b[^>]*>.*?</(?:script|style|math)>|<[^>]+>)',re.S)
# 单位写法与正文、行内数学式、图注及短片的同步字幕共用。先匹配复合单位。
physical_unit=(
 r'(?:W·μm⁴/m²|W·m²|[μm]?m·K|[mk]?Wh|J·K|J/\(mol·K\)|J/\(m²·K·√s\)|(?:mm|K)/√s|m²/m³|cm⁻¹|kg/\(m·s\)|kg/m|Pa/K|mol/m⁴|mmol|mg'
 r'|(?:k?g|m?mol)/\(m²·s\)|(?:kg|g|J|C)/mol|K/kW|K/m|W·K/m³|kg/\(m²·s\)|A/m²|[μmkMG]?W/\((?:m[²³]?·K[²³⁴]?|m²·μm|m²·sr)\)|[kM]?J/\((?:kg|m[²³])·K\)|(?:kg|mol)/\(m²·s\)'
 r'|[μmkMG]?W/(?:c?m[²³]?|K|s)|k?W·(?:min|h|K)|[kM]?J/(?:kg|m[²³]?|K|s)|J·s'
 r'|K/(?:[cm]?m²?|W|s|min)|m²·K/W|m⁻[¹²]|s⁻¹|K⁻¹|μm·K|[μmck]?m[²³]?/(?:s[²³]?|min|h)'
 r'|(?:kg|g|L|mol)/(?:m³|s|min|h)|[nμmck]?m[²³]?|[μkM]?Pa(?:·s|/m|·m)?|bar(?:·cm)?|°C'
 r'|[μkM]?J|[μmkMG]?W|[nμm]?s|min|mol|kg|g|K|A|V|L|h|Hz|N/m³?|N·m|N|rad|sr)(?![a-zA-Z0-9¹²³⁴⁻/])'
)
unit=re.compile(r'(?<![0-9A-Za-z.])(?:−|[+-])?\d+(?:\.\d+)?(?:×10[⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?[ \xa0]'+physical_unit)
# 防止“Re =”留在上行而数值落到下行。只处理短、无量纲的标量和紧邻符号。
short=r'(?<![0-9a-zA-Z])(?:Re[ₓₗ]?|Pr|Nu[ₓₗ]?|Fo|Bi|Pe|St|Gr|Ra|Sc|Le|Sh|NTU|Ri|Kn) *(?:=|≈|≤|≥|>|<) *[0-9]+(?:\.[0-9]+)?(?:×10[⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+|[⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?(?![0-9a-zA-Z])'
unit=re.compile(short+'|'+unit.pattern)
def groupunits(text):
 chunks=skip.split(text)
 for j in range(0,len(chunks),2):
  chunks[j]=unit.sub(lambda m:'<span class="measureword">'+m.group()+'</span>',chunks[j])
 return ''.join(chunks)

def quantity_script():
 # 替换文字节点而不碰已有标签。图注和字幕在工况变化之后再次排版。
 return r"""
window.fitQuantities=function(root){
 const rx=new RegExp("""+repr(unit.pattern)+r""",'gu')
 let it=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),all=[],t
 while(t=it.nextNode())if(!t.parentElement.closest('svg,math,.measureword'))all.push(t)
 for(const node of all){
  let s=node.data,frag=document.createDocumentFragment(),n=0
  for(const m of s.matchAll(rx)){
    frag.append(s.slice(n,m.index));let span=document.createElement('span')
    span.className='measureword';span.textContent=m[0];frag.append(span)
    n=m.index+m[0].length
  }
  if(n){frag.append(s.slice(n));node.replaceWith(frag)}
 }
}
"""

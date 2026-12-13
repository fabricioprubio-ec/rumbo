// Llena rumbo-template.xlsx con los datos del usuario editando el XML (conserva estilos, gráficos y fórmulas).
const MV='Movimientos!$D$5:$D$20000',MB='Movimientos!$B$5:$B$20000',MC='Movimientos!$C$5:$C$20000',MK='Movimientos!$G$5:$G$20000';
const xe=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const colNum=c=>c.split('').reduce((n,ch)=>n*26+ch.charCodeAt(0)-64,0);
const serial=d=>{const [y,m,dd]=d.split('-').map(Number);return (Date.UTC(y,m-1,dd)-Date.UTC(1899,11,30))/86400000};
function parseSheet(xml){
  const a=xml.indexOf('<sheetData'),b=xml.indexOf('</sheetData>');
  if(a<0)throw new Error('sheetData');
  const openEnd=xml.indexOf('>',a);const selfClose=xml[openEnd-1]==='/';
  const head=xml.slice(0,a),tail=selfClose?xml.slice(openEnd+1):xml.slice(b+'</sheetData>'.length);
  const body=selfClose?'':xml.slice(openEnd+1,b);const rows=new Map();
  const re=/<row\b([^>]*?)(\/>|>([\s\S]*?)<\/row>)/g;let m;
  while((m=re.exec(body))){const attrs=m[1];const r=+/\br="(\d+)"/.exec(attrs)[1];const cells=new Map();
    const inner=m[3]||'';const cre=/<c\b([^>]*?)(\/>|>([\s\S]*?)<\/c>)/g;let c;
    while((c=cre.exec(inner))){const ref=/\br="([A-Z]+)\d+"/.exec(c[1])[1];const s=(/\bs="(\d+)"/.exec(c[1])||[])[1];cells.set(ref,{s,xml:c[0]})}
    rows.set(r,{attrs:attrs.replace(/\s*\bspans="[^"]*"/,''),cells})}
  return {head,tail,rows};
}
function cellXml(ref,s,v){
  const sa=s!==undefined&&s!==null?` s="${s}"`:'';
  if(v===undefined||v===null||v==='')return `<c r="${ref}"${sa}/>`;
  if(typeof v==='object'&&v.f!==undefined)return `<c r="${ref}"${sa}><f>${xe(v.f)}</f></c>`;
  if(typeof v==='number'&&isFinite(v))return `<c r="${ref}"${sa}><v>${v}</v></c>`;
  return `<c r="${ref}"${sa} t="inlineStr"><is><t xml:space="preserve">${xe(v)}</t></is></c>`;
}
function setRow(sh,r,values,patternRow){
  const pat=sh.rows.get(patternRow)||{attrs:` r="${patternRow}"`,cells:new Map()};
  const old=sh.rows.get(r);const cells=new Map(old?old.cells:[]);
  const cols=new Set([...pat.cells.keys(),...Object.keys(values)]);
  for(const col of cols){const s=(pat.cells.get(col)||{}).s??((old&&old.cells.get(col))||{}).s;cells.set(col,{s,xml:cellXml(col+r,s,values[col])})}
  sh.rows.set(r,{attrs:pat.attrs.replace(/\br="\d+"/,`r="${r}"`),cells});
}
function setCell(sh,ref,v){const [,col,r]=/^([A-Z]+)(\d+)$/.exec(ref);const row=sh.rows.get(+r)||{attrs:` r="${r}"`,cells:new Map()};
  const s=(row.cells.get(col)||{}).s;row.cells.set(col,{s,xml:cellXml(ref,s,v)});sh.rows.set(+r,row)}
function buildSheet(sh){
  const rows=[...sh.rows.entries()].sort((a,b)=>a[0]-b[0]).map(([r,row])=>{
    const cs=[...row.cells.entries()].sort((a,b)=>colNum(a[0])-colNum(b[0])).map(x=>x[1].xml).join('');
    return `<row${row.attrs}>${cs}</row>`}).join('');
  return sh.head.replace(/<dimension ref="[^"]*"\/>/,'')+`<sheetData>${rows}</sheetData>`+sh.tail;
}
async function fill(JSZip,templateBuf,D){
  const zip=await JSZip.loadAsync(templateBuf);
  const wbx=await zip.file('xl/workbook.xml').async('string'),rel=await zip.file('xl/_rels/workbook.xml.rels').async('string');
  const path={};for(const m of wbx.matchAll(/<sheet\b[^>]*name="([^"]+)"[^>]*r:id="([^"]+)"/g)){const t=new RegExp(`Id="${m[2]}"[^>]*Target="([^"]+)"|Target="([^"]+)"[^>]*Id="${m[2]}"`).exec(rel);const tg=(t[1]||t[2]).replace(/^\/?xl\//,'');path[m[1]]='xl/'+tg}
  const S={};for(const n in path)S[n]=parseSheet(await zip.file(path[n]).async('string'));
  // Movimientos
  const mv=S.Movimientos,N=D.movs.length,extra=60;
  for(let i=0;i<N+extra;i++){const r=5+i,t=D.movs[i];
    setRow(mv,r,t?{A:serial(t.date),B:t.type,C:t.cat,D:t.amt,E:t.note||'',F:t.mood||'',G:{f:`IF(A${r}="","",YEAR(A${r})*100+MONTH(A${r}))`}}:{G:{f:`IF(A${r}="","",YEAR(A${r})*100+MONTH(A${r}))`}},i%2?6:5)}
  mv.tail=mv.tail.replace(/<autoFilter ref="[^"]*"/,`<autoFilter ref="A4:G${4+N+extra}"`);mv.head=mv.head.replace(/<autoFilter ref="[^"]*"/,`<autoFilter ref="A4:G${4+N+extra}"`);
  // Presupuesto
  const pr=S.Presupuesto,inc=D.incomes.slice(0,20),cats=D.cats.slice(0,100),PN=Math.max(1,inc.length,cats.length);
  for(let i=0;i<PN;i++){const a=inc[i],c=cats[i];const v={};
    if(a){v.B=a.name;v.C=a.kind;v.D=a.amt}
    if(c){v.F=c.name;v.G=c.tipo;v.H=c.grupo;v.I=c.amt||0}
    setRow(pr,8+i,v,8)}
  // Mes: tabla de categorías
  const ms=S.Mes,CN=Math.max(1,cats.length);
  for(let i=0;i<CN;i++){const r=24+i,c=cats[i];const M=`MATCH($B${r},Presupuesto!$F$8:$F$107,0)`;
    setRow(ms,r,c?{B:c.name,C:{f:`IFERROR(INDEX(Presupuesto!$H$8:$H$107,${M}),"Deseos")`},D:{f:`IFERROR(INDEX(Presupuesto!$G$8:$G$107,${M}),"")`},E:{f:`IFERROR(INDEX(Presupuesto!$I$8:$I$107,${M}),0)`},
      F:{f:`SUMIFS(${MV},${MB},"Gasto",${MK},$P$6,${MC},$B${r})`},G:{f:`E${r}-F${r}`},H:{f:`IF(E${r}>0,F${r}/E${r},IF(F${r}>0,1,0))`},
      I:{f:`IF(E${r}=0,IF(F${r}>0,"⚠ Sin presupuesto","—"),IF(F${r}>E${r},"⚠ Te pasaste",IF(F${r}/E${r}>=0.8,"• Cerca","✓ Bien")))`}}:{B:'(sin categorías)'},24)}
  setCell(ms,'C6',D.monthLabel);setCell(ms,'B5',D.stamp);
  // Deudas
  const de=S.Deudas,ds=D.debts.slice(0,40),DN=Math.max(1,ds.length);
  for(let i=0;i<DN;i++){const r=5+i,d=ds[i];
    setRow(de,r,d?{B:d.name,C:d.kind,D:d.bal,E:d.min||0,F:d.rate||0,G:d.limit||'',H:{f:`IF(G${r}>0,D${r}/G${r},"")`},I:{f:`SUMIFS(${MV},${MB},"Deuda",${MC},$B${r})`},J:d.orig||d.bal,K:{f:`IF(J${r}>0,MAX(0,1-D${r}/J${r}),"")`}}:{B:'(sin deudas registradas)'},5)}
  // Metas
  const me=S.Metas,gs=D.goals.slice(0,30),GN=Math.max(1,gs.length);
  for(let i=0;i<GN;i++){const r=5+i,g=gs[i];
    setRow(me,r,g?{B:g.name,C:g.target||'',D:{f:`SUMIFS(${MV},${MB},"Ahorro",${MC},$B${r})-SUMIFS(${MV},${MB},"Retiro",${MC},$B${r})`},E:{f:`IF(C${r}>0,MAX(0,C${r}-D${r}),"")`},F:{f:`IF(C${r}>0,MIN(1,MAX(0,D${r}/C${r})),"")`}}:{B:'(sin metas todavía)'},5)}
  // Listas
  const li=S.Listas,LN=Math.max(D.months.length,D.lists.length);
  for(let i=0;i<LN;i++){const v={};const mo=D.months[i];if(mo){v.A=mo.label;v.B=mo.key}if(D.lists[i])v.C=D.lists[i];setRow(li,2+i,v,1)}
  // Resumen
  setCell(S.Resumen,'C6',D.year);setCell(S.Resumen,'B5',D.stamp);
  for(const n in S)zip.file(path[n],buildSheet(S[n]));
  // gráficos: recorta rangos al tamaño real
  for(const f of Object.keys(zip.files).filter(f=>/^xl\/charts\/chart\d+\.xml$/.test(f))){let x=await zip.file(f).async('string');
    x=x.replace(/\$83(?=[<)])/g,'$'+(23+CN)).replace(/\$44(?=[<)])/g,'$'+(4+DN));zip.file(f,x)}
  if(zip.file('xl/calcChain.xml'))zip.remove('xl/calcChain.xml');
  return zip.generateAsync({type:'uint8array',compression:'DEFLATE'});
}
if(typeof window!=='undefined')window.RumboXLFill=fill;
if(typeof module!=='undefined')module.exports={fill};

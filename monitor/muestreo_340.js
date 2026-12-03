// Muestreo reproducible de 340 contratos (fase monitor). Se ejecuta en la consola del navegador
// sobre https://contratacionesabiertas.oece.gob.pe (el portal no es accesible desde fuera del Peru en algunos entornos).
// Fuente: archivos mensuales OCDS /api/v1/file/seace_v3/json/AAAA/MM (zip con un JSON).
// Semilla: 20261202. Excluye las 50 entidades de la muestra de junio 2023 (fase 1).

async function unzipFirst(buf){const dv=new DataView(buf);let e=-1;for(let i=buf.byteLength-22;i>=0;i--){if(dv.getUint32(i,true)===0x06054b50){e=i;break;}}
 const cd=dv.getUint32(e+16,true);const nlen=dv.getUint16(cd+28,true);const method=dv.getUint16(cd+10,true),cs=dv.getUint32(cd+20,true),lho=dv.getUint32(cd+42,true);
 const ln=dv.getUint16(lho+26,true),le=dv.getUint16(lho+28,true);const data=new Uint8Array(buf,lho+30+ln+le,cs);
 if(method===0)return new TextDecoder().decode(data);
 return await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text();}

function extract(j,ym){const out=[];for(const r of j.records){const cr=r.compiledRelease;if(!cr.contracts)continue;const t=cr.tender||{};
 for(const c of cr.contracts){const docs=c.documents||[];const signed=docs.filter(d=>d.documentType==='contractSigned');if(!signed.length)continue;
  const aw=(cr.awards||[]).find(a=>a.id===c.awardID)||{};const sup=(aw.suppliers||[])[0]||{};const party=(cr.parties||[]).find(p=>p.id===sup.id)||{};
  out.push({ym,ocid:cr.ocid,contract_id:c.id,nomenclatura:t.title||'',entidad:(cr.buyer||{}).name||'',buyer_id:(cr.buyer||{}).id||'',
   metodo:t.procurementMethodDetails||'',cat:t.mainProcurementCategory||'',monto:(c.value||{}).amount,moneda:(c.value||{}).currency,
   fecha_firma:(c.dateSigned||'').slice(0,10),fecha_fin:((c.period||{}).endDate||'').slice(0,10),dias:(c.period||{}).durationInDays,
   ruc_ocds:(party.identifier&&party.identifier.id)||'',proveedor:sup.name||'',n_docs:docs.length,n_firmados:signed.length,doc_id_contrato:signed[0].id});}}
 return out;}

async function muestrear(){
 const allRows={};
 for(const ym of ['2023-06','2023-09','2024-01','2024-05','2024-09']){const [y,m]=ym.split('-');
  const r=await fetch(`/api/v1/file/seace_v3/json/${y}/${m}`);allRows[ym]=extract(JSON.parse(await unzipFirst(await r.arrayBuffer())),ym);}
 const old=new Set(['139472660','139489369','139475033','139478764','139469145','152525402','139495094','139486042','139462784','139482236','139479561','139490023','139480172','139479490','139515613','152677822','139532050','139514431','139471113','139507140','139481478','152872606','139491466','139512445','139467927','139493630','139475524','139472406','139478854','139466969','139527313','139491775','139486834','139507310','139487115','139543942','139473547','139490872','139486525','139517806','139473853','139537580','139516956','139498839','139510740','139524223','139504868','139495464','139493249','139464546']);
 const usedEnt=new Set(allRows['2023-06'].filter(x=>old.has(x.doc_id_contrato)).map(x=>x.buyer_id));
 let s=20261202;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648;};
 const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
 const quota={'2023-09':95,'2024-01':55,'2024-05':95,'2024-09':95};const sample=[];
 for(const ym of Object.keys(quota)){const rows=allRows[ym].filter(x=>x.monto>0&&!old.has(x.doc_id_contrato));
  const ms=rows.map(x=>x.monto).sort((a,b)=>a-b);const t1=ms[Math.floor(ms.length/3)],t2=ms[Math.floor(2*ms.length/3)];
  rows.forEach(x=>{x.terc=x.monto<=t1?'bajo':x.monto<=t2?'medio':'alto';x.estrato=x.cat+'_'+x.terc;});
  const strata={};for(const x of shuffle(rows)){(strata[x.estrato]=strata[x.estrato]||[]).push(x);}
  const keys=Object.keys(strata).filter(k=>/^(goods|services|works)_/.test(k)).sort();const per=Math.floor(quota[ym]/keys.length);const got=[];
  for(const k of keys){let n=0;for(const x of strata[k]){if(n>=per)break;if(usedEnt.has(x.buyer_id))continue;usedEnt.add(x.buyer_id);got.push(x);n++;}}
  for(const x of shuffle(rows)){if(got.length>=quota[ym])break;if(usedEnt.has(x.buyer_id))continue;usedEnt.add(x.buyer_id);x.estrato+='_extra';got.push(x);}
  sample.push(...got);}
 return sample;}
// Uso: const m = await muestrear(); m.map(x=>x.doc_id_contrato).join(',')  -> debe coincidir con ids_340.txt

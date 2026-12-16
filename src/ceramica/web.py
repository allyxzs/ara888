"""Página-objeto: ateliê de cerâmica — torno girando com o vaso,
prateleiras de peças secando e a ficha da queima pregada na parede."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 888 — Cerâmica &amp; Artesanato</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#241a12;color:#f0e2cf;font-family:Georgia,serif}
header{padding:16px 24px 2px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;align-items:baseline}
h1{margin:0;font-size:26px}h1 small{color:#e07840;font-size:14px;letter-spacing:2px}
.sub{color:#b39a7d;font-style:italic}
#atelie{display:flex;gap:20px;flex-wrap:wrap;padding:12px 24px}
#torno-area{flex:1 1 440px;background:linear-gradient(#33241a,#241a12 70%);border:1px solid #4a3826;
 min-height:470px;position:relative;overflow:hidden}
.prateleira{position:absolute;left:18px;right:18px;height:10px;background:#6b4c2e;
 box-shadow:0 3px 0 #4a3319;display:flex;align-items:flex-end;gap:26px;padding:0 22px}
.prateleira i{display:block;background:#a85f36;border-radius:45% 45% 38% 38%/60% 60% 30% 30%}
.prateleira i:nth-child(2n){background:#c47b4a}.prateleira i:nth-child(3n){background:#8a5a3c}
#vaso{position:absolute;left:50%;bottom:128px;transform:translateX(-50%);transform-origin:50% 100%}
#roda{position:absolute;left:50%;bottom:104px;transform:translateX(-50%);width:230px;height:24px;
 background:radial-gradient(ellipse,#7d7d84,#3c3c42);border-radius:50%}
#pedestal-torno{position:absolute;left:50%;bottom:26px;transform:translateX(-50%);width:120px;height:82px;
 background:linear-gradient(#4c4c54,#2c2c32);border-radius:8px 8px 0 0}
#maos{position:absolute;left:50%;bottom:150px;transform:translateX(-50%);width:300px;display:flex;justify-content:space-between}
#maos i{width:44px;height:26px;background:#c98d64;border-radius:50% 50% 45% 45%}
#ficha{flex:0 1 350px;background:#f3e7d3;color:#3a2a18;padding:18px 20px;transform:rotate(-.6deg);
 box-shadow:4px 6px 0 rgba(0,0,0,.35);font-family:monospace}
#ficha h2{margin:0 0 8px;font-size:16px;letter-spacing:1px}
label{display:block;font-size:12.5px;margin:11px 0 3px;color:#7a4a26}
input[type=range]{width:100%;accent-color:#b4653a}
select{background:#fff8ec;border:1px solid #b39a7d;padding:5px;font-family:monospace;width:100%}
#leitura{font-size:13.5px;line-height:1.8;margin-top:13px;border-top:1px dashed #b39a7d;padding-top:10px}
#avisos{color:#a33b1e;font-size:12.5px;line-height:1.6}
footer{padding:4px 24px 22px;color:#b39a7d;font-size:13px}
</style></head><body>
<header><h1>ARA 888 <small>CERÂMICA &amp; ARTESANATO</small></h1>
<span class="sub">o torno gira e a ficha não sai do ateliê — 127.0.0.1:8880</span></header>
<div id="atelie">
 <div id="torno-area">
  <div class="prateleira" style="top:88px">
    <i style="width:34px;height:44px"></i><i style="width:26px;height:34px"></i>
    <i style="width:40px;height:52px"></i><i style="width:24px;height:30px"></i>
    <i style="width:36px;height:46px"></i><i style="width:28px;height:36px"></i></div>
  <div class="prateleira" style="top:168px">
    <i style="width:28px;height:36px"></i><i style="width:38px;height:48px"></i>
    <i style="width:24px;height:30px"></i><i style="width:34px;height:44px"></i>
    <i style="width:26px;height:34px"></i><i style="width:40px;height:50px"></i></div>
  <div id="vaso"></div><div id="maos"><i></i><i></i></div>
  <div id="roda"></div><div id="pedestal-torno"></div>
 </div>
 <aside id="ficha">
  <h2>FICHA DA PEÇA</h2>
  <label>Altura desejada (queimada) <span id="v-altura"></span> cm</label>
  <input type="range" id="altura" min="8" max="45" step="1">
  <label>Raio do bojo <span id="v-bojo"></span> cm</label>
  <input type="range" id="bojo" min="4" max="16" step="0.5">
  <label>Argila</label>
  <select id="argila"><option>terracota</option><option>grês</option><option>porcelana</option><option>raku</option></select>
  <label>Esmalte</label>
  <select id="esmalte"><option>transparente brilhante</option><option>branco opaco</option>
   <option>verde cobre</option><option>azul cobalto</option><option>tenmoku</option><option>mate areia</option></select>
  <label>Cone</label>
  <select id="cone"><option>06</option><option>04</option><option>6</option><option>10</option></select>
  <div id="leitura">molhando as mãos…</div><div id="avisos"></div>
 </aside>
</div>
<footer>Encolhimento e rampas são valores típicos de ateliê — faça testes com a sua argila e o seu forno. Nada sai desta máquina.</footer>
<script>
let peca=null, angulo=0;
const $=id=>document.getElementById(id);
async function recalcular(){
  peca.altura_cm=+$('altura').value; peca.raio_bojo_cm=+$('bojo').value;
  peca.argila=$('argila').value; peca.esmalte=$('esmalte').value; peca.cone=$('cone').value;
  $('v-altura').textContent=peca.altura_cm; $('v-bojo').textContent=peca.raio_bojo_cm;
  const r=await fetch('/api/peca',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(peca)});
  const d=await r.json(); if(!r.ok){$('leitura').textContent=d.erro;return;}
  $('vaso').innerHTML=d.perfil_svg.replace('width="820" height="460"','width="330" height="300"');
  const s=d.resumo;
  $('leitura').innerHTML=
    'modele com <b>'+s.altura_verde_cm+' cm</b> (encolhe '+s.encolhimento_pct+'%)<br>'+
    'Ø bojo '+s.diametro_bojo_verde_cm+' → '+s.diametro_bojo_queimado_cm+' cm<br>'+
    'capacidade ≈ '+s.capacidade_l+' L · argila '+s.argila_por_peca_g+' g/peça<br>'+
    'esmalte '+s.esmalte_por_peca_g+' g/peça · lote de '+s.pecas_lote+': '+s.argila_lote_kg+' kg<br>'+
    'queima cone '+s.cone+' ('+s.temperatura_pico_c+' °C): '+s.queima_horas+' h · ≈ '+s.energia_queima_kwh+' kWh';
  $('avisos').innerHTML=s.avisos.map(a=>'⚠ '+a).join('<br>');
}
setInterval(()=>{angulo+=3;
  $('vaso').style.transform='translateX(-50%) scaleX('+(0.9+0.1*Math.cos(angulo*Math.PI/180)).toFixed(3)+')';},60);
async function carregar(){
  const d=await (await fetch('/api/demo')).json(); peca=d.peca;
  $('altura').value=peca.altura_cm;$('bojo').value=peca.raio_bojo_cm;
  $('argila').value=peca.argila;$('esmalte').value=peca.esmalte;$('cone').value=peca.cone;
  ['altura','bojo','argila','esmalte','cone'].forEach(id=>$(id).addEventListener('input',recalcular));
  recalcular();
}
carregar();
</script></body></html>
"""

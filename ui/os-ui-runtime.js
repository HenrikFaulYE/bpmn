/* BPMN Lineage OS 2.0 — additive shell adapter.
   The adapter proxies the existing dashboard controls.  It never resolves or
   mutates lineage/business data. */
(function(){
  'use strict';
  const VARIANT='os';
  const CORE='1.30.0';
  const UI='2.0.0-preview.3';
  const paths={
    bpmn:'M4 4h5v5H4zM11 11h5v5h-5zM9 6h2a3 3 0 0 1 3 3v2M7 12l2 2-2 2',
    sankey:'M3 5h4l2 3h4l2-3h2M3 15h4l2-3h4l2 3h2',
    map:'M4 4v4h4M16 4v4h-4M8 8v4h4V8M4 16v-4h4M16 16v-4h-4',
    tracer:'M4 10h4M12 5h4M12 15h4M8 10c2.8 0 2.8-5 4-5M8 10c2.8 0 2.8 5 4 5',
    planner:'M4 3h12v14H4zM7 7h6M7 10h6M7 13h3',
    mapping:'M3 5h4l6 10h4M14 5h3M14 5l-2-2M14 5l-2 2M7 15H3M7 15l2-2M7 15l2 2',
    loader:'M10 2v10M6 8l4 4 4-4M3 15v2h14v-2',
    repositories:'M3 5c0-1.4 3.1-2.5 7-2.5s7 1.1 7 2.5-3.1 2.5-7 2.5S3 6.4 3 5zm0 0v5c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5V5m-14 5v5c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-5',
    flow:'M3 10h4M13 5h4M13 15h4M7 10c3 0 3-5 6-5M7 10c3 0 3 5 6 5',
    export:'M10 13V3M6.5 6.5 10 3l3.5 3.5M3 12v5h14v-5',
    evidence:'M5 3h7l3 3v11H5zM12 3v4h3M7.5 11l1.5 1.5 3.5-4',
    systems:'M3 3h14v5H3zM3 12h14v5H3zM6 5.5h.01M6 14.5h.01M9 5.5h5M9 14.5h5',
    manual:'M3 4.5A2.5 2.5 0 0 1 5.5 2H10v14H5.5A2.5 2.5 0 0 0 3 18.5zM17 4.5A2.5 2.5 0 0 0 14.5 2H10v14h4.5a2.5 2.5 0 0 1 2.5 2.5z',
    classic:'M4 4h12v12H4zM7 7h6M7 10h6M7 13h3'
  };
  const views=[
    ['bpmn','Folyamat'],['sankey','Adatfolyam'],['map','Endpoint térkép'],['tracer','Field lineage'],['planner','Tervező']
  ];
  const tools=[
    ['mapping','m-mapping','Mapping'],['loader','m-loader','Loader'],['repositories','m-repositories','Repository-k'],['flow','m-flow','Dataflow'],['export','m-export','Export'],['evidence','m-evidence','Evidence'],['systems','m-systems','Rendszerek'],['manual','m-manual','Kézikönyv']
  ];
  const icon=name=>'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="'+paths[name]+'"/></svg>';
  function makeButton(name,label,kind,target){
    const button=document.createElement('button');
    button.type='button';button.className='os-rail-button';button.dataset.tip=label;
    button.dataset.osKind=kind;button.dataset.osTarget=target;
    button.setAttribute('aria-label',label);button.innerHTML=icon(name);
    button.addEventListener('click',()=>{
      const source=kind==='view'
        ?document.querySelector('#primaryViews [data-view="'+CSS.escape(target)+'"]')
        :document.querySelector('#deepDiveTools [data-modal="'+CSS.escape(target)+'"]');
      if(source)source.click();
    });
    return button;
  }
  function buildRail(){
    if(document.getElementById('osControlRail'))return;
    const rail=document.createElement('aside');rail.id='osControlRail';rail.className='os-control-rail';rail.setAttribute('aria-label','Lineage OS vezérlősáv');
    const divider=()=>{const node=document.createElement('span');node.className='os-rail-divider';node.setAttribute('aria-hidden','true');return node};
    const scroll=document.createElement('div');scroll.className='os-rail-scroll';
    tools.forEach(item=>scroll.appendChild(makeButton(item[0],item[2],'modal',item[1])));
    rail.appendChild(scroll);
    const classic=document.createElement('a');classic.className='os-rail-link';classic.dataset.tip='Classic 1.30 megnyitása';classic.setAttribute('aria-label','Classic 1.30 megnyitása');classic.href='dashboard_pro.html'+location.search+location.hash;classic.innerHTML=icon('classic');rail.appendChild(classic);
    document.body.prepend(rail);
  }
  function buildTopNavigation(){
    if(document.getElementById('osGlobalNav'))return;
    const row=document.querySelector('#productHeader .row:first-child');
    const mobile=document.getElementById('mobileShellToggle');
    if(!row)return;
    const nav=document.createElement('nav');nav.id='osGlobalNav';nav.className='os-global-nav';nav.setAttribute('aria-label','Fő nézetek');
    views.forEach(([name,label])=>{
      const button=makeButton(name,label,'view',name);button.className='os-top-nav-button';button.removeAttribute('data-tip');
      button.insertAdjacentHTML('beforeend','<span>'+label+'</span>');nav.appendChild(button);
    });
    const evidence=makeButton('evidence','Evidence','modal','m-evidence');evidence.className='os-top-nav-button os-evidence-nav';evidence.removeAttribute('data-tip');evidence.insertAdjacentHTML('beforeend','<span>Evidence</span>');nav.appendChild(evidence);
    row.insertBefore(nav,mobile||null);
    const search=document.createElement('button');search.type='button';search.className='os-global-search';search.setAttribute('aria-label','Globális keresés megnyitása');
    search.innerHTML='<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="4.5"/><path d="m12 12 5 5"/></svg><span>Mező, folyamat, rendszer keresése…</span><kbd>Ctrl K</kbd>';
    search.addEventListener('click',()=>{const input=document.getElementById('fieldSelect');if(input){input.focus();input.select()}});
    row.insertBefore(search,mobile||null);
  }
  function decorateHeader(){
    const heading=document.querySelector('#productHeader h1');
    const brand=document.getElementById('brandName');if(brand&&brand.textContent!=='BPMN Lineage OS')brand.textContent='BPMN Lineage OS';
    if(document.title!=='BPMN Lineage OS · core '+CORE)document.title='BPMN Lineage OS · core '+CORE;
    if(!heading||heading.querySelector('.os-variant-pill'))return;
    const pill=document.createElement('span');pill.className='os-variant-pill';pill.textContent='OS '+UI;heading.appendChild(pill);
  }
  function text(selector,fallback='—'){
    const value=document.querySelector(selector)?.textContent?.trim();return value||fallback;
  }
  function decorateGraphGuide(){
    const main=document.querySelector('#layout>main.panel'),toolbar=document.getElementById('canvasToolbar');
    if(!main||!toolbar)return;
    let guide=main.querySelector('.os-graph-guide');
    if(!guide){
      guide=document.createElement('div');guide.className='os-graph-guide';guide.innerHTML='<div><b>Első forrás</b><span>Honnan származik az adat</span></div><div><b>Folyamat</b><span>Transzformációk és lépések</span></div><div><b>Rendszerhatás</b><span>Célrendszerek és felhasználás</span></div>';
      toolbar.insertAdjacentElement('afterend',guide);
    }
    guide.hidden=document.documentElement.dataset.osView!=='sankey';
  }
  function decorateFocusMode(){
    const heading=document.querySelector('#layout>main.panel>h2');if(!heading||heading.querySelector('.os-focus-toggle'))return;
    const button=document.createElement('button');button.type='button';button.className='os-focus-toggle';button.innerHTML='<span aria-hidden="true">⛶</span> Fókusz mód';
    button.setAttribute('aria-pressed','false');button.addEventListener('click',()=>{const active=document.body.classList.toggle('os-focus-mode');setAttributeIfChanged(button,'aria-pressed',String(active));button.lastChild.textContent=active?' Command view':' Fókusz mód'});heading.appendChild(button);
    const docks=document.createElement('div');docks.className='os-focus-docks';docks.innerHTML='<button type="button" data-os-dock="context">Kontextus megnyitása</button><button type="button" data-os-dock="evidence">Evidence Lens megnyitása</button>';
    document.body.appendChild(docks);
  }
  function decorateBpmnRibbon(){
    const main=document.querySelector('#layout>main.panel'),toolbar=document.getElementById('canvasToolbar');if(!main||!toolbar)return;
    let ribbon=main.querySelector('.os-milestone-ribbon');
    if(document.documentElement.dataset.osView!=='bpmn'){if(ribbon)ribbon.hidden=true;return}
    const nodes=[...document.querySelectorAll('#canvas .svg-step.milestone')];if(!nodes.length)return;
    if(!ribbon){ribbon=document.createElement('nav');ribbon.className='os-milestone-ribbon';ribbon.setAttribute('aria-label','Milestone navigáció');toolbar.insertAdjacentElement('afterend',ribbon)}
    ribbon.hidden=false;
    const signature=nodes.map(node=>node.textContent.trim()).join('|');if(ribbon.dataset.signature===signature)return;ribbon.dataset.signature=signature;ribbon.innerHTML='';
    const label=document.createElement('span');label.className='os-ribbon-label';label.textContent=nodes.length+' milestone';ribbon.appendChild(label);
    nodes.forEach((node,index)=>{const button=document.createElement('button');button.type='button';button.textContent=String(index+1).padStart(2,'0');button.title=node.querySelector('.title')?.textContent?.trim()||node.textContent.trim();button.addEventListener('click',()=>node.dispatchEvent(new MouseEvent('click',{bubbles:true})));ribbon.appendChild(button)});
  }
  function decorateField360(){
    const canvas=document.getElementById('canvas'),heading=document.querySelector('#layout>main.panel>h2');if(!canvas||!heading)return;
    let view=canvas.querySelector('.os-field360');
    if(document.documentElement.dataset.osView!=='tracer'){canvas.classList.remove('os-field360-active');if(view)view.hidden=true;return}
    const field=document.getElementById('fieldSelect')?.value?.trim();if(!field)return;
    const origin=text('.impact-node.origin strong','Nincs bizonyított origin');
    const type=text('.impact-node.current small','Nincs feloldott típus');
    const step=text('#detailPanel .intel-kpi:nth-child(3) strong','—');
    const systems=text('#detailPanel .intel-kpi:nth-child(4) strong','—');
    const category=document.querySelector('.cat.active .name')?.textContent?.trim()||'Aktuális category';
    if(!view){view=document.createElement('section');view.className='os-field360';canvas.appendChild(view)}
    view.hidden=false;canvas.classList.add('os-field360-active');
    const signature=[field,origin,type,step,systems,category].join('|');
    if(view.dataset.signature!==signature){
      view.dataset.signature=signature;
      view.innerHTML='<aside class="os-field-facts"><header><span>FIELD 360</span><h3>Mit kell tudni erről a mezőről?</h3></header><article><b>Eredet</b><dl><div><dt>Forrásrendszer</dt><dd>'+origin+'</dd></div><div><dt>Category</dt><dd>'+category+'</dd></div></dl></article><article><b>Szerződés</b><dl><div><dt>Teljes mezőazonosító</dt><dd>'+field+'</dd></div><div><dt>Jelenlegi típus</dt><dd>'+type+'</dd></div></dl></article><article><b>Hatás</b><dl><div><dt>Munkafolyamat-lépések</dt><dd>'+step+'</dd></div><div><dt>Érintett rendszerek</dt><dd>'+systems+'</dd></div></dl></article></aside><div class="os-field-rings" role="group" aria-label="A mező bizonyított hatáskörei"><div class="ring ring-systems"><span>Hatás: rendszerek<strong>'+systems+'</strong></span><div class="ring ring-steps"><span>Hatás: folyamatok<strong>'+step+'</strong></span><div class="ring ring-origin"><span>Eredet<strong>'+origin+'</strong></span><div class="ring ring-field"><span>Mező<strong>'+field+'</strong><small>'+type+'</small></span></div></div></div></div><div class="os-ring-legend"><span>● Eredet</span><span>● Folyamatok</span><span>● Rendszerek</span></div></div>';
    }
    let toggle=heading.querySelector('.os-field360-toggle');if(!toggle){toggle=document.createElement('button');toggle.type='button';toggle.className='os-field360-toggle';toggle.textContent='Technikai lineage';heading.appendChild(toggle)}
  }
  function decorateMappingWorkbench(){
    const content=document.querySelector('#m-mapping .content'),table=document.querySelector('#mappingTable table');if(!content||!table)return;
    content.classList.add('os-mapping-workbench');let lens=content.querySelector('.os-mapping-lens');if(!lens){lens=document.createElement('aside');lens.className='os-mapping-lens';lens.setAttribute('aria-live','polite');content.appendChild(lens)}
    let filters=content.querySelector('.os-mapping-filters');if(!filters){filters=document.createElement('div');filters.className='os-mapping-filters';filters.innerHTML=['Leképezési kör|Aktuális snapshot','Kategória|'+(osState()?.category||'Mind'),'DTO / Model|'+currentField(),'Reláció típusa|Összes typed edge','Forrás rendszer|Bizonyított upstream','Cél rendszer|Érintett rendszerek','Bizonyosság|Aktuális küszöb','Állapot|Összes'].map(item=>{const parts=item.split('|');return '<span><small>'+html(parts[0])+'</small><b>'+html(parts[1])+'</b></span>'}).join('');content.prepend(filters)}
    let topology=content.querySelector('.os-mapping-topology');if(!topology){topology=document.createElement('section');topology.className='os-mapping-topology';document.getElementById('mappingTable')?.insertAdjacentElement('beforebegin',topology)}
    const select=row=>{[...table.tBodies[0]?.rows||[]].forEach(item=>item.classList.toggle('os-selected-row',item===row));const cells=[...row.cells].map(cell=>cell.textContent.trim());lens.innerHTML='<header><span>PUBLISHABILITY & TRACE</span><h3>'+html(cells[0])+' → '+html(cells[1])+'</h3></header><div class="os-trace-flow"><strong>'+html(cells[0])+'</strong><i>→</i><strong>'+html(cells[1])+'</strong></div><dl><div><dt>Osztály / séma</dt><dd>'+html(cells[2])+'</dd></div><div><dt>Repository</dt><dd>'+html(cells[3])+'</dd></div><div><dt>Fájl : sor</dt><dd>'+html(cells[4])+'</dd></div><div><dt>Context</dt><dd>'+html(cells[5])+'</dd></div><div><dt>Bizonyosság</dt><dd>'+html(cells[6])+'</dd></div></dl><div class="os-trace-facts"><b>Elfogadott auditadat</b><span>Exact sorazonosság</span><span>Repository- és fájlhely</span><span>Category scope</span></div><p>A trace a kijelölt mapping sor változatlan auditadatait mutatja. Rövid mezőnév nem válik új identityvé.</p>';topology.innerHTML='<article><small>FORRÁS</small><b>'+html(cells[0])+'</b><span>'+html(cells[2]||'Teljes field identity')+'</span></article><i>→</i><article class="transform"><small>TRANSZFORMÁCIÓ</small><b>'+html(cells[5]||'Typed mapping')+'</b><span>'+html(cells[4]||'Evidence anchor')+'</span></article><i>→</i><article><small>CÉL</small><b>'+html(cells[1])+'</b><span>'+html(cells[3]||'Target context')+'</span></article>'};
    [...table.tBodies[0]?.rows||[]].forEach(row=>{if(row.dataset.osTraceBound)return;row.dataset.osTraceBound='1';row.tabIndex=0;row.addEventListener('click',()=>select(row));row.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();select(row)}})});if(!lens.dataset.ready&&table.tBodies[0]?.rows[0]){lens.dataset.ready='1';select(table.tBodies[0].rows[0])}
  }
  function decorateLoaderAudit(){
    const content=document.querySelector('#m-loader .content'),body=document.getElementById('loaderBody');if(!content||!body)return;
    content.classList.add('os-loader-audit');let journey=content.querySelector('.os-loader-journey');if(!journey){journey=document.createElement('div');journey.className='os-loader-journey';body.insertAdjacentElement('beforebegin',journey)}
    const groups=body.querySelectorAll(':scope>section').length,rows=body.querySelectorAll('tbody tr').length,files=new Set([...body.querySelectorAll('tbody td:last-child')].map(cell=>cell.textContent.trim()).filter(Boolean)).size;
    const signature=[groups,rows,files].join('|');if(journey.dataset.signature!==signature){journey.dataset.signature=signature;
      journey.innerHTML='<article><span>01</span><b>Repository</b><strong>'+groups+'</strong><small>forráscsoport</small></article><i>→</i><article><span>02</span><b>BPMN / OpenAPI parse</b><strong>'+rows+'</strong><small>auditrekord</small></article><i>→</i><article><span>03</span><b>Konfiguráció / payload</b><strong>'+files+'</strong><small>deduplikált fájl</small></article><i>→</i><article><span>04</span><b>Evidence facts</b><strong>READ ONLY</strong><small>nyers secret nélkül</small></article>'}
    if(rows&&!content.querySelector('.os-loader-shell')){
      const first=body.querySelector('tbody tr'),cells=first?[...first.cells].map(cell=>cell.textContent.trim()):[];
      const shell=document.createElement('section');shell.className='os-loader-shell';shell.innerHTML='<aside class="os-loader-runs"><header><b>BETÖLTÉSI SNAPSHOT</b><span>1</span></header><button type="button" class="active"><b>'+html(document.querySelector('#foot code')?.textContent||'Aktuális generálás')+'</b><small>'+groups+' forrás · '+rows+' rekord</small><em>AKTUÁLIS</em></button><p>Korábbi run nem része ennek a statikus csomagnak.</p></aside><div class="os-loader-center"></div><aside class="os-source-lens"><header><b>Betöltési bizonyíték</b><span>READ ONLY</span></header><h3>'+html(cells[0]||'Aktuális forrás')+'</h3><dl><div><dt>Típus</dt><dd>'+html(cells[1]||'—')+'</dd></div><div><dt>Repository / útvonal</dt><dd>'+html(cells[2]||cells.at(-1)||'—')+'</dd></div><div><dt>Importált evidence</dt><dd>'+rows+'</dd></div><div><dt>Kizárási állapot</dt><dd>Az aktuális táblában részletezve</dd></div><div><dt>Frissesség</dt><dd>Static snapshot</dd></div></dl><div class="os-source-totals"><span><b>'+rows+'</b><small>rekord</small></span><span><b>'+files+'</b><small>fájl</small></span><span><b>'+groups+'</b><small>forrás</small></span></div></aside>';content.appendChild(shell);const center=shell.querySelector('.os-loader-center');center.append(journey,body);
    }
  }
  function decorateSystemsLandscape(){
    const content=document.querySelector('#m-systems .content'),body=document.getElementById('systemsBody');if(!content||!body)return;
    content.classList.add('os-systems-workbench');let index=content.querySelector('.os-system-landscape');if(!index){index=document.createElement('nav');index.className='os-system-landscape';index.setAttribute('aria-label','Rendszer landscape');body.insertAdjacentElement('beforebegin',index)}
    const cards=[...body.querySelectorAll(':scope>details.sys-card')],nameOf=card=>card.querySelector('summary b')?.textContent.replace(/^\S+\s*/, '')||'Rendszer';
    const domainOf=name=>/agreement/i.test(name)?'Agreement':/customer|consent|\bban\b/i.test(name)?'Customer':/resource/i.test(name)?'Resource':/product|epc|inventory/i.test(name)?'Product':/billing|database|email|tms|sap/i.test(name)?'Integration':/order|2connect|som/i.test(name)?'Order':'Integration';
    const signature=cards.map(nameOf).join('|');if(index.dataset.signature!==signature){index.dataset.signature=signature;
      const groups=new Map();cards.forEach((card,position)=>{const domain=domainOf(nameOf(card));if(!groups.has(domain))groups.set(domain,[]);groups.get(domain).push({card,position})});
      const domains=['Customer','Order','Agreement','Product','Resource','Integration'].filter(domain=>groups.has(domain)),activeSystems=new Set(systemNames(currentSteps()));
      const curves=domains.slice(1).map((domain,position)=>'<path d="M310 150 C420 '+(80+position*42)+' 520 '+(80+position*42)+' 650 '+(110+position*52)+'"/>').join('');
      index.innerHTML='<header><span>SYSTEM LANDSCAPE</span><b>'+cards.length+' bizonyítékból katalogizált rendszer</b></header><div class="os-landscape-canvas"><svg viewBox="0 0 900 430" preserveAspectRatio="none" aria-hidden="true">'+curves+'</svg>'+domains.map((domain,domainIndex)=>'<section class="os-domain-group d'+domainIndex+'"><h4>'+html(domain)+'</h4>'+groups.get(domain).map(({card,position})=>{const name=nameOf(card),badges=[...card.querySelectorAll('summary .badge')].map(node=>node.textContent).join(' · ');return '<button type="button" data-os-system-index="'+position+'" class="'+(activeSystems.has(name)?'active-scope':'')+'"><span>'+html(name)+'</span><small>'+html(badges)+'</small><em>'+(activeSystems.has(name)?'aktív scope':'katalogizált')+'</em></button>'}).join('')+'</section>').join('')+'<footer><span>━ közös aktív workflow-scope</span><span>● evidence-szel katalogizált rendszer</span></footer></div>';
      index.querySelectorAll('[data-os-system-index]').forEach(button=>button.addEventListener('click',()=>{const card=cards[Number(button.dataset.osSystemIndex)];cards.forEach(item=>item.open=false);card.open=true;updateSystemLens(card)}))}
    if(cards.length&&!content.querySelector('.os-systems-shell')){
      const shell=document.createElement('section');shell.className='os-systems-shell';shell.innerHTML='<aside class="os-system-inventory"><header><b>'+cards.length+' rendszer</b><span>Aktuális katalógus</span></header><div class="os-domain-filters"><button class="active">Összes</button><button>Customer</button><button>Order</button><button>Agreement</button><button>Product</button><button>Resource</button></div><nav></nav></aside><div class="os-system-center"></div><aside class="os-system-lens"></aside>';content.appendChild(shell);const inventory=shell.querySelector('.os-system-inventory nav'),center=shell.querySelector('.os-system-center');center.append(index,body);cards.forEach((card,position)=>{const button=document.createElement('button');button.type='button';button.innerHTML='<span>'+String(position+1).padStart(2,'0')+'</span><b>'+html(card.querySelector('summary b')?.textContent.replace(/^\S+\s*/, ''))+'</b><small>'+html([...card.querySelectorAll('summary .badge')].map(node=>node.textContent).join(' · '))+'</small>';button.addEventListener('click',()=>{inventory.querySelectorAll('button').forEach(item=>item.classList.remove('active'));button.classList.add('active');updateSystemLens(card);card.open=true});inventory.appendChild(button)});inventory.querySelector('button')?.classList.add('active');updateSystemLens(cards[0]);
    }
  }
  function updateSystemLens(card){const lens=document.querySelector('.os-system-lens');if(!lens||!card)return;const name=card.querySelector('summary b')?.textContent.replace(/^\S+\s*/, '')||'Rendszer',badges=[...card.querySelectorAll('summary .badge')].map(node=>node.textContent);lens.innerHTML='<header><b>System Lens</b><span>STATIC</span></header><h3>'+html(name)+'</h3><p>'+html(card.querySelector('.muted')?.textContent||'Bizonyítékból katalogizált technikai rendszer')+'</p><div class="os-system-stats"><span><b>'+html(badges[0]||'—')+'</b><small>spec</small></span><span><b>'+html(badges[1]||'—')+'</b><small>operation</small></span></div><h4>Kapcsolódó bizonyíték</h4><div class="os-system-copy">'+html(card.textContent.trim().slice(0,700))+'</div><button type="button">Kapcsolatok megnyitása</button><button type="button" class="secondary">Evidence megtekintése</button>'}
  function decorateEvidenceWorkbench(){
    const content=document.querySelector('#m-evidence .content');if(!content)return;content.classList.add('os-evidence-workbench');let strip=content.querySelector('.os-evidence-strip');if(!strip){strip=document.createElement('div');strip.className='os-evidence-strip';strip.innerHTML='<span>RELEASE QUALITY · STATIC EVIDENCE</span><b>Fact → typed edge → published claim</b><small>Gap vagy konfliktus esetén fail-closed; nincs confidence-alapú kitalált nyertes.</small>';content.prepend(strip)}
    const rows=[...content.querySelectorAll('#evidenceBody tbody tr')];if(!rows.length||content.querySelector('.os-evidence-network-shell'))return;
    const cells=rows.slice(0,7).map(row=>[...row.cells].map(cell=>cell.textContent.trim())),field=currentField(),kpis=[...document.querySelectorAll('#evidenceKpis .kpi')].map(item=>item.textContent.trim());
    const shell=document.createElement('section');shell.className='os-evidence-network-shell';shell.innerHTML='<aside><header><b>Rendszer áttekintés</b></header>'+kpis.slice(0,4).map((item,index)=>'<article><span>'+String(index+1).padStart(2,'0')+'</span><b>'+html(item)+'</b></article>').join('')+'<div class="os-gate-list"><b>Kapu ellenőrzések</b><span>Static evidence <em>PASS</em></span><span>Cardinality / owner <em class="warn">ELLENŐRZENDŐ</em></span><span>Snapshot típus <em>STATIC</em></span></div></aside><div class="os-evidence-network"><header><span>Evidence explorer</span><b>'+html(field)+'</b></header><svg viewBox="0 0 900 260" preserveAspectRatio="none" aria-hidden="true"><path d="M140 60L450 130L760 55M140 200L450 130L760 205M450 130L450 25M450 130L450 235"/></svg><button class="center"><span>Aa</span><b>'+html(field)+'</b><small>full field identity</small></button>'+cells.slice(0,6).map((row,index)=>'<button class="satellite s'+index+'"><b>'+html(row[0]||'Evidence')+'</b><small>'+html((row[1]||row[2]||'').slice(0,70))+'</small></button>').join('')+'<footer><span>━ igazolt</span><span>┄ candidate</span><span>━ blokkoló / elutasított</span></footer></div><aside class="os-resolution-lens"><header><b>Resolution Lens</b><span>STATIC</span></header><h3>'+html(field)+'</h3><p>A kiválasztott evidence-scope publikálhatósági és feloldási nézete.</p><dl><div><dt>Vizsgált evidence</dt><dd>'+rows.length+'</dd></div><div><dt>Aktív category</dt><dd>'+html(osState()?.category||'Mind')+'</dd></div><div><dt>Snapshot</dt><dd>Current static</dd></div><div><dt>Feloldás</dt><dd>Fail-closed</dd></div></dl><button type="button">Audit export</button></aside>';content.insertBefore(shell,document.getElementById('evidenceSearch'));
  }
  const html=value=>String(value??'—').replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
  const unique=items=>[...new Set(items.map(item=>String(item||'').trim()).filter(Boolean))];
  function osModel(){return globalThis.__BPMN_LINEAGE_OS_DATA__||null}
  function osState(){return globalThis.__BPMN_LINEAGE_OS_STATE__||null}
  function sampled(items,count){
    if(items.length<=count)return items;
    return [...new Set(Array.from({length:count},(_,index)=>items[Math.round(index*(items.length-1)/(count-1))]))];
  }
  function currentSteps(){
    const data=osModel(),state=osState();
    if(!data||!state)return [];
    return (data.steps||[]).filter(step=>step.category===state.category).slice().sort((a,b)=>(a.sequence||0)-(b.sequence||0));
  }
  function currentField(){return document.getElementById('fieldSelect')?.value?.trim()||'Nincs kiválasztott mező'}
  function currentOrigin(){return text('.impact-node.origin strong',text('#detailPanel .impact-node:first-child strong','Nincs bizonyított origin'))}
  function systemNames(steps){return unique(steps.map(step=>step.integration).filter(name=>name&&!/^(belső|internal|unknown|-)/i.test(name)))}
  function proxyStep(step){
    const labels=[...document.querySelectorAll('#canvas .svg-step,#canvas [data-step]')];
    const wanted=String(step.milestone_alias||step.name||'').trim();
    const node=labels.find(item=>(item.textContent||'').includes(wanted));
    if(node)node.dispatchEvent(new MouseEvent('click',{bubbles:true}));
  }
  function flowNode(kind,item,index,total,selected){
    const y=Math.round(10+index*(80/Math.max(1,total-1)));
    const title=item.name||item.integration||item;
    const subtitle=kind==='process'?'#'+(item.sequence??'—')+' · '+(item.component||item.integration||'workflow'):kind==='source'?(selected?'Bizonyított első forrás':'Érintett upstream rendszer'):'Bizonyított cél / érintett rendszer';
    const attrs=kind==='process'?' data-os-step="'+html(item.id)+'"':'';
    return '<button class="os-command-node '+kind+(selected?' selected':'')+'" style="--node-y:'+y+'%" type="button"'+attrs+'><span class="os-node-icon">'+(kind==='source'?'◉':kind==='process'?'⌘':'◎')+'</span><b>'+html(title)+'</b><small>'+html(subtitle)+'</small>'+(selected?'<em>'+html(kind==='source'?'Elsődleges forrás':'Kiválasztott útvonal')+'</em>':'')+'</button>';
  }
  function flowEdges(sources,processes,targets){
    const pos=(index,total)=>74+index*(470/Math.max(1,total-1));
    let lines='';
    sources.forEach((_,index)=>processes.forEach((__,pIndex)=>{if(index===0||pIndex===index%processes.length||Math.abs(index-pIndex)===1){const primary=index===0&&pIndex===0;lines+='<path class="'+(primary?'primary':'muted')+'" d="M190 '+pos(index,sources.length)+' C310 '+pos(index,sources.length)+' 330 '+pos(pIndex,processes.length)+' 450 '+pos(pIndex,processes.length)+'"/>';}}));
    processes.forEach((_,index)=>targets.forEach((__,tIndex)=>{if(index===0&&tIndex===0||tIndex===index%targets.length||Math.abs(index-tIndex)===1){const primary=index===0&&tIndex===0;lines+='<path class="'+(primary?'primary violet':'muted')+'" d="M550 '+pos(index,processes.length)+' C670 '+pos(index,processes.length)+' 690 '+pos(tIndex,targets.length)+' 810 '+pos(tIndex,targets.length)+'"/>';}}));
    return '<svg class="os-command-edges" viewBox="0 0 1000 620" preserveAspectRatio="none" aria-hidden="true"><defs><marker id="osArrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z"/></marker></defs>'+lines+'</svg>';
  }
  function decorateCommandGraph(){
    const canvas=document.getElementById('canvas'),view=document.documentElement.dataset.osView;
    if(!canvas)return;
    let command=canvas.querySelector('.os-command-graph');
    if(view!=='sankey'){canvas.classList.remove('os-command-active');if(command)command.hidden=true;return}
    const steps=currentSteps();if(!steps.length)return;
    const field=currentField(),origin=currentOrigin();
    const milestoneSteps=steps.filter(step=>step.milestone_alias||/bpmn/i.test(step.source_type||''));
    const processes=sampled(milestoneSteps.length?milestoneSteps:steps,7);
    const systems=systemNames(steps),sources=unique([origin,...systems]).slice(0,6),targets=unique(systems.filter(name=>name!==origin)).slice(-6);
    if(!targets.length)targets.push('Nincs bizonyított célrendszer');
    const signature=[field,osState()?.category,steps.length,sources.join('|'),targets.join('|')].join('::');
    if(!command){command=document.createElement('section');command.className='os-command-graph';canvas.appendChild(command)}
    command.hidden=false;canvas.classList.add('os-command-active');
    if(command.dataset.signature===signature)return;command.dataset.signature=signature;
    command.innerHTML='<header><div><span>Teljes térkép</span><i>/</i><span>'+html(osState()?.category||'Aktuális scope')+'</span><i>/</i><b>'+html(field)+'</b></div><div class="os-command-actions"><button type="button" data-os-command="technical">Technikai topológia</button><button type="button" data-os-command="focus">⛶ Teljes nézet</button><button type="button" aria-label="További műveletek">•••</button></div></header><div class="os-command-head"><span><b>Első forrás</b><small>Forrásrendszerek és mezők</small></span><span><b>Folyamat</b><small>Transzformációk és lépések</small></span><span><b>Rendszerhatás</b><small>Célrendszerek és hatások</small></span></div><div class="os-command-stage">'+flowEdges(sources,processes,targets)+'<div class="os-node-column source">'+sources.map((item,index)=>flowNode('source',item,index,sources.length,index===0)).join('')+'</div><div class="os-node-column process">'+processes.map((item,index)=>flowNode('process',item,index,processes.length,index===0)).join('')+'</div><div class="os-node-column target">'+targets.map((item,index)=>flowNode('target',item,index,targets.length,index===0)).join('')+'</div><div class="os-command-map"><span></span><span></span><span></span></div><div class="os-command-controls"><button type="button" data-os-zoom="out">−</button><b>100%</b><button type="button" data-os-zoom="in">+</button><button type="button" data-os-command="fit">Fit</button><button type="button" data-os-command="legend">Jelmagyarázat</button></div></div>';
  }
  function decorateCommandLens(){
    const body=document.querySelector('#detailPanel>.body'),view=document.documentElement.dataset.osView;
    if(!body)return;
    let summary=body.querySelector('.os-command-lens');
    if(view!=='sankey'){body.classList.remove('os-command-lens-active');if(summary)summary.hidden=true;return}
    const steps=currentSteps(),field=currentField(),origin=currentOrigin(),systems=systemNames(steps),type=text('.impact-node.current small','Nincs feloldott típus');
    const signature=[field,origin,type,steps.length,systems.length].join('|');
    if(!summary){summary=document.createElement('section');summary.className='os-command-lens';body.prepend(summary)}
    summary.hidden=false;body.classList.add('os-command-lens-active');if(summary.dataset.signature===signature)return;summary.dataset.signature=signature;
    summary.innerHTML='<div class="os-lens-field"><span class="os-field-glyph">Aa</span><div><h3>'+html(field)+'</h3><small>'+html(origin)+'</small></div><strong>STATIC</strong></div><dl><div><dt>Első forrás</dt><dd>'+html(origin)+'</dd></div><div><dt>Jelenlegi típus</dt><dd>'+html(type)+'</dd></div><div><dt>Érintett rendszerek</dt><dd>'+systems.length+'</dd></div><div><dt>Folyamatlépések</dt><dd>'+steps.length+'</dd></div></dl><div class="os-lens-systems">'+systems.slice(0,7).map(name=>'<span>'+html(name)+'</span>').join('')+'</div><div class="os-confidence"><span>Bizonyítottság</span><b>STATIC EVIDENCE</b><i><u style="width:'+(Math.min(100,Math.max(5,Number(document.querySelector('.cat.active .conf')?.textContent||.7)*100)))+'%"></u></i></div><div class="os-lens-evidence"><b>Bizonyítéklánc</b><article><span>01</span><div><strong>Category scope</strong><small>'+html(osState()?.category||'—')+'</small></div></article><article><span>02</span><div><strong>Mezőazonosság</strong><small>'+html(field)+'</small></div></article><article><span>03</span><div><strong>Statikus lineage</strong><small>'+steps.length+' lépés · '+systems.length+' rendszer</small></div></article></div><button type="button" class="os-lens-expand" data-os-command="lens">Teljes bizonyítéklánc</button>';
  }
  function decorateStoryMap(){
    const canvas=document.getElementById('canvas'),view=document.documentElement.dataset.osView;if(!canvas)return;
    let story=canvas.querySelector('.os-story-map');
    if(view!=='bpmn'){canvas.classList.remove('os-story-active');if(story)story.hidden=true;return}
    const steps=currentSteps();if(!steps.length)return;
    const chosen=sampled(steps.filter(step=>step.milestone_alias||/bpmn/i.test(step.source_type||''))||steps,14);
    const effective=chosen.length?chosen:sampled(steps,14),lanes=unique(effective.map(step=>step.integration||step.component||'Belső folyamat')).slice(0,7);
    const signature=[osState()?.category,effective.map(step=>step.id).join('|')].join('::');
    if(!story){story=document.createElement('section');story.className='os-story-map';canvas.appendChild(story)}story.hidden=false;canvas.classList.add('os-story-active');if(story.dataset.signature===signature)return;story.dataset.signature=signature;
    const ribbon=effective.map((step,index)=>'<button type="button" data-os-step="'+html(step.id)+'" title="'+html(step.milestone_alias||step.name)+'">'+String(index+1).padStart(2,'0')+'</button>').join('');
    const laneRows=lanes.map((lane,laneIndex)=>{const members=effective.filter(step=>(step.integration||step.component||'Belső folyamat')===lane);return '<div class="os-story-lane"><header><span>◫</span><b>'+html(lane)+'</b><small>'+members.length+' lépés</small></header><div class="os-story-flow">'+members.map((step,index)=>'<button type="button" data-os-step="'+html(step.id)+'" style="--story-x:'+(10+index*(78/Math.max(1,members.length-1)))+'%"><span>'+String(step.sequence||index+1).padStart(2,'0')+'</span><b>'+html(step.milestone_alias||step.name)+'</b><small>'+html(step.component||step.source_type||'workflow')+'</small></button>').join('')+'</div></div>'}).join('');
    story.innerHTML='<header><div><span>Teljes folyamat</span><i>/</i><span>'+html(osState()?.category||'Aktuális category')+'</span><i>/</i><b>'+html(effective[0]?.milestone_alias||effective[0]?.name||'Folyamat')+'</b></div><div><button type="button" data-os-story="technical">Eredeti BPMN</button><button type="button" data-os-story="fit">Fit</button></div></header><nav class="os-story-ribbon"><b>'+effective.length+' milestone</b>'+ribbon+'</nav><div class="os-story-lanes">'+laneRows+'<div class="os-story-minimap">'+effective.slice(0,10).map(()=>'<i></i>').join('')+'</div></div><footer><span>○ Start esemény</span><span>□ Szolgáltatási feladat</span><span>◇ Gateway / ág</span><span>→ Szekvenciafolyam</span><span>⇢ Üzenet- vagy adatfolyam</span></footer>';
  }
  function decorateReferenceScreens(){decorateCommandGraph();decorateCommandLens();decorateStoryMap()}
  function decorateWorkbenches(){decorateMappingWorkbench();decorateLoaderAudit();decorateSystemsLandscape();decorateEvidenceWorkbench()}
  function setAttributeIfChanged(node,name,value){if(node&&node.getAttribute(name)!==value)node.setAttribute(name,value)}
  function sync(){
    const active=document.querySelector('#primaryViews [data-view][aria-selected="true"],#primaryViews [data-view].active');
    const view=active?active.dataset.view:'';document.documentElement.dataset.osView=view||'unknown';
    document.querySelectorAll('.os-rail-button[data-os-kind="view"]').forEach(button=>setAttributeIfChanged(button,'aria-current',button.dataset.osTarget===view?'page':'false'));
    document.querySelectorAll('.os-rail-button[data-os-kind="modal"]').forEach(button=>{
      const modal=document.getElementById(button.dataset.osTarget),open=!!modal&&(modal.classList.contains('open')||modal.getAttribute('aria-hidden')==='false');
      setAttributeIfChanged(button,'aria-pressed',String(open));
    });
    document.querySelectorAll('.os-top-nav-button[data-os-kind="view"]').forEach(button=>setAttributeIfChanged(button,'aria-current',button.dataset.osTarget===view?'page':'false'));
    const topEvidence=document.querySelector('.os-evidence-nav');if(topEvidence){const modal=document.getElementById('m-evidence');setAttributeIfChanged(topEvidence,'aria-pressed',String(!!modal&&(modal.classList.contains('open')||modal.getAttribute('aria-hidden')==='false')))}
    const classic=document.querySelector('.os-rail-link');if(classic)classic.href='dashboard_pro.html'+location.search+location.hash;
    decorateExport();decorateGraphGuide();decorateFocusMode();decorateBpmnRibbon();decorateField360();decorateWorkbenches();decorateReferenceScreens();
  }
  function decorateExport(){
    const intro=document.querySelector('#m-export .excel-intro');
    if(!intro||intro.querySelector('.os-export-badge'))return;
    const badge=document.createElement('span');badge.className='os-export-badge';badge.textContent='A hordozható HTML a Lineage OS designt kapja; az Excel és a common package változatlan.';intro.firstElementChild&&intro.firstElementChild.appendChild(badge);
  }
  function tagExportRequests(){
    const originalOpen=XMLHttpRequest.prototype.open,originalSend=XMLHttpRequest.prototype.send;
    if(originalSend.__lineageOsWrapped)return;
    XMLHttpRequest.prototype.open=function(method,url){this.__lineageOsUrl=String(url||'');return originalOpen.apply(this,arguments)};
    const wrapped=function(body){
      if(this.__lineageOsUrl&&this.__lineageOsUrl.indexOf('/api/export-artifact')>=0&&typeof body==='string'){
        try{const payload=JSON.parse(body);payload.uiVariant=VARIANT;body=JSON.stringify(payload)}catch(_error){}
      }
      return originalSend.call(this,body);
    };
    wrapped.__lineageOsWrapped=true;XMLHttpRequest.prototype.send=wrapped;
  }
  function init(){
    document.documentElement.dataset.uiVariant=VARIANT;
    buildRail();buildTopNavigation();decorateHeader();tagExportRequests();sync();
    document.body.classList.add('os-runtime-ready');
    let syncQueued=false;
    const queueSync=()=>{if(syncQueued)return;syncQueued=true;requestAnimationFrame(()=>{syncQueued=false;sync()})};
    const observer=new MutationObserver(queueSync);
    ['productHeader','layout','m-export','m-mapping','m-loader','m-repositories','m-flow','m-evidence','m-systems','m-manual'].forEach(id=>{const node=document.getElementById(id);if(node)observer.observe(node,{attributes:true,subtree:true,attributeFilter:['class','aria-selected','aria-hidden','aria-pressed']})});
    document.addEventListener('change',()=>setTimeout(queueSync,0),true);
    document.addEventListener('click',event=>{
      const fieldToggle=event.target.closest('.os-field360-toggle');
      if(fieldToggle){const technical=document.body.classList.toggle('os-field360-technical');fieldToggle.textContent=technical?'Field 360':'Technikai lineage'}
      const dock=event.target.closest('[data-os-dock]');if(dock)document.body.classList.toggle('os-focus-'+dock.dataset.osDock+'-open');
      const stepButton=event.target.closest('[data-os-step]');
      if(stepButton){const step=currentSteps().find(item=>String(item.id)===stepButton.dataset.osStep);if(step)proxyStep(step)}
      const command=event.target.closest('[data-os-command]');
      if(command){
        if(command.dataset.osCommand==='technical')document.body.classList.toggle('os-command-technical');
        if(command.dataset.osCommand==='focus')document.querySelector('.os-focus-toggle')?.click();
        if(command.dataset.osCommand==='lens')document.body.classList.toggle('os-lens-expanded');
        if(command.dataset.osCommand==='fit')document.querySelector('#canvasToolbar button[title*="vissza"],#canvasToolbar button[aria-label*="vissza"]')?.click();
      }
      const storyAction=event.target.closest('[data-os-story]');
      if(storyAction&&storyAction.dataset.osStory==='technical')document.body.classList.toggle('os-story-technical');
      setTimeout(queueSync,0);
    },true);
    [120,500,1400].forEach(delay=>setTimeout(queueSync,delay));
    // The shared Classic bootstrap decodes its payload asynchronously and may
    // stamp product metadata after this adapter mounts. Reassert only the
    // presentation label during that bounded bootstrap window.
    let brandTicks=0;const brandTimer=setInterval(()=>{decorateHeader();if(++brandTicks>=40)clearInterval(brandTimer)},250);
    window.addEventListener('hashchange',sync);window.addEventListener('popstate',sync);
  }
  try{if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init()}catch(error){console.error('Lineage OS additive shell failed; the Classic dashboard remains available.',error)}
})();

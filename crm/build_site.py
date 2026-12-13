"""Gera o CRM do site próprio (crm-site/) a partir do CRM do Claude (crm/index.html).

O site usa o Supabase (projeto lisbonwhisper-crm) para login e dados, com o mesmo
modelo de documentos: leads, base, pesq e config.
Correr:  python3 crm/build_site.py
"""
import pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT.parent / 'crm-site'
SB_URL = 'https://cvgvzepkzhcbkwobqodo.supabase.co'
SB_KEY = 'sb_publishable_NgWpirxMpW40J7f1LpyV5w_IEXFYSCY'  # chave pública (publishable): só funciona com as regras RLS

s = (ROOT / 'index.html').read_text()


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)


# metadados do Claude não servem fora do Claude
import re
s = re.sub(r'<meta name="claude:[^>]*>\n?', '', s)

s = re.sub(r'<div class="note" id="mudou">.*?</div>\n', '', s)

# ecrã de entrada e diálogos de conta
LOGIN = '''
<div id="login" hidden><div class="lgbox">
  <div class="lghd"><img src="logo.png" alt="Lisbon Whisper" width="208" height="42"><span>CRM de vendas</span></div>
  <form id="lgF" class="lgbd">
    <h1 style="font-size:28px;margin:0 0 6px">Entrar</h1>
    <p class="sub" style="margin:0 0 16px">Use o seu email e a sua palavra-passe.</p>
    <label>Email<input name="email" type="email" autocomplete="username" required></label>
    <label>Palavra-passe<input name="pass" type="password" autocomplete="current-password" required></label>
    <p id="lgE" class="lgerr" hidden></p>
    <button class="btn p" type="submit" style="width:100%;margin-top:6px">Entrar</button>
    <p class="sub" style="margin:14px 0 0;font-size:14px">Esqueceu-se da palavra-passe? Peça ao Pedro para a repor.</p>
  </form>
</div></div>
<dialog id="pwD"><form id="pwF" method="dialog">
  <div class="dh"><h2 style="margin:0">Escolher palavra-passe</h2></div>
  <div class="db"><p class="sub" id="pwMsg" style="margin:0 0 12px">Escolha uma palavra-passe só sua (mínimo 8 caracteres).</p>
    <div class="form"><label>Nova palavra-passe<input name="p1" type="password" minlength="8" autocomplete="new-password" required></label>
    <label>Repetir<input name="p2" type="password" minlength="8" autocomplete="new-password" required></label></div>
    <p id="pwE" class="lgerr" hidden></p></div>
  <div class="df"><span></span><div class="acts"><button type="button" class="btn" id="pwC">Cancelar</button><button type="submit" class="btn p">Guardar</button></div></div>
</form></dialog>
<dialog id="rsD"><form id="rsF" method="dialog">
  <div class="dh"><h2 style="margin:0">Repor palavra-passe</h2></div>
  <div class="db"><p class="sub" style="margin:0 0 12px">A pessoa entra com esta palavra-passe provisória e escolhe logo uma nova.</p>
    <div class="form"><label>Comercial<select name="email" id="rsW"></select></label>
    <label>Palavra-passe provisória<input name="p" minlength="8" required></label></div>
    <p id="rsE" class="lgerr" hidden></p></div>
  <div class="df"><span></span><div class="acts"><button type="button" class="btn" id="rsC">Cancelar</button><button type="submit" class="btn p">Repor</button></div></div>
</form></dialog>
<dialog id="ipD"><form id="ipF" method="dialog">
  <div class="dh"><h2 style="margin:0">Importar cópia de segurança</h2><button type="button" class="x" id="ipX" aria-label="Fechar">×</button></div>
  <div class="db"><p class="sub" style="margin:0 0 12px">Cole aqui o texto do botão «Copiar cópia de segurança». As empresas da cópia substituem as que já existem com o mesmo nome; as outras ficam.</p>
    <textarea id="ipT" style="min-height:220px;font-size:13px" placeholder='{"copia":…}'></textarea>
    <p id="ipE" class="sub" style="margin:10px 0 0"></p></div>
  <div class="df"><span></span><div class="acts"><button type="button" class="btn" id="ipC">Cancelar</button><button type="submit" class="btn p" id="ipGo">Importar</button></div></div>
</form></dialog>
'''
rep('<dialog id="dlg">', LOGIN + '<dialog id="dlg">')

CSS = '''
#login{position:fixed;inset:0;z-index:50;background:var(--bg);display:grid;place-items:center;padding:20px;overflow:auto}
.lgbox{width:min(420px,100%);background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;box-shadow:0 20px 60px #13294b22}
.lghd{background:var(--navy);padding:18px 22px;display:flex;align-items:center;gap:14px}
.lghd img{height:34px;width:auto}.lghd span{color:var(--gold);font-weight:900;font-size:11px;letter-spacing:.18em;text-transform:uppercase;border-left:1px solid #ffffff40;padding-left:14px}
.lgbd{padding:24px 22px;display:grid;gap:12px}
.lgerr{color:#b8321f;margin:0;font-size:15px}
.lgbd label{display:grid;gap:6px}.lgbd input{width:100%}
body.out header,body.out main{visibility:hidden}
</style>'''
rep('</style>', CSS)

# supabase-js antes do script principal
rep('<script>\n{\n', '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"></script>\n<script>\n{\n')

# o menu do nome substitui o «Quem és?» (mesmo sítio, mesmo aspeto)
rep('<select id="meSel" class="mesel" aria-label="Quem está a usar"><option value="">Quem és?</option></select>',
    '<select id="meSel" class="mesel" aria-label="A sua conta"><option value="">A entrar…</option></select>')
rep("fillSel($('#meSel'),'Quem és?',COM.map(c=>c.n));$('#meSel').value=me();$('#who').hidden=!!me()||!db;",
    "fillMe();$('#who').hidden=true;")
rep("const me=()=>{const v=store.get('crm-me')||'';return COM.some(c=>c.n===v)?v:''};",
    "let ME=null,SB=null;const me=()=>ME?.nome||'';")
rep("$('#meSel').addEventListener('input',e=>{store.set('crm-me',e.target.value);pInit=false;render()});",
    "$('#meSel').addEventListener('input',e=>{const v=e.target.value;e.target.value='me';if(v==='pw')openPw(false);else if(v==='rs')openRs();else if(v==='ip')openIp();else if(v==='out')SB.auth.signOut().then(()=>location.reload())});")

# arranque: login no Supabase em vez do Claude
old_boot_start = "const timer=setTimeout(()=>{st.textContent='A ligação está a demorar. Confirme que tem sessão iniciada no claude.ai.'},10000);"
rep(old_boot_start, "let timer;")
i = s.index("(async()=>{claude.use('user')")
j = s.index("$('#dlg').addEventListener('close',()=>rebuild());")
BOOT = r'''
function fillMe(){const el=$('#meSel');if(!ME){el.innerHTML='<option value="">A entrar…</option>';return}
 el.innerHTML=`<option value="me" hidden>${esc(ME.nome)}</option><option value="pw">Mudar palavra-passe</option>${ME.papel==='Founder'?'<option value="rs">Repor palavra-passe de alguém</option><option value="ip">Importar cópia de segurança</option>':''}<option value="out">Sair</option>`;el.value='me'}
function mkdb(sb){const cache={},subs={};
 const snap=c=>({metadata:{fromCache:false},docs:Object.entries(cache[c]||{}).map(([id,d])=>({id,data:()=>d}))});
 const fire=c=>{for(const f of subs[c]||[])f(snap(c))};
 sb.channel('docs').on('postgres_changes',{event:'*',schema:'public',table:'docs'},p=>{const r=p.new&&p.new.col?p.new:p.old;if(!r||!r.col)return;
  cache[r.col]=cache[r.col]||{};if(p.eventType==='DELETE')delete cache[r.col][r.id];else cache[r.col][r.id]=p.new.data;fire(r.col)}).subscribe();
 async function load(c){const out={};for(let from=0;;from+=1000){const{data,error}=await sb.from('docs').select('id,data').eq('col',c).range(from,from+999);if(error)throw error;for(const r of data)out[r.id]=r.data;if(data.length<1000)break}return out}
 return{collection:c=>({onSnapshot:(f,fail)=>{(subs[c]=subs[c]||[]).push(f);load(c).then(o=>{cache[c]={...o,...(cache[c]||{})};f(snap(c))}).catch(e=>fail&&fail(e))}}),
  doc:path=>{const k=path.indexOf('/');const c=path.slice(0,k),id=path.slice(k+1);return{
   set:async d=>{const{error}=await sb.from('docs').upsert({col:c,id,data:d});if(error)throw error;(cache[c]=cache[c]||{})[id]=d;fire(c)},
   delete:async()=>{const{error}=await sb.from('docs').delete().eq('col',c).eq('id',id);if(error)throw error;if(cache[c])delete cache[c][id];fire(c)}}},
  bulk:async rows=>{for(let i=0;i<rows.length;i+=200){const{error}=await sb.from('docs').upsert(rows.slice(i,i+200));if(error)throw error}}}}
let pwForced=false;
function openPw(forced){pwForced=forced;$('#pwC').hidden=forced;$('#pwE').hidden=true;$('#pwF').reset();$('#pwMsg').textContent=forced?'É a primeira vez que entra (ou a palavra-passe foi reposta). Escolha uma palavra-passe só sua, com 8 caracteres ou mais.':'Escolha uma nova palavra-passe, com 8 caracteres ou mais.';$('#pwD').showModal()}
$('#pwD').addEventListener('cancel',e=>{if(pwForced)e.preventDefault()});
$('#pwC').addEventListener('click',()=>$('#pwD').close());
$('#pwF').addEventListener('submit',async e=>{e.preventDefault();const f=e.target;const E=$('#pwE');E.hidden=true;
 if(f.p1.value!==f.p2.value){E.textContent='As duas palavras-passe não são iguais.';E.hidden=false;return}
 if(f.p1.value.length<8){E.textContent='Use pelo menos 8 caracteres.';E.hidden=false;return}
 const{error}=await SB.auth.updateUser({password:f.p1.value,data:{must_change:false}});
 if(error){E.textContent=/different|same/i.test(error.message)?'Escolha uma palavra-passe diferente da provisória.':'Não foi possível guardar: '+error.message;E.hidden=false;return}
 $('#pwD').close();toast('Palavra-passe guardada')});
function openRs(){$('#rsW').innerHTML=MEMBERS.filter(m=>m.email!==ME.email).map(m=>`<option value="${esc(m.email)}">${esc(m.nome)}</option>`).join('');$('#rsE').hidden=true;$('#rsF').reset();$('#rsD').showModal()}
$('#rsC').addEventListener('click',()=>$('#rsD').close());
$('#rsF').addEventListener('submit',async e=>{e.preventDefault();const f=e.target;const{error}=await SB.rpc('crm_reset_password',{p_email:f.email.value,p_pass:f.p.value});
 if(error){$('#rsE').textContent=error.message;$('#rsE').hidden=false;return}$('#rsD').close();toast('Palavra-passe reposta. Envie-a à pessoa por mensagem.')});
function openIp(){$('#ipT').value='';$('#ipE').textContent='';$('#ipGo').disabled=false;$('#ipD').showModal()}
$('#ipC').addEventListener('click',()=>$('#ipD').close());$('#ipX').addEventListener('click',()=>$('#ipD').close());
$('#ipF').addEventListener('submit',async e=>{e.preventDefault();let j;try{j=JSON.parse($('#ipT').value)}catch(x){$('#ipE').textContent='O texto colado não é uma cópia válida.';return}
 const rows=[];if(j.cols){for(const c of ['leads','base','pesq','config'])for(const[id,d]of Object.entries(j.cols[c]||{}))rows.push({col:c,id,data:d})}
 else if(Array.isArray(j.empresas)){for(const x of j.empresas){const{id,...d}=x;if(id)rows.push({col:'leads',id,data:d})}}
 if(!rows.length){$('#ipE').textContent='A cópia não tem dados.';return}
 $('#ipGo').disabled=true;$('#ipE').textContent=`A importar ${nf(rows.length)} registos…`;
 try{await db.bulk(rows);$('#ipD').close();toast(`Importados ${nf(rows.length)} registos`);setTimeout(()=>location.reload(),1200)}catch(x){$('#ipE').textContent='Erro ao importar: '+x.message;$('#ipGo').disabled=false}});
let MEMBERS=[];
async function startApp(session){
 const email=(session.user.email||'').toLowerCase();
 const{data:mem,error}=await SB.from('members').select('email,nome,papel');
 ME=(mem||[]).find(m=>m.email===email)||null;MEMBERS=mem||[];
 if(error||!ME){showLogin('Este email ainda não tem acesso ao CRM. Peça ao Pedro para o adicionar.');await SB.auth.signOut();return}
 document.body.classList.remove('out');$('#login').hidden=true;fillMe();render();
 if(session.user.user_metadata?.must_change)openPw(true);
 timer=setTimeout(()=>{st.hidden=false;st.textContent='A ligação está a demorar. Verifique a internet e recarregue a página.'},10000);
 db=mkdb(SB);
 const fail=()=>{clearTimeout(timer);st.hidden=false;st.textContent='Não foi possível ler os dados. Recarregue a página.'};
 db.collection('leads').onSnapshot(s=>{clearTimeout(timer);st.hidden=true;leadDocs={};for(const d of s.docs)leadDocs[d.id]=d.data();if(!s.metadata?.fromCache)leadsReady=true;later()},fail);
 db.collection('base').onSnapshot(s=>{baseChunks={};for(const d of s.docs)baseChunks[d.id]=d.data().rows||[];if(!s.metadata?.fromCache)baseReady=true;later()},fail);
 db.collection('pesq').onSnapshot(s=>{pesqDocs={};for(const d of s.docs)pesqDocs[d.id]=d.data().items||{};later()},fail);
 db.collection('config').onSnapshot(s=>{const d=s.docs.find(x=>x.id==='dist');cfg={rules:[],para:[],daily:20,days:'uteis',on:false,last:'',teto:40,inicial:0,...(d?d.data():{})};later()},fail);
}
function showLogin(msg){document.body.classList.add('out');$('#login').hidden=false;const E=$('#lgE');E.hidden=!msg;E.textContent=msg||''}
$('#lgF').addEventListener('submit',async e=>{e.preventDefault();const f=e.target;const b=f.querySelector('button');b.disabled=true;
 const{data,error}=await SB.auth.signInWithPassword({email:f.email.value.trim().toLowerCase(),password:f.pass.value});b.disabled=false;
 if(error){showLogin(/invalid/i.test(error.message)?'Email ou palavra-passe errados.':'Não foi possível entrar: '+error.message);return}
 startApp(data.session)});
(async()=>{
 if(!window.supabase){st.hidden=false;st.textContent='Não foi possível carregar a página. Verifique a internet.';return}
 SB=window.supabase.createClient('%URL%','%KEY%',{auth:{persistSession:true,autoRefreshToken:true}});
 const{data:{session}}=await SB.auth.getSession();
 if(session)startApp(session);else showLogin('');
})();
'''.replace('%URL%', SB_URL).replace('%KEY%', SB_KEY)
s = s[:i] + BOOT + s[j:]

# começa escondido até haver sessão
rep('<body>', '<body class="out">')

# textos que falavam do Claude
s = s.replace('no claude.ai', 'no CRM')

assert 'claude.use' not in s, 'ficou código do Claude'
OUT.mkdir(exist_ok=True)
(OUT / 'index.html').write_text(s)
for f in ['logo.png', 'icon.png']:
    shutil.copy(ROOT / f, OUT / f)
(OUT / '_headers').write_text('/*\n  X-Frame-Options: DENY\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: same-origin\n')
print('ok', len(s))

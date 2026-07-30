# -*- coding: utf-8 -*-
import json, io
from content3 import PEOPLE, PRIZES, BET_TARGETS, NICKNAMES, ORDERS, M

D = json.load(open('matrix.json'))
days, MX = D['days'], D['m']

people = []
for p in PEOPLE:
    m = MX[p['key']]
    people.append(dict(name=p['name'], epithet=p['epithet'], rank=p['rank'], myth=p['myth'],
        quotes=p['quotes'], tag=p['tag'], mark=p['mark'], ord=p['ord'],
        total=m['total'], d=m['days'], streak=m['streak'], rec=m['rec'],
        test=m['test'], final=m['vals'][29], vals=m['vals'], tons=round(m['total']*M/1000),
        gain=(round((m['vals'][29]/m['test']-1)*100) if (m['vals'][29] and m['test']) else None)))

grand = sum(p['total'] for p in people)
group = [sum(MX[k]['vals'][i] for k in MX if MX[k]['vals'][i] is not None) for i in range(30)]
prog = sorted([p for p in people if p['final'] and p['test']], key=lambda x: -x['gain'])

# реестр знаков: код -> кавалеры
holders = {k: [] for k in ORDERS}
for p in people:
    for o in p['ord']:
        holders[o].append(p['name'])

ICON = {}
_shield = {'zol':'#e6c266','plat':'#d6d8e2','stal':'#9fb2bf','zhel':'#8d8d93',
           'bron':'#b87c45','perv':'#8a7350','krov':'#a8434b'}
_star = ['gerakl','orakul','ogon','liniya','molch','otstup']
for k in ORDERS:
    if k in _shield:  ICON[k] = ('shield', _shield[k])
    elif k == 'd30':  ICON[k] = ('wreath', '#e6c266')
    elif k == 'x2':   ICON[k] = ('dbl',    '#e6c266')
    elif k in _star:  ICON[k] = ('star',   '#e6c266')
    else:             ICON[k] = ('diam',   '#c39a3c')

DATA = dict(days=days, people=people, group=group, grand=grand,
    prog=[dict(n=p['name'], t=p['test'], f=p['final'], g=p['gain']) for p in prog],
    prizes=PRIZES, bets=BET_TARGETS,
    nick=[dict(n=a, a=b) for a, b in NICKNAMES],
    orders={k: dict(t=v[0], d=v[1], h=holders[k], ic=ICON[k][0], c=ICON[k][1])
            for k, v in ORDERS.items()})

HTML = r'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Хроника ковровых побоищ · Спорт 35±</title>
<meta name="description" content="Тридцать дней, двадцать два человека, 32 804 повторения. Итоги челленджа «Отжимания».">
<style>
/* ============== ПАЛИТРА: правится целиком здесь ============== */
:root{
  --bg:#120709; --bg2:#1a0d11; --bg3:#231218;
  --ink:#efe4d2; --dim:#a08d74;
  --gold:#e6c266; --gold2:#c39a3c; --accent:#8e2f36; --accent2:#e0616a;
  --line:rgba(230,194,102,.18);
  --serif:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif;
  --sans:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --nav:216px;
}
/* ============================================================= */
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--serif);
  font-size:17px;line-height:1.6;overflow-x:hidden;
  background-image:radial-gradient(1100px 600px at 62% -6%,rgba(230,194,102,.085),transparent 62%);
  background-attachment:fixed}

nav{position:fixed;left:0;top:0;bottom:0;width:var(--nav);padding:34px 0 34px 26px;z-index:40;
  display:flex;flex-direction:column;justify-content:center;
  border-right:1px solid var(--line);background:rgba(18,7,9,.74);backdrop-filter:blur(8px)}
nav a{display:grid;grid-template-columns:32px 1fr;align-items:baseline;gap:8px;text-decoration:none;
  padding:7px 0 7px 10px;margin-left:-12px;font-family:var(--sans);font-size:10px;letter-spacing:.16em;
  text-transform:uppercase;color:var(--dim);opacity:.5;transition:.3s;border-left:2px solid transparent}
nav a i{font-style:normal;font-family:var(--serif);font-size:13px;color:var(--gold2)}
nav a:hover{opacity:.85}
nav a.act{opacity:1;color:var(--gold);border-left-color:var(--gold)}
nav a.act i{color:var(--gold)}
nav .brand{font-size:12px;letter-spacing:.2em;color:var(--gold2);text-transform:uppercase;
  margin-bottom:20px;opacity:.75}

main{margin-left:var(--nav)}
.wrap{max-width:830px;margin:0 auto;padding:0 34px}
section{padding:86px 0;border-top:1px solid var(--line)}
section:first-of-type{border-top:0}

.tier{font-family:var(--sans);font-size:10px;letter-spacing:.34em;text-transform:uppercase;
  color:var(--gold2);margin:0 0 14px}
h1{font-size:clamp(31px,6.4vw,66px);line-height:1;margin:0;font-weight:400;letter-spacing:-.02em}
h2{font-size:clamp(25px,4.4vw,38px);line-height:1.08;margin:0 0 18px;font-weight:400;letter-spacing:-.01em}
h3{font-weight:400}
p{margin:0 0 16px;max-width:64ch}
b,strong{color:var(--gold);font-weight:600}
.lead{font-size:19px}
.q{border-left:2px solid var(--gold2);padding-left:15px;margin:16px 0;font-style:italic;max-width:58ch}
.qa{font-family:var(--sans);font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold2);
  margin-top:-8px;padding-left:17px}

/* донесение */
.hero{min-height:100svh;display:flex;flex-direction:column;justify-content:center;padding:78px 0 40px}
.kick{font-family:var(--sans);font-size:10px;letter-spacing:.4em;text-transform:uppercase;color:var(--gold2)}
.bigno{font-size:clamp(66px,14vw,158px);line-height:.88;color:var(--gold);font-variant-numeric:tabular-nums;
  margin:34px 0 4px;letter-spacing:-.035em;text-shadow:0 0 70px rgba(230,194,102,.2)}
.bigcap{font-family:var(--sans);font-size:11px;letter-spacing:.26em;text-transform:uppercase;color:var(--dim)}
.hstats{display:flex;flex-wrap:wrap;gap:36px;margin-top:38px;padding-top:26px;border-top:1px solid var(--line)}
.hstats div{font-family:var(--sans)}
.hstats .v{font-family:var(--serif);font-size:30px;color:var(--gold);line-height:1}
.hstats .k{font-size:10px;letter-spacing:.15em;text-transform:uppercase;color:var(--dim);margin-top:6px}

/* строй */
.sortbar{display:flex;gap:0;margin:0 0 2px;flex-wrap:wrap}
.sortbar button{background:none;border:1px solid var(--line);border-right:0;color:var(--dim);
  font-family:var(--sans);font-size:9.5px;letter-spacing:.15em;text-transform:uppercase;padding:8px 13px;
  cursor:pointer;transition:.2s}
.sortbar button:last-child{border-right:1px solid var(--line)}
.sortbar button:hover{color:var(--gold)}
.sortbar button.on{color:var(--bg);background:var(--gold2);border-color:var(--gold2)}
.rows{border:1px solid var(--line);border-bottom:0}
.row{display:grid;grid-template-columns:28px 1fr 138px 84px;gap:14px;align-items:center;
  padding:13px 16px;border-bottom:1px solid var(--line);cursor:pointer;transition:background .2s;
  background:var(--bg2)}
.row:hover{background:var(--bg3)}
.row .rk{font-size:11.5px;color:var(--gold2);opacity:.65;letter-spacing:.06em}
.row .nm{font-size:18px;line-height:1.2}
.row .ep{font-family:var(--sans);font-size:8.5px;letter-spacing:.15em;text-transform:uppercase;
  color:var(--gold2);opacity:.85;margin-top:3px}
.row .meta{font-family:var(--sans);font-size:10.5px;color:var(--dim);letter-spacing:.04em}
.row .tot{font-size:21px;color:var(--gold);font-variant-numeric:tabular-nums;text-align:right;line-height:1.05}
.row .tot small{display:block;font-family:var(--sans);font-size:9px;letter-spacing:.1em;
  color:var(--dim);text-transform:uppercase;margin-top:5px}
.nmline{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.md{width:15px;height:15px;flex:none;display:block}
.meds{display:inline-flex;gap:5px;align-items:center}
.rhead{display:grid;grid-template-columns:28px 1fr 138px 84px;gap:14px;padding:9px 16px;
  border:1px solid var(--line);border-bottom:0;background:var(--bg2);
  font-family:var(--sans);font-size:9px;letter-spacing:.18em;text-transform:uppercase;color:var(--gold2)}
.rhead .r{text-align:right}
.hint{font-family:var(--sans);font-size:11.5px;color:var(--dim);margin:10px 0 16px;letter-spacing:.03em}
.vol{height:3px;background:linear-gradient(90deg,var(--gold2),var(--gold));opacity:.5;margin-top:7px;
  transition:width .9s cubic-bezier(.2,.8,.2,1)}

/* модалка */
.ovl{position:fixed;inset:0;background:rgba(8,3,5,.9);backdrop-filter:blur(5px);z-index:60;
  display:none;justify-content:center;padding:22px 16px;overflow-y:auto}
.ovl.on{display:flex}
.detail{background:#170c11;border:1px solid var(--line);max-width:700px;width:100%;padding:30px 30px 34px;
  position:relative;margin:auto;box-shadow:0 30px 90px rgba(0,0,0,.75);
  animation:pop .3s cubic-bezier(.2,.9,.3,1)}
@keyframes pop{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.detail h3{font-size:clamp(23px,5vw,31px);margin:0 0 3px}
.ep2{font-family:var(--sans);font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold2);
  margin-bottom:20px;line-height:1.6}
.mini{display:flex;flex-wrap:wrap;gap:22px;margin:0 0 22px}
.mini .mv{font-size:24px;color:var(--gold);line-height:1}
.mini .mk{font-family:var(--sans);font-size:9px;letter-spacing:.15em;text-transform:uppercase;
  color:var(--dim);margin-top:4px}
.mark{border:1px solid var(--line);background:rgba(230,194,102,.05);padding:13px 16px;margin:22px 0;
  font-size:16px}
.mark b{display:block;font-family:var(--sans);font-size:9px;letter-spacing:.22em;color:var(--gold2);
  text-transform:uppercase;margin-bottom:7px;font-weight:400}
.ords{display:flex;flex-wrap:wrap;gap:7px;margin:18px 0 4px}
.ordb{border:1px solid var(--gold2);padding:5px 10px 5px 8px;font-family:var(--sans);font-size:10px;
  letter-spacing:.1em;text-transform:uppercase;color:var(--gold);background:rgba(230,194,102,.06);
  display:inline-flex;align-items:center;gap:6px}
.ordb em{font-style:normal;color:var(--dim);text-transform:none;letter-spacing:0;font-size:10.5px}
.xbtn{position:absolute;top:10px;right:15px;font-family:var(--sans);font-size:19px;color:var(--gold2);
  cursor:pointer;padding:6px;line-height:1}

/* интерактивный график */
.chartbox{position:relative;margin:6px 0 4px;user-select:none}
.chartbox svg{display:block;width:100%;height:200px}
.tip{position:absolute;pointer-events:none;background:#0a0406;border:1px solid var(--gold2);
  padding:5px 9px;font-family:var(--sans);font-size:11px;color:var(--gold);white-space:nowrap;
  transform:translate(-50%,-135%);opacity:0;transition:opacity .12s}
.tip.on{opacity:1}
.clegend{display:flex;gap:16px;flex-wrap:wrap;font-family:var(--sans);font-size:10px;color:var(--dim);
  letter-spacing:.08em;margin-top:6px}

/* смотр */
.prow{display:grid;grid-template-columns:150px 1fr 52px;gap:13px;align-items:center;padding:9px 0;
  border-bottom:1px solid rgba(230,194,102,.08)}
.prow .nm{font-size:14.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.barline{display:grid;grid-template-columns:1fr auto;align-items:center;gap:9px}
.barline+.barline{margin-top:5px}
.bar{height:10px;transition:width 1.1s cubic-bezier(.2,.8,.2,1)}
.bar.was{background:rgba(160,141,116,.26)}
.bar.now{background:linear-gradient(90deg,var(--gold2),var(--gold))}
.blab{font-family:var(--sans);font-size:10.5px;color:var(--dim)}
.blab.hi{color:var(--gold);font-size:12.5px}
.pct{font-family:var(--sans);font-size:12px;color:var(--gold);text-align:right}

/* жаровня */
.chron{display:flex;align-items:flex-end;gap:2px;height:158px;margin:26px 0 7px}
.chron .d{flex:1;background:linear-gradient(180deg,var(--gold2),rgba(195,154,60,.22));min-height:2px;
  transition:height 1s cubic-bezier(.2,.8,.2,1);position:relative}
.chron .d.f{background:linear-gradient(180deg,#f4d78e,var(--accent))}
.chron .d.l{background:linear-gradient(180deg,#fff2c9,var(--gold))}
.chron .d:hover::after{content:attr(data-t);position:absolute;bottom:calc(100% + 7px);left:50%;
  transform:translateX(-50%);background:#0a0406;border:1px solid var(--line);color:var(--gold);
  font-family:var(--sans);font-size:11px;padding:4px 8px;white-space:nowrap;z-index:5}
.axis{display:flex;justify-content:space-between;font-family:var(--sans);font-size:10px;color:var(--dim);
  letter-spacing:.08em}
.four{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--line);
  border:1px solid var(--line);margin:30px 0}
.four div{background:var(--bg2);padding:20px 18px}
.four .v{font-size:29px;color:var(--gold);line-height:1}
.four .k{font-family:var(--sans);font-size:9.5px;letter-spacing:.15em;text-transform:uppercase;
  color:var(--dim);margin-top:8px}

/* наградной лист */
.prizes{border-top:1px solid var(--line)}
.prize{padding:24px 0;border-bottom:1px solid var(--line)}
.prize .t{font-family:var(--sans);font-size:10px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold2)}
.prize .w{font-size:27px;color:var(--gold);margin:7px 0 9px;line-height:1.1}
.prize .d{font-size:16px;color:var(--ink);opacity:.92;max-width:66ch}
.toggle{font-family:var(--sans);font-size:10px;letter-spacing:.18em;text-transform:uppercase;
  color:var(--gold);border-bottom:1px solid var(--gold2);cursor:pointer;margin-left:6px;white-space:nowrap}
.reg{margin-top:20px;border:1px solid var(--line)}
.reg .rh{display:grid;grid-template-columns:230px 1fr;gap:14px;padding:11px 16px;
  border-bottom:1px solid var(--line);font-family:var(--sans);font-size:9.5px;letter-spacing:.18em;
  text-transform:uppercase;color:var(--gold2);background:var(--bg2)}
.reg .rr{display:grid;grid-template-columns:230px 1fr;gap:14px;padding:11px 16px;
  border-bottom:1px solid rgba(230,194,102,.09);font-size:14.5px;align-items:baseline}
.reg .rr:last-child{border-bottom:0}
.reg .rr .a{color:var(--gold)}
.reg .rr .b{color:var(--dim);font-size:13.5px}
.reg .rr .b i{font-style:normal;color:var(--ink);opacity:.8}

/* гадатели */
.bt{margin:0 0 32px;padding-bottom:24px;border-bottom:1px solid rgba(230,194,102,.09)}
.bt:last-child{border-bottom:0}
.bt .h{display:flex;justify-content:space-between;align-items:baseline;gap:14px;margin-bottom:14px}
.bt .h b{font-family:var(--serif);font-size:20px;color:var(--ink);font-weight:400}
.bt .h em{font-family:var(--sans);font-size:11px;letter-spacing:.14em;text-transform:uppercase;font-style:normal}
.bt .h em.u{color:var(--gold)} .bt .h em.o{color:var(--accent2)}
.scale{position:relative;height:52px;border-bottom:1px solid var(--line)}
.bmk{position:absolute;bottom:17px;transform:translateX(-50%);text-align:center}
.bmk i{display:block;width:9px;height:9px;border-radius:50%;background:var(--dim);margin:0 auto 4px}
.bmk b{font-family:var(--sans);font-size:10.5px;color:var(--dim);font-weight:400}
.fact{position:absolute;top:0;bottom:0;width:2px;background:var(--accent);transform:translateX(-50%)}
.fact b{position:absolute;top:-3px;left:7px;font-family:var(--sans);font-size:11px;letter-spacing:.1em;
  color:var(--accent2);white-space:nowrap;font-weight:400}
.delta{position:absolute;bottom:11px;height:3px;opacity:.5}
.delta.u{background:linear-gradient(90deg,rgba(230,194,102,.12),var(--gold))}
.delta.o{background:linear-gradient(90deg,var(--accent),rgba(142,47,54,.12))}
.bt .n{font-size:14.5px;color:var(--dim);margin-top:11px;max-width:64ch}

/* командование */
.nicks{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0}
.nick{border:1px solid var(--line);padding:7px 12px;font-size:14.5px;background:var(--bg2);transition:.2s}
.nick:hover{border-color:var(--gold2);color:var(--gold)}
.nick span{display:block;font-family:var(--sans);font-size:9px;letter-spacing:.1em;color:var(--dim);
  text-transform:uppercase;margin-top:3px}

/* приписка */
.post{text-align:center}
.post p{margin-left:auto;margin-right:auto}
.halo{width:100%;max-width:460px;margin:0 auto 10px}
.finq{font-size:clamp(21px,3.8vw,30px);line-height:1.32;max-width:22ch;margin:44px auto 0}
.sig{font-family:var(--sans);font-size:10px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold2);
  margin-top:18px}
footer{padding:48px 0 80px;text-align:center;color:var(--dim);font-family:var(--sans);font-size:11px;
  letter-spacing:.1em;border-top:1px solid var(--line);margin-left:var(--nav)}

.reveal{opacity:0;transform:translateY(18px);transition:opacity .7s,transform .7s}
.reveal.in{opacity:1;transform:none}

@media(max-width:900px){
  :root{--nav:0px}
  nav{position:sticky;top:0;left:auto;bottom:auto;width:100%;height:auto;flex-direction:row;
    overflow-x:auto;padding:9px 12px;border-right:0;border-bottom:1px solid var(--line);
    justify-content:flex-start;scrollbar-width:none}
  nav::-webkit-scrollbar{display:none}
  nav .brand{display:none}
  nav a{grid-template-columns:auto;padding:6px 12px;margin:0;border-left:0;
    border-bottom:2px solid transparent;white-space:nowrap;font-size:9.5px}
  nav a i{display:none}
  nav a.act{border-left:0;border-bottom-color:var(--gold)}
  main,footer{margin-left:0}
  .wrap{padding:0 19px}
  section{padding:54px 0}
  body{font-size:16px}
  .row{grid-template-columns:22px 1fr 84px;gap:10px;padding:12px 11px}
  .row .tot small{font-size:8px;letter-spacing:.06em}
  .row .meta{display:none}
  .rhead{grid-template-columns:22px 1fr 84px;gap:10px;padding:9px 11px}
  .rhead div:nth-child(3){display:none}
  .md{width:13px;height:13px}
  .row .nm{font-size:16px}
  .row .tot{font-size:18px}
  .prow{grid-template-columns:84px 1fr 40px;gap:8px}
  .prow .nm{font-size:12px;white-space:normal;line-height:1.24}
  .blab{font-size:10px}.blab.hi{font-size:11px}.pct{font-size:10.5px}
  .reg .rh,.reg .rr{grid-template-columns:1fr;gap:3px}
  .reg .rh{display:none}
  .chron{height:118px}
  .chartbox svg{height:170px}
  .detail{padding:26px 18px 28px}
}
</style>
</head>
<body>

<svg style="position:absolute;width:0;height:0" aria-hidden="true">
 <symbol id="i-shield" viewBox="0 0 24 24">
   <path d="M12 2.2 3.6 5.4v6.1c0 5.2 3.5 9 8.4 10.3 4.9-1.3 8.4-5.1 8.4-10.3V5.4z"
     fill="currentColor" opacity=".2"/>
   <path d="M12 2.2 3.6 5.4v6.1c0 5.2 3.5 9 8.4 10.3 4.9-1.3 8.4-5.1 8.4-10.3V5.4z"
     fill="none" stroke="currentColor" stroke-width="1.6"/></symbol>
 <symbol id="i-wreath" viewBox="0 0 24 24">
   <path d="M8.4 20C4.6 18 2.8 13.4 4.4 8.6 5.4 5.6 7.6 3.4 10 2.4" fill="none"
     stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
   <path d="M15.6 20c3.8-2 5.6-6.6 4-11.4-1-3-3.2-5.2-5.6-6.2" fill="none"
     stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
   <circle cx="12" cy="12.5" r="2.4" fill="currentColor"/></symbol>
 <symbol id="i-dbl" viewBox="0 0 24 24">
   <path d="M5 13.5 12 7l7 6.5M5 19l7-6.5 7 6.5" fill="none" stroke="currentColor"
     stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
 <symbol id="i-star" viewBox="0 0 24 24">
   <path d="M12 2.4 14.7 9h6.9l-5.6 4.2 2.1 6.8-6.1-4.1-6.1 4.1 2.1-6.8L2.4 9h6.9z"
     fill="currentColor" opacity=".25"/>
   <path d="M12 2.4 14.7 9h6.9l-5.6 4.2 2.1 6.8-6.1-4.1-6.1 4.1 2.1-6.8L2.4 9h6.9z"
     fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></symbol>
 <symbol id="i-diam" viewBox="0 0 24 24">
   <path d="M12 2.6 21.4 12 12 21.4 2.6 12z" fill="currentColor" opacity=".16"/>
   <path d="M12 2.6 21.4 12 12 21.4 2.6 12z" fill="none" stroke="currentColor" stroke-width="1.6"/>
   <circle cx="12" cy="12" r="1.9" fill="currentColor"/></symbol>
</svg>

<nav>
  <div class="brand">Спорт&nbsp;35±</div>
  <a href="#t1"><i>I</i><span>Донесение</span></a>
  <a href="#t2"><i>II</i><span>Строй</span></a>
  <a href="#t3"><i>III</i><span>Жаровня</span></a>
  <a href="#t4"><i>IV</i><span>Смотр</span></a>
  <a href="#t5"><i>V</i><span>Гадатели</span></a>
  <a href="#t6"><i>VI</i><span>Наградной лист</span></a>
  <a href="#t7"><i>VII</i><span>Командование</span></a>
  <a href="#t8"><i>✦</i><span>Приписка</span></a>
</nav>

<main>

<!-- I -->
<div class="wrap"><section class="hero" id="t1">
  <div class="kick">Спорт 35± · 29 июня — 28 июля 2026 · Ярус I · Донесение</div>
  <h1>ХРОНИКА<br>КОВРОВЫХ ПОБОИЩ</h1>
  <div class="bigno" id="hero-no">0</div>
  <div class="bigcap">сшибок с полом · тридцать суток · один противник</div>
  <p class="lead" style="margin-top:32px;max-width:47ch">Пол не отступил ни на сантиметр.
  Именно поэтому все, кто дошёл до конца, стали вдвое сильнее.</p>
  <div class="hstats">
    <div><div class="v">22</div><div class="k">вышли на ковёр</div></div>
    <div><div class="v">6</div><div class="k">не пропустили ни дня</div></div>
    <div><div class="v">390</div><div class="k">видеопротокола</div></div>
    <div><div class="v">1 706</div><div class="k">тонн отжато от пола</div></div>
  </div>
</section></div>

<div class="wrap"><section class="reveal">
  <p class="lead">Каждый выжал максимум до отказа и получил план на тридцать дней:
  столько-то в сутки, плюс столько-то ежедневно. План не предусматривал отпусков, перелётов,
  клеща и двух удалённых коренных зубов.</p>
  <p>Из двадцати двух до конца дошли тринадцать.</p>
</section></div>

<!-- II -->
<div class="wrap"><section class="reveal" id="t2">
  <div class="tier">Ярус II · Строй</div>
  <h2>Строй</h2>
  <p>Сумма — не заслуга, а обстоятельство: у кого-то месяц был свободнее. Заслуги —
  значки рядом с именем.</p>
  <div class="sortbar" id="sortbar"></div>
  <div class="hint">Кнопка перестраивает строй и меняет то, что показано в третьей колонке.
  Клик по бойцу открывает личное дело.</div>
  <div class="rhead" id="rhead"></div>
  <div class="rows" id="rows"></div>
</section></div>

<!-- III -->
<div class="wrap"><section class="reveal" id="t3">
  <div class="tier">Ярус III · Жаровня</div>
  <h2>Жаровня</h2>
  <p class="lead">На двадцать третий день объявили набор на четыре дня вслепую:
  задание приходит утром, вперёд не заглядывать.</p>
  <div class="q">Что делаешь завтра — узнаешь завтра утром. Послезавтра — послезавтра.
  Заранее не скажу, и не проси: ты подписался не на цифры, а на четыре дня.
  Отдых между подходами держи короткий. Легче не станет.</div>
  <p>Записались одиннадцать. Вместе с набором Тренер сменил лексикон: вместо схемы подходов
  в чат пошли «своих не бросают», «четверть мили» и «асфальт помнит всё».
  К вечеру второго дня в том же регистре отвечал весь чат.</p>
  <div class="four">
    <div><div class="v">1 713</div><div class="k">22 июля — пик месяца</div></div>
    <div><div class="v">5 617</div><div class="k">за четыре дня жаровни</div></div>
    <div><div class="v">280</div><div class="k">рекорд суток, 25 июля</div></div>
    <div><div class="v">0</div><div class="k">нажали «не потяну»</div></div>
  </div>
  <p>Двадцать второго июля вышло 1 713 — больше, чем в любой другой день. Двадцать шестого
  и двадцать седьмого объём падает вчетверо: разгрузка перед смотром.</p>
  <div class="chron" id="chron"></div>
  <div class="axis"><span>29 июня</span><span>13 июля</span><span>28 июля</span></div>
  <p style="margin-top:26px">Итог жаровни сформулировал Владимир Шабалкин, на третий день:</p>
  <div class="q">Учти, пожалуйста, противоречивость человеческой натуры.
  После ста повторений «своих не бросают» очень хочется бросить.</div>
</section></div>

<!-- IV -->
<div class="wrap"><section class="reveal" id="t4">
  <div class="tier">Ярус IV · Смотр</div>
  <h2>Смотр</h2>
  <p class="lead">Двадцать восьмого июля считали не объём, а максимум за один подход —
  ту же самую цифру, которая месяц назад была входным билетом.</p>
  <div id="prog"></div>
  <p style="margin-top:26px">Тринадцать вышли, тринадцать превзошли себя. Средний максимум группы:
  <b>30 на входе, 59 на выходе</b>. На месте остались только представления участников
  о собственных возможностях — и вот с этим у нас есть отдельные цифры.</p>
</section></div>

<!-- V -->
<div class="wrap"><section class="reveal" id="t5">
  <div class="tier">Ярус V · Гадатели</div>
  <h2>Гадатели</h2>
  <p>За сутки до смотра открылись закрытые ставки: сколько кто выжмет. Кто на кого ставил —
  остаётся тайной. Насколько промахнулся — уже нет.</p>
  <div id="bets" style="margin-top:30px"></div>
  <p style="margin-top:8px">Сложите прогнозы, сложите факты: чат недооценил собственную группу.
  Переоценили троих — ровно тех, чьи видео смотрели каждый день. Всех прочих недооценили,
  а Никиту — вдвое. Наблюдение за человеком месяц подряд повышает точность прогноза
  только в сторону занижения.</p>
</section></div>

<!-- VI -->
<div class="wrap"><section class="reveal" id="t6">
  <div class="tier">Ярус VI · Наградной лист</div>
  <h2>Наградной лист</h2>
  <p>Шесть главных призов и сорок знаков. За участие не выдан ни один.</p>
  <div class="prizes" id="prizes"></div>
  <h3 style="font-size:20px;margin:44px 0 4px">Реестр знаков</h3>
  <p style="color:var(--dim);font-size:15px">Сорок три позиции — полный перечень того, чем можно
  оправдать месяц лежания на ковре. <span class="toggle" id="regt">раскрыть реестр</span></p>
  <div class="reg" id="reg" style="display:none"></div>
</section></div>

<!-- VII -->
<div class="wrap"><section class="reveal" id="t7">
  <div class="tier">Ярус VII · Командование</div>
  <h2>Командование</h2>
  <p class="lead">Всем этим руководил бот, который за месяц не отжался ни разу.</p>
  <p>Он выдавал задания, пересчитывал объёмы, придумывал секретные задания — пятьдесят четыре штуки,
  и каждое из них знал весь чат, потому что выдавались они в общей ленте. Этот парадокс участники
  обсуждали неделю и так и не добились ответа.</p>
  <p>На двадцать седьмой день командование сломалось: провайдер сменил модель без предупреждения,
  бот перешёл на заготовленные заглушки, начал выдавать вчерашние задания и путать людей местами.
  Чат поставил диагноз — «летнее обострение» — и продолжил отжиматься по последнему исправному приказу.</p>
  <p style="color:var(--dim);font-size:15px;margin-top:28px">Собственным именем его почти не называли.
  Двенадцать позывных из тридцати девяти:</p>
  <div class="nicks" id="nicks"></div>
  <p>Ни один участник за месяц не пожаловался на нагрузку. Жаловались исключительно на бота.
  Двадцать два человека месяц терпели программу, потому что было куда девать раздражение.</p>
</section></div>

<!-- VIII -->
<div class="wrap"><section class="reveal post" id="t8">
  <div class="tier">Приписка на полях</div>
  <svg class="halo" viewBox="0 0 460 74" fill="none">
    <path d="M8 72 Q230 -10 452 72" stroke="var(--gold2)" stroke-width="1" opacity=".5"/>
    <circle cx="230" cy="20" r="3" fill="var(--gold)"/>
  </svg>
  <h2 style="margin-bottom:14px">Лев Грин</h2>
  <p style="max-width:50ch">Тридцать дней из тридцати. 1 822 повторения. Максимум с 20 до 45.
  Ровно 45 секунд отдыха между подходами — весь месяц, без единого исключения.</p>
  <p style="max-width:50ch"><b>В эти же тридцать дней у него родился сын.</b></p>
  <p style="max-width:53ch;color:var(--dim)">Единственный участник, который за месяц увеличил
  не только личный максимум. Цифры, к сожалению, есть только по одному из двух пунктов.</p>
  <p style="max-width:53ch;color:var(--dim)">Мальчик родился в месяц, когда его отец 1 822 раза
  отбился от пола, а двадцать один взрослый человек в отцовском телефоне занимался тем же
  и снимал это на видео. Первое время лучше не объяснять.</p>
  <div class="finq">Своих не бросают.<br>Дожимай.</div>
  <div class="sig">@AngryCoachBot · последний исправный приказ</div>
</section></div>

</main>
<footer>ХРОНИКА КОВРОВЫХ ПОБОИЩ · СПОРТ 35± · 29.06.2026 — 28.07.2026 · 32 804 ПОВТОРЕНИЯ</footer>

<div class="ovl" id="ovl"><div class="detail" id="detail"></div></div>

<script>
const D=__DATA__, O=D.orders;
const nf=n=>n.toLocaleString('ru-RU').replace(/ /g,' ');

/* ---------- СТРОЙ ---------- */
const SORTS=[['total','по объёму'],['d','по дням'],['rec','по рекорду'],['gain','по приросту'],['ord','по знакам']];
let cur='total';
document.getElementById('sortbar').innerHTML=SORTS.map(s=>
  `<button data-s="${s[0]}">${s[1]}</button>`).join('');
const maxTot=Math.max(...D.people.map(p=>p.total));
function draw(){
  const list=[...D.people].sort((a,b)=>{
    if(cur==='ord') return b.ord.length-a.ord.length || b.total-a.total;
    if(cur==='gain') return (b.gain||-1)-(a.gain||-1) || b.total-a.total;
    return (b[cur]||0)-(a[cur]||0) || b.total-a.total;
  });
  const colname={total:'сводка',d:'дней и серия',rec:'рекорд суток',
                 gain:'прирост максимума',ord:'знаков'}[cur];
  document.getElementById('rhead').innerHTML=
    `<div>№</div><div>боец и знаки</div><div>${colname}</div><div class="r">повторений и дней</div>`;
  document.getElementById('rows').innerHTML=list.map((p,i)=>{
    const idx=D.people.indexOf(p);
    const meta = cur==='gain' ? (p.gain?'+'+p.gain+'%':'не выходил на смотр')
              : cur==='rec'  ? p.rec+' за сутки'
              : cur==='d'    ? p.d+' дней · серия '+p.streak
              : cur==='ord'  ? p.ord.length+' знака'
              : p.tag;
    return `<div class="row" data-i="${idx}">
      <div class="rk">${i+1}</div>
      <div><div class="nmline"><span class="nm">${p.name}</span>
        <span class="meds">${p.ord.map(o=>
          `<svg class="md" style="color:${O[o].c}"><title>${O[o].t}</title>
           <use href="#i-${O[o].ic}"/></svg>`).join('')}</span></div>
        <div class="ep">${p.epithet}</div>
        <div class="vol" style="width:${p.total/maxTot*100}%"></div></div>
      <div class="meta">${meta}</div>
      <div class="tot">${nf(p.total)}<small>${p.d} из 30 дней</small></div>
    </div>`;
  }).join('');
}
draw();
document.getElementById('sortbar').addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b) return;
  cur=b.dataset.s; draw();
  document.querySelectorAll('#sortbar button').forEach(x=>x.classList.toggle('on',x===b));
});
document.querySelector('#sortbar button').classList.add('on');

/* ---------- ИНТЕРАКТИВНЫЙ ГРАФИК ---------- */
function chart(p,id){
  const W=680,H=200,L=34,R=8,T=16,B=22;
  const vals=p.vals, mx=Math.max(...vals.filter(v=>v!==null));
  const x=i=>L+(i/29)*(W-L-R), y=v=>T+(1-v/mx)*(H-T-B);
  let segs=[],cur=[];
  vals.forEach((v,i)=>{ if(v===null){if(cur.length)segs.push(cur);cur=[];return;} cur.push([x(i),y(v)]); });
  if(cur.length)segs.push(cur);
  const recI=vals.indexOf(p.rec), fill=vals.filter(v=>v===null).length<5;
  const gy=[0,Math.round(mx/2),mx];
  return `<div class="chartbox" id="${id}">
  <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
    <rect x="${x(23)}" y="${T}" width="${x(26)-x(23)}" height="${H-T-B}" fill="var(--accent)" opacity=".16"/>
    ${gy.map(g=>`<line x1="${L}" x2="${W-R}" y1="${y(g)}" y2="${y(g)}" stroke="var(--line)" stroke-width="1"/>
      <text x="0" y="${y(g)+4}" fill="var(--dim)" font-size="10" font-family="sans-serif">${g}</text>`).join('')}
    ${[0,9,19,29].map(i=>`<text x="${x(i)}" y="${H-6}" fill="var(--dim)" font-size="10"
      font-family="sans-serif" text-anchor="middle">${i+1}</text>`).join('')}
    ${segs.filter(s=>s.length>1).map(s=>{
      const d=s.map((q,k)=>(k?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)).join(' ');
      return (fill?`<path d="${d} L${s[s.length-1][0].toFixed(1)} ${H-B} L${s[0][0].toFixed(1)} ${H-B} Z"
        fill="var(--gold)" opacity=".07"/>`:'')+`<path d="${d}" fill="none" stroke="var(--gold)" stroke-width="1.8"/>`;
    }).join('')}

    ${vals.map((v,i)=>v===null?'':`<circle cx="${x(i)}" cy="${y(v)}" r="${i===recI?3.4:2}"
      fill="${i===recI?'#fff2c9':'var(--gold2)'}"/>`).join('')}
    <line id="${id}-cl" x1="0" x2="0" y1="${T}" y2="${H-B}" stroke="var(--gold)" stroke-width="1" opacity="0"/>
  </svg><div class="tip" id="${id}-tip"></div></div>
  <div class="clegend"><span>дни челленджа</span><span style="color:var(--accent2)">■ жаровня, дни 24–27</span>
  <span style="color:var(--gold)">● рекорд ${p.rec}</span></div>`;
}
function bindChart(p,id){
  const box=document.getElementById(id); if(!box) return;
  const svg=box.querySelector('svg'), cl=document.getElementById(id+'-cl'),
        tip=document.getElementById(id+'-tip');
  const W=680,L=34,R=8;
  function move(ev){
    const r=box.getBoundingClientRect();
    const px=((ev.touches?ev.touches[0].clientX:ev.clientX)-r.left)/r.width*W;
    let i=Math.round((px-L)/(W-L-R)*29); i=Math.max(0,Math.min(29,i));
    let j=i, k=0;
    while(p.vals[j]===null && k<30){ k++; j=(i+k<30&&p.vals[i+k]!==null)?i+k:((i-k>=0&&p.vals[i-k]!==null)?i-k:j); }
    if(p.vals[j]===null){ cl.setAttribute('opacity','0'); tip.classList.remove('on'); return; }
    const fx=(L+(j/29)*(W-L-R))/W*100;
    cl.setAttribute('x1',L+(j/29)*(W-L-R)); cl.setAttribute('x2',L+(j/29)*(W-L-R));
    cl.setAttribute('opacity','.6');
    tip.textContent='День '+(j+1)+' · '+D.days[j]+' · '+p.vals[j];
    tip.style.left=fx+'%'; tip.style.top='36%'; tip.classList.add('on');
  }
  svg.addEventListener('mousemove',move);
  svg.addEventListener('touchmove',e=>{move(e);e.preventDefault();},{passive:false});
  box.addEventListener('mouseleave',()=>{cl.setAttribute('opacity','0');tip.classList.remove('on');});
}

/* ---------- ЛИЧНОЕ ДЕЛО ---------- */
const ovl=document.getElementById('ovl'), det=document.getElementById('detail');
const closeOvl=()=>{ovl.classList.remove('on');document.body.style.overflow='';};
document.getElementById('rows').addEventListener('click',e=>{
  const r=e.target.closest('.row'); if(!r) return;
  const p=D.people[+r.dataset.i];
  det.innerHTML=`<span class="xbtn">✕</span><h3>${p.name}</h3>
    <div class="ep2">${p.rank} место · ${p.epithet}</div>
    <div class="mini">
      <div><div class="mv">${nf(p.total)}</div><div class="mk">повторений</div></div>
      <div><div class="mv">${p.d}</div><div class="mk">дней из 30</div></div>
      <div><div class="mv">${p.streak}</div><div class="mk">серия</div></div>
      <div><div class="mv">${p.rec}</div><div class="mk">рекорд суток</div></div>
      ${p.test?`<div><div class="mv">${p.test}${p.final?'→'+p.final:''}</div><div class="mk">тест / смотр</div></div>`:''}
      <div><div class="mv">${p.tons} т</div><div class="mk">отжато</div></div>
    </div>
    ${chart(p,'ch')}
    <div class="mark"><b>Особая примета</b>${p.mark}</div>
    <p style="max-width:none">${p.myth}</p>
    <div class="ords">${p.ord.map(o=>`<span class="ordb"><svg class="md"
      style="color:${O[o].c}"><use href="#i-${O[o].ic}"/></svg>${O[o].t}</span>`).join('')}</div>
    <div style="margin-top:22px">${p.quotes.map(q=>`<div class="q">«${q}»</div>`).join('')}</div>`;
  ovl.classList.add('on'); ovl.scrollTop=0; document.body.style.overflow='hidden';
  bindChart(p,'ch');
});
ovl.addEventListener('click',e=>{if(e.target===ovl||e.target.classList.contains('xbtn'))closeOvl();});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeOvl();});

/* ---------- СМОТР ---------- */
const mf=Math.max(...D.prog.map(p=>p.f));
document.getElementById('prog').innerHTML=D.prog.map(p=>`<div class="prow">
  <div class="nm">${p.n}</div><div>
  <div class="barline"><div><div class="bar was" data-w="${p.t/mf*100}" style="width:0"></div></div>
    <span class="blab">${p.t}</span></div>
  <div class="barline"><div><div class="bar now" data-w="${p.f/mf*100}" style="width:0"></div></div>
    <span class="blab hi">${p.f}</span></div></div>
  <div class="pct">+${p.g}%</div></div>`).join('');

/* ---------- ЖАРОВНЯ: 30 дней ---------- */
const gm=Math.max(...D.group);
document.getElementById('chron').innerHTML=D.group.map((v,i)=>
  `<div class="d ${i===29?'l':(i>=23&&i<=26?'f':'')}" data-h="${v/gm*100}"
   data-t="${D.days[i]} · ${nf(v)}" style="height:0"></div>`).join('');

/* ---------- ГАДАТЕЛИ ---------- */
document.getElementById('bets').innerHTML=D.bets.map(b=>{
  const pos=v=>((v-b.lo)/(b.hi-b.lo))*100;
  const avg=b.bets.reduce((a,c)=>a+c,0)/b.bets.length, dlt=Math.round(b.fact-avg), u=dlt>0;
  const a=Math.min(pos(avg),pos(b.fact)), w=Math.abs(pos(b.fact)-pos(avg));
  return `<div class="bt"><div class="h"><b>${b.name}</b>
    <em class="${u?'u':'o'}">${u?'недооценили на '+dlt:'переоценили на '+(-dlt)}</em></div>
    <div class="scale"><div class="delta ${u?'u':'o'}" style="left:${a}%;width:${w}%"></div>
    <div class="fact" style="left:${pos(b.fact)}%"><b>вышло ${b.fact}</b></div>
    ${b.bets.map(x=>`<div class="bmk" style="left:${pos(x)}%"><i></i><b>${x}</b></div>`).join('')}
    </div><div class="n">${b.note}</div></div>`;
}).join('');

/* ---------- НАГРАДНОЙ ЛИСТ ---------- */
document.getElementById('prizes').innerHTML=D.prizes.map(p=>
  `<div class="prize"><div class="t">${p.t}</div><div class="w">${p.w}</div><div class="d">${p.d}</div></div>`).join('');
document.getElementById('reg').innerHTML='<div class="rh"><div>знак</div><div>за что · кавалеры</div></div>'
 + Object.keys(O).map(k=>`<div class="rr"><div class="a">${O[k].t}</div>
   <div class="b">${O[k].d} · <i>${O[k].h.join(', ')}</i></div></div>`).join('');

document.getElementById('regt').onclick=function(){
  const r=document.getElementById('reg'), open=r.style.display==='none';
  r.style.display=open?'block':'none'; this.textContent=open?'свернуть реестр':'раскрыть реестр';
};

/* ---------- ПРОЗВИЩА ---------- */
document.getElementById('nicks').innerHTML=D.nick.map(n=>
  `<div class="nick">${n.n}<span>${n.a}</span></div>`).join('');

/* ---------- АНИМАЦИИ ---------- */
const io=new IntersectionObserver(es=>es.forEach(e=>{
  if(!e.isIntersecting)return; const el=e.target; el.classList.add('in');
  el.querySelectorAll('.bar[data-w]').forEach((b,i)=>setTimeout(()=>b.style.width=b.dataset.w+'%',i*32));
  el.querySelectorAll('.d[data-h]').forEach((b,i)=>setTimeout(()=>b.style.height=b.dataset.h+'%',i*22));
  io.unobserve(el);
}),{threshold:.1});
document.querySelectorAll('.reveal').forEach(s=>io.observe(s));

const links=[...document.querySelectorAll('nav a')];
const spy=new IntersectionObserver(es=>es.forEach(e=>{
  if(e.isIntersecting) links.forEach(a=>a.classList.toggle('act',a.getAttribute('href')==='#'+e.target.id));
}),{rootMargin:'-45% 0px -50% 0px'});
document.querySelectorAll('section[id]').forEach(s=>spy.observe(s));

(function(){const el=document.getElementById('hero-no'),T=D.grand;let t0=null;
 function s(t){if(!t0)t0=t;const k=Math.min(1,(t-t0)/2400),e=1-Math.pow(1-k,4);
 el.textContent=nf(Math.round(T*e));if(k<1)requestAnimationFrame(s);}
 setTimeout(()=>requestAnimationFrame(s),380);})();
</script>
</body></html>
'''

io.open('index.html','w',encoding='utf-8').write(HTML.replace('__DATA__', json.dumps(DATA, ensure_ascii=False)))
print('ok', grand, '| знаков', len(ORDERS))

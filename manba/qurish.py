"""wefb.uz sahifalarini quruvchi: python manba/qurish.py

Matnlar manba/matnlar.py da. O'zbekcha matn avtomatik yangi lotin alifbosiga o'tkaziladi.
"""
import pathlib, html, json
HERE = pathlib.Path(__file__).resolve().parent
base = HERE.parent
ns = {}
exec(open(HERE / 'matnlar.py', encoding='utf-8').read(), ns)
L = ns['L']

X = {
 'uz': dict(
  more="Hammasini ko'rsatish", less="Yig'ish",
  sec={"bank":"Banklar","ins":"Sug'urta","fin":"Moliya va investitsiyalar","energy":"Neft, gaz va energetika","metal":"Metallurgiya va kon sanoati","build":"Qurilish va materiallar","chem":"Kimyo va farmatsevtika","ind":"Mashinasozlik va sanoat","trans":"Transport va logistika","tel":"Telekom va IT","cons":"Savdo va xizmatlar","other":"Boshqa"},
  allst="Hammasi", stsearch="Kompaniya yoki tiker…", stcount="Birjadagi aksiyalar", lastdeal="Oxirgi savdo", newco="Birjaga yangi qo'shildi", remco="Birjadan chiqarildi", nodeal="savdo bo'lmagan",
  fmh="Valyuta kurslari, oltin va aksiyalar narxi, banklar kurslarini taqqoslash va valyuta kalkulyatori — bir joyda.",
  banks="Banklar kurslari", banksp="Tijorat banklarining naqd valyuta ayirboshlash kurslari — har bir bankning rasmiy saytidan.",
  bank="Bank", bbuy="Sotib oladi", bsell="Sotadi", bestbuy="Eng yuqori sotib olish", bestsell="Eng arzon sotish",
  banks_wait="Banklar kurslari tez orada qo'shiladi.", calc="Valyuta kalkulyatori", from_="Qaysi valyutadan", to_="Qaysi valyutaga",
  search="Valyuta qidirish…", allrates="Barcha kurslar", mbnote="Markaziy bank rasmiy kursi", stale="Ma'lumot eskirgan bo'lishi mumkin — manba yangilanishi kutilmoqda.",
  bupd="Yangilangan vaqti", sumname="O'zbek so'mi",
  nav=["Biz haqimizda", "Yo'nalishlar", "Moliya markazi", "Brendlar", "Hamkorlik"],
  live="Bugun", cbu="Markaziy bank kursi", gold10="Oltin, 10 g",
  rot=["moliya", "texnologiyalar", "investitsiyalar", "ta'lim", "ishlab chiqarish"],
  rotpre="Yo'nalishlarimiz:",
  newdir="Yangi yo'nalishlar", newdirp="Hamkorlik va yangi loyihalar uchun ochiqmiz.",
  fm="Moliya markazi", fmp="Rasmiy manbalardan har soatda yangilanadigan asosiy moliyaviy ko'rsatkichlar.",
  cur="Valyuta kurslari", conv="Konvertor", amount="Miqdor", swap="Almashtirish",
  gold="Oltin quymalar", w="Og'irligi", sale="Sotish", buy="Qaytarib sotib olish",
  stocks="Aksiyalar", co="Kompaniya", date="Sana", price="Narx", chg="O'zgarish", allc="Barcha valyutalar",
  src="Manba", eff="{d} dan amalda", upd="Yangilangan", sum="so'm", unit="birlik",
  note="Ma'lumotlar tanishish uchun berilgan va investitsiya tavsiyasi hisoblanmaydi.",
  stocks_wait="Aksiyalar ma'lumoti tez orada qo'shiladi.",
  partner="Hamkorlik va investitsiyalar",
  partnerp="Yangi loyihalar, sarmoya va hamkorlik bo'yicha takliflaringizni ko'rib chiqamiz.",
  write="Taklif yuborish", subj="Hamkorlik taklifi",
  loading="Yuklanmoqda…", nodata="Ma'lumot vaqtincha mavjud emas"),
 'ru': dict(
  more="Показать все", less="Свернуть",
  sec={"bank":"Банки","ins":"Страхование","fin":"Финансы и инвестиции","energy":"Нефть, газ и энергетика","metal":"Металлургия и горнодобыча","build":"Строительство и материалы","chem":"Химия и фармацевтика","ind":"Машиностроение и промышленность","trans":"Транспорт и логистика","tel":"Телеком и IT","cons":"Торговля и услуги","other":"Прочие"},
  allst="Все", stsearch="Компания или тикер…", stcount="Акций на бирже", lastdeal="Последняя сделка", newco="Новая на бирже", remco="Исключена с биржи", nodeal="сделок не было",
  fmh="Курсы валют, цены на золото и акции, сравнение курсов банков и валютный калькулятор — в одном месте.",
  banks="Курсы банков", banksp="Курсы обмена наличной валюты коммерческих банков — с официального сайта каждого банка.",
  bank="Банк", bbuy="Покупка", bsell="Продажа", bestbuy="Лучшая покупка", bestsell="Лучшая продажа",
  banks_wait="Курсы банков скоро появятся.", calc="Валютный калькулятор", from_="Из валюты", to_="В валюту",
  search="Поиск валюты…", allrates="Все курсы", mbnote="Официальный курс Центрального банка", stale="Данные могли устареть — ожидается обновление источника.",
  bupd="Время обновления", sumname="Узбекский сум",
  nav=["О нас", "Направления", "Финансовый центр", "Бренды", "Партнёрство"],
  live="Сегодня", cbu="Курс Центрального банка", gold10="Золото, 10 г",
  rot=["финансы", "технологии", "инвестиции", "образование", "производство"],
  rotpre="Наши направления:",
  newdir="Новые направления", newdirp="Мы открыты к партнёрству и новым проектам.",
  fm="Финансовый центр", fmp="Ключевые финансовые показатели из официальных источников с ежечасным обновлением.",
  cur="Курсы валют", conv="Конвертер", amount="Сумма", swap="Поменять",
  gold="Золотые слитки", w="Вес", sale="Продажа", buy="Обратный выкуп",
  stocks="Акции", co="Компания", date="Дата", price="Цена", chg="Изменение", allc="Все валюты",
  src="Источник", eff="действует с {d}", upd="Обновлено", sum="сум", unit="ед.",
  note="Данные носят ознакомительный характер и не являются инвестиционной рекомендацией.",
  stocks_wait="Данные по акциям скоро появятся.",
  partner="Партнёрство и инвестиции",
  partnerp="Мы рассмотрим ваши предложения о новых проектах, инвестициях и сотрудничестве.",
  write="Отправить предложение", subj="Предложение о партнёрстве",
  loading="Загрузка…", nodata="Данные временно недоступны"),
 'en': dict(
  more="Show all", less="Show less",
  sec={"bank":"Banks","ins":"Insurance","fin":"Finance & investment","energy":"Oil, gas & energy","metal":"Metals & mining","build":"Construction & materials","chem":"Chemicals & pharma","ind":"Machinery & industry","trans":"Transport & logistics","tel":"Telecom & IT","cons":"Retail & services","other":"Other"},
  allst="All", stsearch="Company or ticker…", stcount="Stocks listed", lastdeal="Last trade", newco="Newly listed", remco="Delisted", nodeal="no trades",
  fmh="Exchange rates, gold and stock prices, bank rate comparison and a currency calculator — in one place.",
  banks="Bank rates", banksp="Cash exchange rates of commercial banks — from each bank's official website.",
  bank="Bank", bbuy="Buys", bsell="Sells", bestbuy="Best buy", bestsell="Best sell",
  banks_wait="Bank rates will be added soon.", calc="Currency calculator", from_="From", to_="To",
  search="Search currency…", allrates="All rates", mbnote="Official Central Bank rate", stale="Data may be outdated — waiting for the source to update.",
  bupd="Updated at", sumname="Uzbek sum",
  nav=["About", "Directions", "Finance hub", "Brands", "Partnership"],
  live="Today", cbu="Central Bank rate", gold10="Gold, 10 g",
  rot=["finance", "technology", "investment", "education", "manufacturing"],
  rotpre="Our directions:",
  newdir="New directions", newdirp="We are open to partnerships and new projects.",
  fm="Finance hub", fmp="Key financial indicators from official sources, updated every hour.",
  cur="Exchange rates", conv="Converter", amount="Amount", swap="Swap",
  gold="Gold bars", w="Weight", sale="Sale", buy="Buyback",
  stocks="Stocks", co="Company", date="Date", price="Price", chg="Change", allc="All currencies",
  src="Source", eff="effective {d}", upd="Updated", sum="UZS", unit="unit",
  note="Data is provided for information only and is not investment advice.",
  stocks_wait="Stock data will be added soon.",
  partner="Partnership and investment",
  partnerp="We review proposals for new projects, investment and cooperation.",
  write="Send a proposal", subj="Partnership proposal",
  loading="Loading…", nodata="Data temporarily unavailable"),
}

ICONS = [
 '<path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/>',
 '<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
 '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/><path d="M8 12v-1.5M10.5 12V8.5M13 12v-2.5"/>',
 '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/><path d="M22 9v6"/>',
 '<path d="M3 21V11l6 4v-4l6 4V6h6v15z"/><path d="M3 21h18"/>',
 '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
]

CSS = r"""
:root{--bg:#10302A;--bg2:#143830;--bg3:#183F35;--line:#245246;--line2:#305F52;--gold:#E7B148;--gold2:#F3CD80;--tx:#F1EBDD;--tx2:#CFC8B8;--mut:#A4B2A6;--dim:#7F9184;--up:#7FD39A;--down:#E79A8A;--serif:'Cormorant Garamond',Georgia,serif;--sans:Inter,system-ui,-apple-system,'Segoe UI',sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--tx);font:300 14.5px/1.7 var(--sans);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
img{display:block;max-width:100%;height:auto}
button,input,select{font:inherit;color:inherit}
.wrap{max-width:1180px;margin:0 auto;padding:0 32px}
::selection{background:rgba(231,177,72,.3)}
:focus-visible{outline:1px solid var(--gold);outline-offset:3px}
.num-f{font-variant-numeric:tabular-nums}

/* ticker */
.tick{background:#0B241F;border-bottom:1px solid var(--line);overflow:hidden;height:34px;display:flex;align-items:center;font-size:12px;position:sticky;top:0;z-index:21}
.tick:before,.tick:after{content:"";position:absolute;top:0;bottom:0;width:48px;z-index:2;pointer-events:none}
.tick:before{left:0;background:linear-gradient(90deg,#0B241F,transparent)}
.tick:after{right:0;background:linear-gradient(-90deg,#0B241F,transparent)}
.tick-track{display:flex;gap:0;white-space:nowrap;animation:tick 70s linear infinite;will-change:transform}
.tick:hover .tick-track{animation-play-state:paused}
.ti{display:inline-flex;align-items:center;gap:8px;padding:0 22px;border-right:1px solid var(--line);color:var(--tx2)}
.ti b{font-weight:500;color:var(--tx);letter-spacing:.04em}
.ti .lbl{color:var(--gold);font-weight:500;letter-spacing:.12em;text-transform:uppercase;font-size:10.5px}
.up{color:var(--up)}.down{color:var(--down)}.flat{color:var(--dim)}
@keyframes tick{from{transform:translateX(0)}to{transform:translateX(-50%)}}

/* header */
.hdr{position:sticky;top:34px;z-index:20;background:rgba(16,48,42,.92);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.hdr .wrap{display:flex;align-items:center;justify-content:space-between;height:64px;gap:20px}
.logo img{height:32px;width:auto}
.logo{position:relative;display:inline-flex;line-height:0}
.logo:after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(110deg,transparent 44%,rgba(255,250,225,.95) 50%,transparent 56%) no-repeat;background-size:300% 100%;background-position:100% 0;-webkit-mask:url(/assets/wefb-logo.png) center/contain no-repeat;mask:url(/assets/wefb-logo.png) center/contain no-repeat;animation:logoNur 5.5s ease-in-out 1s infinite}
@keyframes logoNur{0%{background-position:100% 0}32%,100%{background-position:0% 0}}
.nav{display:flex;align-items:center;gap:26px;font-size:11.5px;font-weight:400;letter-spacing:.12em;text-transform:uppercase}
.nav a{color:var(--tx2);transition:color .2s}
.nav a:hover{color:var(--gold)}
.widw{position:relative;display:inline-flex;align-items:center}.wid[hidden]{display:none!important}.wid-a{width:40px;height:40px;border-radius:50%;border:0;padding:4px;background:transparent;cursor:pointer;display:grid;place-items:center;transition:background .15s}.wid-a:hover,.wid-a[aria-expanded=true]{background:rgba(231,177,72,.16)}.wid-a:focus-visible{outline:2px solid var(--gold);outline-offset:1px}.wid-r{display:inline-grid;place-items:center;border-radius:50%;overflow:hidden;color:#fff;font-family:var(--sans);font-weight:500;line-height:1;flex:none;box-shadow:0 0 0 1px rgba(231,177,72,.5);user-select:none}.wid-r img{width:100%;height:100%;object-fit:cover;display:block}.wid-m{position:absolute;right:0;top:calc(100% + 12px);width:280px;max-width:calc(100vw - 32px);background:#143830;border:1px solid var(--line2);box-shadow:0 14px 34px rgba(0,0,0,.35);padding:22px 20px 18px;z-index:40;text-align:center;text-transform:none;letter-spacing:.01em}.wid-m .wid-r{margin:0 auto 12px}.wid-m b{display:block;color:var(--tx);font-weight:500;font-size:15px}.wid-m .wid-e{display:block;color:var(--mut);font-size:13px;margin-top:3px;overflow-wrap:anywhere}.wid-m a{display:block;margin-top:18px;padding:10px;border:1px solid var(--gold);color:var(--gold)!important;font-size:13px;letter-spacing:.06em}.wid-m a:hover{background:rgba(231,177,72,.1)}.wid-m button{margin-top:8px;width:100%;padding:10px;background:none;border:1px solid var(--line2);color:var(--tx2);cursor:pointer;font:inherit;font-size:13px}.wid-m button:hover{border-color:var(--tx2)}
.wid{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border:1px solid var(--line2);border-radius:999px;color:var(--gold)!important;white-space:nowrap}.wid:hover{border-color:var(--gold)}.wid svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:1.5}
.lang{display:flex;gap:2px;padding-left:20px;border-left:1px solid var(--line)}
.lng{position:relative}.lng summary{list-style:none;display:flex;align-items:center;gap:7px;cursor:pointer;padding:6px 8px;color:var(--gold);user-select:none}.lng summary::-webkit-details-marker{display:none}.lng summary svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:1.4}.lng summary i{width:6px;height:6px;border-right:1.2px solid currentColor;border-bottom:1.2px solid currentColor;transform:rotate(45deg);margin:-3px 0 0 2px;transition:transform .2s}.lng[open] summary i{transform:rotate(-135deg);margin-top:3px}.lng-m{position:absolute;right:0;top:calc(100% + 10px);min-width:170px;background:#143830;border:1px solid var(--line2);box-shadow:0 14px 34px rgba(0,0,0,.35);padding:6px 0;z-index:30;text-transform:none;letter-spacing:.02em}.lng-m a{display:flex;align-items:center;gap:12px;padding:10px 16px;color:var(--tx2);font-size:13.5px}.lng-m a b{font-weight:500;font-size:11px;letter-spacing:.12em;color:var(--dim);width:22px}.lng-m a:hover{background:rgba(255,255,255,.04);color:var(--gold)}.lng-m a[aria-current]{color:var(--gold)}.lng-m a[aria-current] b{color:var(--gold)}

/* hero */
.hero{position:relative;overflow:hidden;border-bottom:1px solid var(--line)}
.hero:before{content:"";position:absolute;inset:0;background:radial-gradient(60% 80% at 85% 10%,rgba(127,211,154,.05),transparent 60%),radial-gradient(50% 60% at 0% 100%,rgba(127,211,154,.05),transparent 60%);pointer-events:none}
.hero .wrap{position:relative;display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:48px;align-items:center;padding-top:56px;padding-bottom:60px}
.eyebrow{display:flex;align-items:center;gap:12px;margin:0 0 22px;font-size:11px;font-weight:500;letter-spacing:.26em;text-transform:uppercase;color:var(--gold)}
.eyebrow:before{content:"";width:28px;height:1px;background:var(--gold)}
.eyebrow.live{gap:0}.eyebrow.live:before{display:none}
h1{margin:0;font:500 clamp(30px,3.6vw,46px)/1.12 var(--serif);color:#F6F0E2;letter-spacing:-.005em}
.lead{margin:20px 0 0;max-width:540px;font-size:15px;line-height:1.75;color:var(--tx2)}
.rot{margin:26px 0 0;display:flex;align-items:center;gap:10px;font-size:13px;color:var(--mut)}
.rot .w{position:relative;display:inline-block;height:22px;overflow:hidden;min-width:170px}
.rot .w span{position:absolute;left:0;top:0;color:var(--gold);font-weight:500;letter-spacing:.02em;animation:rot 12.5s infinite;opacity:0}
.rot .w span:nth-child(2){animation-delay:2.5s}.rot .w span:nth-child(3){animation-delay:5s}.rot .w span:nth-child(4){animation-delay:7.5s}.rot .w span:nth-child(5){animation-delay:10s}
@keyframes rot{0%{opacity:0;transform:translateY(100%)}3%,18%{opacity:1;transform:translateY(0)}21%,100%{opacity:0;transform:translateY(-100%)}}

.livecard{background:rgba(20,56,48,.9);border:1px solid var(--line2);padding:22px 24px;position:relative}
.livecard:before{content:"";position:absolute;left:-1px;top:-1px;width:40px;height:1px;background:var(--gold)}
.lc-h>span{white-space:nowrap}.lc-h{display:flex;flex-wrap:wrap;gap:6px 16px;justify-content:space-between;align-items:center;margin-bottom:14px;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--mut)}
.dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--up);margin-right:8px;box-shadow:0 0 0 0 rgba(127,211,154,.6);animation:pulse 2s infinite}
@keyframes pulse{70%{box-shadow:0 0 0 7px rgba(127,211,154,0)}100%{box-shadow:0 0 0 0 rgba(127,211,154,0)}}
.lc-row{display:flex;justify-content:space-between;align-items:baseline;padding:9px 0;border-top:1px solid var(--line)}
.lc-row span:first-child{font-size:12.5px;color:var(--tx2)}
.lc-row b{font:500 17px/1 var(--sans);color:var(--tx);letter-spacing:.01em}
.lc-row small{margin-left:8px;font-size:11.5px}
.lc-f{margin-top:10px;font-size:11px;color:var(--dim)}

/* sections */
.sec{padding:58px 0;border-bottom:1px solid var(--line)}
.sec.alt{background:var(--bg2)}
.sec.slim{padding:44px 0}
.head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:14px 40px;margin-bottom:28px}
.kicker{display:block;margin:0 0 10px;font-size:10.5px;font-weight:500;letter-spacing:.26em;text-transform:uppercase;color:var(--gold)}
h2{margin:0;font:500 clamp(25px,2.5vw,32px)/1.15 var(--serif);color:#F6F0E2}
.head p{margin:0;max-width:420px;font-size:13.5px;color:var(--mut)}

.dirs{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:var(--line);border:1px solid var(--line)}
.dir{background:var(--bg2);padding:22px 22px;transition:background .25s}
.dir:hover{background:var(--bg3)}
.dir svg{width:26px;height:26px;fill:none;stroke:var(--gold);stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round;margin-bottom:18px;transition:transform .3s}
.dir:hover svg{transform:translateY(-3px)}
h3{margin:0 0 8px;font-size:14.5px;font-weight:500;line-height:1.4;color:var(--tx)}
.dir p,.vals p{margin:0;font-size:13px;line-height:1.7;color:var(--mut)}
.dir.new{background:var(--bg)}
.dir.new:hover{background:var(--bg3)}
.dir.new h3{color:var(--gold)}

/* finance hub */
.fm{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:20px}
.card{background:var(--bg);border:1px solid var(--line);padding:22px 22px 18px}
.card h3{display:flex;flex-wrap:wrap;gap:4px 12px;justify-content:space-between;align-items:center;margin:0 0 12px;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);font-weight:500}
.card h3 small{font-size:11px;letter-spacing:0;text-transform:none;color:var(--dim);font-weight:300}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-weight:400;font-size:11px;letter-spacing:.06em;color:var(--dim);text-align:right;padding:6px 0;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}
td{padding:8px 0;border-bottom:1px solid rgba(31,69,55,.6);text-align:right;color:var(--tx)}
td .c{display:inline-block;min-width:38px;font-weight:500;letter-spacing:.04em}
td .n,td.n{color:var(--mut);font-size:12px}
td a:hover .c{color:var(--gold)}
tr:last-child td{border-bottom:0}
.more{display:inline-block;margin-top:10px;font-size:12px;color:var(--gold);cursor:pointer;background:none;border:0;padding:0}
.side{display:grid;gap:20px;align-content:start}
.card .sub{margin:22px 0 12px;padding-top:18px;border-top:1px solid var(--line)}
.conv .row{display:flex;gap:8px;margin-bottom:10px}
.conv input,.conv select{flex:1;min-width:0;background:var(--bg2);border:1px solid var(--line2);padding:9px 10px;font-size:14px;border-radius:0;outline:none}
.conv input:focus,.conv select:focus{border-color:var(--gold)}
.conv select{flex:0 0 96px}
.conv .res{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 12px;background:var(--bg2);border:1px solid var(--line)}
.conv .res b{font-weight:500;font-size:17px}
.swap{background:none;border:1px solid var(--line2);width:34px;height:34px;cursor:pointer;color:var(--gold);flex:0 0 34px}
.swap:hover{border-color:var(--gold)}
.fm-note{margin:16px 0 0;font-size:11.5px;color:var(--dim)}
.stocks-empty{font-size:13px;color:var(--dim);padding:6px 0}

/* values */
.vals{display:grid;grid-template-columns:repeat(4,1fr);gap:28px}
.vals > div{padding-top:18px;border-top:1px solid var(--line2)}
.vals > div:first-child{border-top-color:var(--gold)}
.vals h3{font:600 20px/1.2 var(--serif);margin-bottom:8px}
.vals > div:first-child h3{color:var(--gold)}

/* brands */
.brands{display:grid;grid-template-columns:1fr;gap:20px}
.brand{display:grid;grid-template-columns:260px 1fr;min-height:190px;border:1px solid var(--line2);background:var(--bg);transition:border-color .3s}
.brand:hover{border-color:var(--gold)}
.brand .tile{display:flex;align-items:center;justify-content:center;background:#6A6A31;padding:24px}
.brand .tile img{width:132px}
.brand .info{display:flex;flex-direction:column;justify-content:space-between;padding:24px 26px}
.brand .name{font-size:12px;font-weight:500;letter-spacing:.2em;text-transform:uppercase}
.brand .what{margin:8px 0 0;font-size:13px;color:var(--mut)}
.brand .go{font-size:12.5px;color:var(--gold)}
.brand .go span{display:inline-block;transition:transform .3s}
.brand:hover .go span{transform:translateX(4px)}

/* partner */
.partner{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:32px;align-items:center;padding:34px 36px;border:1px solid var(--line2);background:var(--bg2)}
.partner p{margin:8px 0 0;font-size:13.5px;color:var(--mut);max-width:560px}
#hamkorlik{padding:38px 0}
#hamkorlik .partner{padding:22px 28px;gap:24px}
#hamkorlik h2{font-size:clamp(20px,1.9vw,24px)}
#hamkorlik .partner p{margin-top:5px;font-size:13px}
@media (max-width:760px){#hamkorlik{padding:30px 0}#hamkorlik .partner{padding:20px 18px;gap:16px}#hamkorlik .btn{justify-self:start}}
.btn{display:inline-flex;align-items:center;gap:10px;padding:12px 22px;background:var(--gold);color:#10302A;font-size:12px;font-weight:500;letter-spacing:.12em;text-transform:uppercase;transition:background .2s}
.btn:hover{background:var(--gold2)}

.leader{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:20px}
.person{margin:0;font:500 clamp(23px,2.2vw,28px)/1.15 var(--serif);color:#F6F0E2}
.role{margin:6px 0 0;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}

.future{text-align:center}
.sec.future{padding:36px 0}
@media (max-width:640px){.sec.future{padding:30px 0}}
.nw{display:block;white-space:nowrap;margin:0 0 6px}.nw .bn{letter-spacing:.01em}
.sign{display:flex;flex-direction:column;align-items:center;gap:4px;margin:14px 0 0}
.sign:before{content:"";width:36px;height:1px;background:var(--gold);margin-bottom:8px}
.sign .person{font-size:clamp(16px,1.4vw,18px)}
.sign .role{margin:0}
.future blockquote{margin:0 auto;max-width:720px;text-wrap:balance;}
.rest{display:block}
@media (min-width:1000px){.future blockquote{max-width:none}.future .rest{white-space:nowrap}}
.future blockquote{font:400 clamp(17px,1.5vw,20px)/1.5 var(--serif);color:#F6F0E2}
@media (max-width:480px){.future blockquote{font-size:18px}.future .nw{font-size:min(18px,calc((100vw - 40px)/20))}.future .nw .bn{letter-spacing:0}.future .rest{font-size:min(17px,calc((100vw - 40px)/19.5));line-height:1.45}html[lang=ru] .future .rest{font-size:min(16px,calc((100vw - 40px)/22))}}
.future small{display:block;margin:14px auto 0;font-size:11.5px;color:var(--dim)}

.ftr{background:#0B241F}
.ftr .wrap{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:18px;padding-top:12px;padding-bottom:12px}
.ftr img{height:17px;width:auto}
.flogo{position:relative;display:inline-flex;line-height:0}
.ftr .flogo img{height:48px}
.flogo:after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(110deg,transparent 44%,rgba(255,250,225,.95) 50%,transparent 56%) no-repeat;background-size:300% 100%;background-position:100% 0;-webkit-mask:url(/assets/wefb-logo-orbit.png) center/contain no-repeat;mask:url(/assets/wefb-logo-orbit.png) center/contain no-repeat;animation:logoNur 5.5s ease-in-out 3.5s infinite}
@media (max-width:640px){.ftr .flogo img{height:42px}}
.ftr .mail{font-size:13px}
.ftr .mail em{font-style:normal;color:var(--dim);margin-right:10px;font-size:10.5px;letter-spacing:.18em;text-transform:uppercase}
.ftr .mail a:hover{color:var(--gold)}
.ftr .copy{font-size:11.5px;color:var(--dim)}

.reveal{opacity:0;transform:translateY(14px);transition:opacity .7s ease,transform .7s ease}
.reveal.in{opacity:1;transform:none}

.burger{display:none;flex-direction:column;justify-content:center;gap:5px;width:40px;height:40px;margin-left:6px;background:none;border:1px solid var(--line2);cursor:pointer;padding:0 10px}
.burger i{display:block;height:1.5px;background:var(--gold);transition:transform .25s,opacity .2s}
.burger[aria-expanded=true] i:nth-child(1){transform:translateY(6.5px) rotate(45deg)}
.burger[aria-expanded=true] i:nth-child(2){opacity:0}
.burger[aria-expanded=true] i:nth-child(3){transform:translateY(-6.5px) rotate(-45deg)}
.mnav{border-top:1px solid var(--line);background:var(--bg2)}
.hdr .mnav .wrap{display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:0;height:auto;padding-top:4px;padding-bottom:8px}
.mnav a{display:block;padding:15px 2px;border-bottom:1px solid var(--line);font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--tx2)}
.mnav a:last-child{border-bottom:0}
.mnav a:hover,.mnav a[aria-current]{color:var(--gold)}
@media (min-width:1021px){.mnav{display:none!important}}
@media (max-width:1020px){
 .burger{display:flex}
 .nav > a{display:none}
 .nav > a.wid{display:inline-flex}
 .burger{order:1}.widw{order:2}   /* telefonda dumaloq avatar eng burçakda, menyu tugmasi undan oldin (Bratan, 02.01.2027) */
 .lang{border-left:0;padding-left:0}
 .hero .wrap{grid-template-columns:1fr;gap:36px}
 .fm{grid-template-columns:minmax(0,1fr)}
 .dirs{grid-template-columns:repeat(2,1fr)}
 .vals{grid-template-columns:repeat(2,1fr)}
 .brands{grid-template-columns:1fr}
}
@media (max-width:640px){
 .wrap{padding:0 20px}
 .hdr .wrap{height:58px}
 .logo img{height:27px}
 .hero .wrap{padding-top:36px;padding-bottom:42px}
 .eyebrow{font-size:10px;letter-spacing:.18em}
 .sec{padding:42px 0}
 .dirs,.vals{grid-template-columns:1fr}
 .brand{grid-template-columns:1fr}
 .partner{grid-template-columns:1fr;padding:26px 22px}
 .head{margin-bottom:20px}
 td .n{display:none}
 .card{padding:18px 16px 14px}
 table{font-size:12.5px}
 .ti{padding:0 16px}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
html{scroll-padding-top:110px}

/* --- moliya sahifasi --- */
.nav a[aria-current=page]{color:var(--gold)}
.lc-f{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.lc-f a{color:var(--gold);font-size:11.5px;letter-spacing:.04em}
.lc-f a:hover{color:var(--gold2)}
.ph{border-bottom:1px solid var(--line);background:radial-gradient(50% 80% at 100% 0%,rgba(127,211,154,.06),transparent 60%)}
.ph .wrap{padding-top:60px;padding-bottom:48px}
.ph .lead{max-width:680px}
.ph-upd{margin:14px 0 0;font-size:12px;color:var(--dim)}
.stale{margin:10px 0 0;font-size:12.5px;color:var(--down)}
.mol{padding-top:48px}
.mol .fm{margin-bottom:20px}
.mol>.wrap>.card{margin-top:20px}
.q{width:100%;margin:0 0 10px;background:var(--bg2);border:1px solid var(--line2);padding:9px 12px;font-size:14px;color:var(--tx);border-radius:0;outline:none}
.q:focus{border-color:var(--gold)}
.conv .lb{display:block;font-size:11px;color:var(--dim);margin:0 0 6px;letter-spacing:.04em}
.conv .big{width:100%;background:var(--bg2);border:1px solid var(--line2);padding:11px 12px;font-size:18px;color:var(--tx);border-radius:0;outline:none;margin-bottom:12px}
.conv .big:focus{border-color:var(--gold)}
.conv .row2{display:grid;grid-template-columns:minmax(0,1fr) 34px minmax(0,1fr);gap:8px;align-items:end;margin-bottom:12px}
.conv .row2 select{width:100%;background:var(--bg2);border:1px solid var(--line2);padding:9px 8px;font-size:13.5px;color:var(--tx);border-radius:0;outline:none}
.conv .row2 select:focus{border-color:var(--gold)}
.conv .res b{font-size:19px;color:#F6F0E2}
.conv .res .n{font-size:12px}
.banks .bh{display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap;margin-bottom:6px}
.banks .bh h3{margin:0;flex:1 1 380px}
.tabs{display:flex;gap:4px;flex-wrap:wrap}
.tabs button{background:none;border:1px solid var(--line2);color:var(--tx2);padding:6px 12px;font-size:12px;letter-spacing:.08em;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--gold);border-color:var(--gold);color:#10302A}
.best{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:14px 0 8px}
.best:empty{display:none}
.best div{background:var(--bg2);border:1px solid var(--line);padding:12px 14px;display:grid;gap:2px}
.best span{font-size:11px;color:var(--dim);letter-spacing:.06em;text-transform:uppercase}
.best b{font-size:20px;font-weight:500;color:#F6F0E2}
.best em{font-style:normal;font-size:12.5px;color:var(--gold)}
.banks th.sort{cursor:pointer;user-select:none}
.banks th.sort:after{content:" ⇅";color:var(--dim);font-size:10px}
.banks td a{color:var(--tx)}
.banks td a:hover{color:var(--gold)}
.best-v{color:var(--up)!important;font-weight:500}
@media (max-width:640px){.hm{display:none}.best b{font-size:17px}.best div{padding:10px 12px}.ph .wrap{padding-top:40px;padding-bottom:34px}.mol{padding-top:30px}}

/* aksiyalar */
.chips{margin:0 0 12px}
.chips button em{font-style:normal;color:var(--dim);margin-left:4px;font-size:11px}
.chips button[aria-selected=true] em{color:#10302A}
.stk tr.grp td{padding-top:18px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);border-bottom:1px solid var(--line2)}
.stk tr.grp:first-child td{padding-top:6px}
.stk tr.grp em{font-style:normal;color:var(--dim);margin-left:6px;letter-spacing:0}
.stk td .n{color:var(--tx2)}
.st-ev{margin:0 0 12px;font-size:12.5px;color:var(--tx2);display:grid;gap:4px}
.st-ev b{color:var(--gold);font-weight:500}
.stk th+th,.stk td+td{padding-left:12px}
@media (max-width:640px){.stk td .n{display:block;font-size:12px;margin-top:2px;white-space:normal}.chips{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;padding-bottom:4px}.chips::-webkit-scrollbar{display:none}.chips button{flex:0 0 auto}}

/* brendlar */
#brendlar .brand .info{gap:10px;justify-content:flex-start}
#brendlar .brand .top{display:flex;flex-direction:column;gap:5px}
#brendlar .brand .kind{font-size:12px;color:var(--gold);letter-spacing:.03em}
#brendlar .brand .desc{font-size:13.5px;line-height:1.65;color:var(--tx2);max-width:68ch}
#brendlar .brand .go{margin-top:auto;padding-top:6px}

/* o'zgarish belgilarining jonli harakati */
.ar{display:inline-block;font-style:normal}
.up .ar{animation:arUp 2.4s ease-in-out infinite}
.down .ar{animation:arDn 2.4s ease-in-out infinite}
@keyframes arUp{0%,100%{transform:translateY(0);opacity:1}50%{transform:translateY(-3px);opacity:.35}}
@keyframes arDn{0%,100%{transform:translateY(0);opacity:1}50%{transform:translateY(3px);opacity:.35}}

/* hammasini ko'rsatish / yig'ish tugmasi */
.more{display:block;width:100%;margin-top:12px;padding:11px 14px;border:1px solid var(--line2);background:var(--bg2);color:var(--gold);font-size:12.5px;letter-spacing:.05em;cursor:pointer;text-align:center;transition:border-color .2s,background .2s}
.more:hover{border-color:var(--gold);background:rgba(231,177,72,.06)}
"""

JS = r"""
(function(){
var T=window.__T, lang=document.documentElement.lang;
try{var yr=document.getElementById('yr');if(yr)yr.textContent=new Intl.DateTimeFormat('en',{timeZone:'Asia/Tashkent',year:'numeric'}).format(new Date());}catch(_){}
function fmt(n,d){if(n==null||isNaN(n))return '—';var p=Number(n).toFixed(d==null?2:d).split('.');p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0');return p.length>1&&d!==0?p[0]+','+p[1]:p[0];}
function cls(v){return v>0?'up':v<0?'down':'flat';}
function tog(btn,total,lim,open){if(!btn)return;if(total<=lim){btn.style.display='none';return;}btn.style.display='';btn.textContent=open?T.less+' ↑':T.more+' ('+total+') ↓';}
function arrow(v){return '<i class="ar">'+(v>0?'▲':v<0?'▼':'•')+'</i>';}
function yl(s){if(lang!=='uz'||!s)return s;return s.replace(/([sS])['ʻ‘`’]([hH])/g,'$1\u0001$2').replace(/O['ʻ‘`’]/g,'Ö').replace(/o['ʻ‘`’]/g,'ö').replace(/G['ʻ‘`’]/g,'Ğ').replace(/g['ʻ‘`’]/g,'ğ').replace(/SH|Sh/g,'Ş').replace(/sh/g,'ş').replace(/CH|Ch/g,'Ç').replace(/ch/g,'ç').replace(/\u0001/g,'');}
function nm(c){return lang==='uz'?yl(c.uz):(c[lang]||c.uz);}
(function(){var b=document.getElementById('burger'),m=document.getElementById('mnav');if(!b||!m)return;function set(o){b.setAttribute('aria-expanded',o?'true':'false');m.hidden=!o;}b.onclick=function(ev){ev.stopPropagation();set(m.hidden);};m.addEventListener('click',function(ev){if(ev.target.closest('a'))set(false);});document.addEventListener('click',function(ev){if(!m.hidden&&!m.contains(ev.target)&&ev.target!==b)set(false);});document.addEventListener('keydown',function(ev){if(ev.key==='Escape')set(false);});})();
(function(){var d=document.querySelector('.lng');if(!d)return;document.addEventListener('click',function(ev){if(d.open&&!d.contains(ev.target))d.open=false;});document.addEventListener('keydown',function(ev){if(ev.key==='Escape')d.open=false;});})();
function el(id){return document.getElementById(id);}
// reveal
var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12}):null;
document.querySelectorAll('.reveal').forEach(function(n){io?io.observe(n):n.classList.add('in');});
fetch('/data/markets.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(render).catch(function(){
 ['lc-body','cur-body','gold-body'].forEach(function(id){var n=el(id);if(n)n.innerHTML='<p class="stocks-empty">'+T.nodata+'</p>';});
 el('tick').style.display='none';
});
function render(D){
 var cur=(D.currency&&D.currency.items)||[], by={};cur.forEach(function(c){by[c.ccy]=c;});
 var gold=(D.gold&&D.gold.items)||[], st=(D.stocks&&D.stocks.items)||[];
 // ticker
 var parts=[];
 if(cur.length){parts.push('<span class="ti"><span class="lbl">'+T.cbu+'</span></span>');
  ['USD','EUR','RUB','GBP','CNY','KZT','TRY','AED','JPY','CHF'].forEach(function(k){var c=by[k];if(!c)return;
   parts.push('<span class="ti"><b>'+(c.nominal>1?c.nominal+' ':'')+c.ccy+'</b><span class="num-f">'+fmt(c.rate)+'</span><span class="'+cls(c.diff)+' num-f">'+arrow(c.diff)+' '+fmt(Math.abs(c.diff))+'</span></span>');});}
 var track=el('tick-track');
 if(parts.length){var h=parts.join('');track.innerHTML=h+h;track.style.animationDuration=Math.max(40,parts.length*4)+'s';}else el('tick').style.display='none';
 // live card
 var lc='';[['USD',2],['EUR',2],['RUB',2],['GBP',2]].forEach(function(a){var c=by[a[0]];if(c)lc+='<div class="lc-row"><span>'+(c.nominal>1?c.nominal+' ':'1 ')+c.ccy+'</span><span><b class="num-f">'+fmt(c.rate)+'</b><small class="'+cls(c.diff)+' num-f">'+arrow(c.diff)+' '+fmt(Math.abs(c.diff))+'</small></span></div>';});
 if(el('lc-body'))el('lc-body').innerHTML=lc||'<p class="stocks-empty">'+T.nodata+'</p>';
 if(el('lc-date'))(function(){var p=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Tashkent',day:'2-digit',month:'2-digit',year:'numeric'}).formatToParts(new Date()),o={};p.forEach(function(x){o[x.type]=x.value;});el('lc-date').textContent=o.day+'.'+o.month+'.'+o.year;})();
 if(el('lc-eff'))el('lc-eff').textContent=D.currency&&D.currency.date?' · '+T.eff.replace('{d}',D.currency.date):'';
 // --- moliya sahifasi
 function today(){var p=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Tashkent',day:'2-digit',month:'2-digit',year:'numeric'}).formatToParts(new Date()),o={};p.forEach(function(x){o[x.type]=x.value;});return o.day+'.'+o.month+'.'+o.year;}
 if(el('ph-date'))el('ph-date').textContent=today();
 if(el('fm-upd'))el('fm-upd').textContent=D.updated||'—';
 if(el('stale')&&D.updated){var m=D.updated.match(/(\d{2})\.(\d{2})\.(\d{4}) (\d{2}):(\d{2})/);if(m){var t0=Date.UTC(+m[3],+m[2]-1,+m[1],+m[4]-5,+m[5]);if(Date.now()-t0>4*3600e3)el('stale').hidden=false;}}
 // MB kurslari
 var tb=el('cur-body');
 if(tb){
  var main=['USD','EUR','RUB','GBP','CNY','KZT','TRY','AED','JPY','CHF','KRW','KGS','TJS'];
  var rows=function(list){return list.map(function(c){return '<tr><td><span class="c">'+c.ccy+'</span> <span class="n">'+nm(c)+'</span></td><td class="num-f">'+(c.nominal>1?c.nominal+' = ':'')+fmt(c.rate)+'</td><td class="num-f '+cls(c.diff)+'">'+arrow(c.diff)+' '+fmt(Math.abs(c.diff))+'</td></tr>';}).join('')||'<tr><td class="n">—</td></tr>';};
  var all=false, q=el('cur-q'), more=el('cur-more');
  var draw=function(){var v=(q&&q.value||'').trim().toLowerCase();var list=v?cur.filter(function(c){return (c.ccy+' '+nm(c)+' '+c.ru+' '+c.en).toLowerCase().indexOf(v)>=0;}):(all?cur:cur.slice(0,5));tb.innerHTML=rows(list);if(v){if(more)more.style.display='none';}else tog(more,cur.length,5,all);};
  if(more)more.onclick=function(){all=!all;draw();if(!all)el('kurslar').scrollIntoView({block:'start'});};
  if(q)q.oninput=draw;
  draw();
  if(el('cur-date'))el('cur-date').textContent=D.currency?D.currency.date:'';
 }
 // kalkulyator (har qanday valyutadan har qanday valyutaga, so'm orqali)
 var fs=el('cv-from'),ts=el('cv-to'),inp=el('cv-amt'),out=el('cv-out');
 if(fs&&ts&&inp){
  var opts='<option value="UZS">UZS — '+T.sumname+'</option>'+cur.map(function(c){return '<option value="'+c.ccy+'">'+c.ccy+' — '+nm(c)+'</option>';}).join('');
  fs.innerHTML=opts;ts.innerHTML=opts;fs.value='USD';ts.value='UZS';
  var per=function(k){if(k==='UZS')return 1;var c=by[k];return c?c.rate/c.nominal:null;};
  var calc=function(){var a=parseFloat(String(inp.value).replace(/[\s\u00a0]/g,'').replace(',','.'));var pf=per(fs.value),pt=per(ts.value);
   if(isNaN(a)||!pf||!pt){out.textContent='—';el('cv-eq').textContent='';return;}
   var r=a*pf/pt;out.textContent=fmt(r,r>=100?2:4)+' '+ts.value;el('cv-eq').textContent='1 '+fs.value+' = '+fmt(pf/pt,pf/pt>=100?2:4)+' '+ts.value;};
  inp.oninput=calc;fs.onchange=calc;ts.onchange=calc;el('cv-swap').onclick=function(){var x=fs.value;fs.value=ts.value;ts.value=x;calc();};calc();
 }
 // oltin
 if(el('gold-body')){el('gold-body').innerHTML=gold.length?gold.map(function(g){return '<tr><td>'+g.g+' g</td><td class="num-f">'+fmt(g.sale,0)+'</td><td class="num-f">'+fmt(g.buy,0)+'</td></tr>';}).join(''):'<tr><td colspan="3" class="n">'+T.nodata+'</td></tr>';
  el('gold-date').textContent=D.gold?D.gold.date:'';}
 // aksiyalar: sohalar bo'yicha, banklar birinchi
 if(el('st-body')&&st.length){
  st.forEach(function(x){if(!x.s||!T.sec[x.s])x.s='other';});
  var secs=[];st.forEach(function(x){if(secs.indexOf(x.s)<0)secs.push(x.s);});
  var curS='bank',qs=el('st-q'),sOpen=false;
  el('st-more').onclick=function(){sOpen=!sOpen;drawS();if(!sOpen)el('aksiyalar').scrollIntoView({block:'start'});};
  if(secs.indexOf('bank')<0)curS='all';
  var ORD=['bank','ins','fin','energy','metal','build','chem','ind','trans','tel','cons','other'];secs.sort(function(a,b){var x=ORD.indexOf(a),y=ORD.indexOf(b);return (x<0?99:x)-(y<0?99:y);});
  el('st-tabs').innerHTML=secs.map(function(k){return '<button type="button" data-s="'+k+'">'+T.sec[k]+' <em>'+st.filter(function(x){return x.s===k;}).length+'</em></button>';}).join('')+'<button type="button" data-s="all">'+T.allst+' <em>'+st.length+'</em></button>';
  var row=function(x){return '<tr><td><a href="'+x.u+'" target="_blank" rel="noopener"><span class="c">'+x.t+'</span> <span class="n">'+x.n+'</span></a></td><td class="num-f">'+(x.p!=null?fmt(x.p,x.p%1?2:0):'—')+'</td><td class="num-f '+(x.c!=null?cls(x.c):'flat')+'">'+(x.c!=null?arrow(x.c)+' '+fmt(Math.abs(x.c))+'%':'—')+'</td><td class="num-f n hm">'+(x.d||T.nodeal)+'</td></tr>';};
  var drawS=function(){
   [].forEach.call(el('st-tabs').children,function(b){b.setAttribute('aria-selected',b.getAttribute('data-s')===curS?'true':'false');});
   var v=(qs&&qs.value||'').trim().toLowerCase(), h='';
   var list=st.filter(function(x){return (curS==='all'||x.s===curS)&&(!v||(x.t+' '+x.n).toLowerCase().indexOf(v)>=0);});
   var sAll=list.length;if(v){el('st-more').style.display='none';}else{tog(el('st-more'),sAll,5,sOpen);if(!sOpen)list=list.slice(0,5);}
   if(curS==='all'||v){secs.forEach(function(k){var g=list.filter(function(x){return x.s===k;});if(g.length)h+='<tr class="grp"><td colspan="4">'+T.sec[k]+' <em>'+g.length+'</em></td></tr>'+g.map(row).join('');});}
   else h=list.map(row).join('');
   el('st-body').innerHTML=h||'<tr><td colspan="4" class="n">—</td></tr>';
  };
  el('st-tabs').onclick=function(ev){var b=ev.target.closest('button');if(b){curS=b.getAttribute('data-s');sOpen=false;if(qs)qs.value='';drawS();}};
  if(qs)qs.oninput=drawS;
  drawS();
  el('st-wrap').style.display='';el('st-empty').style.display='none';
  el('st-date').textContent=D.stocks.date||'';el('st-count').textContent=D.stocks.count||st.length;
 }
 // banklar kurslari
 var bk=(D.banks&&D.banks.items)||[];
 if(D.banks&&D.banks.date){var bm=D.banks.date.match(/(\d{2})\.(\d{2})\.(\d{4})/);if(bm&&(Date.now()-Date.UTC(+bm[3],+bm[2]-1,+bm[1]))>3*864e5)bk=[];}
 if(el('bk-body')&&bk.length){
  var ccys=['USD','EUR','RUB','GBP'].filter(function(k){return bk.filter(function(b){return b.r&&b.r[k];}).length>=2;});
  var curK=ccys[0],sortK=1,sortDir=-1,bOpen=false;
  el('bk-more').onclick=function(){bOpen=!bOpen;drawB();if(!bOpen)el('banklar').scrollIntoView({block:'start'});};
  el('bk-tabs').innerHTML=ccys.map(function(k){return '<button type="button" role="tab" data-c="'+k+'">'+k+'</button>';}).join('');
  var drawB=function(){
   [].forEach.call(el('bk-tabs').children,function(b){b.setAttribute('aria-selected',b.getAttribute('data-c')===curK?'true':'false');});
   var list=bk.filter(function(b){return b.r&&b.r[curK];}).map(function(b){return {n:b.n,u:b.u,t:b.t,buy:b.r[curK][0],sell:b.r[curK][1]};});
   var bb=Math.max.apply(null,list.map(function(x){return x.buy||0;})),bs=Math.min.apply(null,list.map(function(x){return x.sell||1e15;}));
   list.sort(function(a,b){var ka=sortK===1?a.buy:a.sell,kb=sortK===1?b.buy:b.sell;return ((ka||0)-(kb||0))*sortDir;});
   var full=list.slice(),bAll=list.length;if(!bOpen)list=list.slice(0,5);tog(el('bk-more'),bAll,5,bOpen);
   el('bk-body').innerHTML=list.map(function(x){return '<tr><td><a href="'+x.u+'" target="_blank" rel="noopener">'+x.n+'</a></td><td class="num-f'+(x.buy===bb?' best-v':'')+'">'+fmt(x.buy,0)+'</td><td class="num-f'+(x.sell===bs?' best-v':'')+'">'+fmt(x.sell,0)+'</td><td class="num-f n hm">'+(x.t||'')+'</td></tr>';}).join('');
   var nb=full.filter(function(x){return x.buy===bb;})[0],ns=full.filter(function(x){return x.sell===bs;})[0];
   el('bk-best').innerHTML=(nb?'<div><span>'+T.bestbuy+'</span><b class="num-f">'+fmt(bb,0)+'</b><em>'+nb.n+'</em></div>':'')+(ns?'<div><span>'+T.bestsell+'</span><b class="num-f">'+fmt(bs,0)+'</b><em>'+ns.n+'</em></div>':'');
  };
  el('bk-tabs').onclick=function(ev){var c=ev.target.getAttribute('data-c');if(c){curK=c;drawB();}};
  [].forEach.call(document.querySelectorAll('#bk-wrap th.sort'),function(th){th.onclick=function(){var k=+th.getAttribute('data-k');if(sortK===k)sortDir=-sortDir;else{sortK=k;sortDir=k===1?-1:1;}drawB();};});
  if(curK){el('bk-wrap').style.display='';el('bk-empty').style.display='none';drawB();}
 }
}
})();
"""

# WEFB ID (02.01.2027, Bratan): kirgan odam sarlavhada «WEFB ID» yozuvi emas, dumaloq avatarini köradi (Google va THE HISOBCHI kabi).
# Kabinetdan «wefb.uz ga qaytiş» bosilganda 2 daqiqalik bir martalik kod keladi (#wid=…), sayt uni faqat ism/rasm/poçtani köradigan belgiga almaştiradi.
# Sichqonça olib borilganda — qisqa yozuv: WEFB ID, ism, poçta. Çiqiş — faqat şu saytdan (kabinetdagi «Qurilmalar»dan ham yopiladi).
WID_YOZ = {
    'uz': {'ar': 'Şaxsiy kabinet — WEFB ID', 'kab': 'Şaxsiy kabinet', 'chiq': 'Çiqiş'},
    'ru': {'ar': 'Личный кабинет — WEFB ID', 'kab': 'Личный кабинет', 'chiq': 'Выйти'},
    'en': {'ar': 'Personal account — WEFB ID', 'kab': 'Personal account', 'chiq': 'Sign out'},
}
WIDJS = r"""(function(){
var W=document.querySelector('.widw');if(!W)return;
var API='https://api.thehisobchi.uz',K='widB',M='widMen',S={};try{S=JSON.parse(W.getAttribute('data-s'))}catch(e){}
var A=W.querySelector('a.wid'),KAB=A.getAttribute('href'),B=null,P=null,RANG=['#1F4E43','#8A5A2E','#3F6476','#7A4E6B','#4E6B2E','#696A30'];
function ol(k){try{return localStorage.getItem(k)||''}catch(e){return ''}}
function qoy(k,v){try{if(v)localStorage.setItem(k,v);else localStorage.removeItem(k)}catch(e){}}
function men(){try{return JSON.parse(ol(M)||'null')}catch(e){return null}}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function rasm(p,o){var d=el('span','wid-r',String(p.harf||'W'));d.style.width=d.style.height=o+'px';d.style.fontSize=Math.round(o*.44)+'px';var n=0,k=p.email||p.ism||'';for(var i=0;i<k.length;i++)n+=k.charCodeAt(i);d.style.background=RANG[n%RANG.length];
 if(p.rasm){var im=new Image();im.alt='';im.referrerPolicy='no-referrer';im.onload=function(){d.textContent='';d.style.background='transparent';d.appendChild(im)};im.src=String(p.rasm).replace(/=s\d+-c$/,'=s'+(o*2)+'-c')}return d}
function yop(){if(P){P.remove();P=null}if(B)B.setAttribute('aria-expanded','false')}
function chiq(){var b=ol(K);qoy(K,'');qoy(M,'');chiz();if(b)fetch(API+'/hisob/sayt/chiqish',{method:'POST',headers:{authorization:'Bearer '+b}}).catch(function(){})}
function och(p){P=el('div','wid-m');P.setAttribute('role','dialog');P.setAttribute('aria-label','WEFB ID');P.appendChild(rasm(p,64));P.appendChild(el('b','',p.ism||''));if(p.email&&p.email!==p.ism)P.appendChild(el('span','wid-e',p.email));
 var a=el('a','',S.kab||'WEFB ID');a.href=KAB;P.appendChild(a);var c=el('button','',S.chiq||'×');c.type='button';c.onclick=chiq;P.appendChild(c);W.appendChild(P);B.setAttribute('aria-expanded','true')}
function chiz(){yop();if(B){B.remove();B=null}var p=ol(K)?men():null;if(!p){A.hidden=false;return}A.hidden=true;
 B=el('button','wid-a');B.type='button';B.setAttribute('aria-haspopup','dialog');B.setAttribute('aria-expanded','false');B.setAttribute('aria-label','WEFB ID: '+(p.ism||''));
 B.title=['WEFB ID',p.ism,p.email].filter(function(x,i,l){return x&&l.indexOf(x)===i}).join('\n');B.appendChild(rasm(p,32));W.appendChild(B);
 B.onclick=function(e){e.stopPropagation();if(P)yop();else och(p)}}
function yangila(m){var b=ol(K);if(!b)return;var p=men();if(!m&&p&&Date.now()-(p.t||0)<120000)return;
 fetch(API+'/hisob/sayt/men',{headers:{authorization:'Bearer '+b}}).then(function(r){if(r.status===401){if(ol(K)===b){qoy(K,'');qoy(M,'');chiz()}return null}return r.json()}).then(function(j){if(j&&j.profil&&ol(K)===b){j.profil.t=Date.now();qoy(M,JSON.stringify(j.profil));if(!P)chiz()}}).catch(function(){})}
document.addEventListener('click',function(e){if(P&&!W.contains(e.target))yop()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&P){yop();if(B)B.focus()}});
window.addEventListener('storage',function(e){if(e.key===K||e.key===M)chiz()});
function ulash(){var h=/^#wid=([0-9a-f]{20,80})$/.exec(location.hash);
if(h){try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
 fetch(API+'/hisob/sayt/almash',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({kod:h[1]})}).then(function(r){return r.json()}).then(function(j){if(j&&j.belgi&&j.profil){var e=ol(K);qoy(K,j.belgi);j.profil.t=Date.now();qoy(M,JSON.stringify(j.profil));chiz();if(e&&e!==j.belgi)fetch(API+'/hisob/sayt/chiqish',{method:'POST',headers:{authorization:'Bearer '+e}}).catch(function(){})}}).catch(function(){})}}
window.addEventListener('hashchange',ulash);ulash();chiz();yangila(false);
})();"""

def page(code, kind='home'):
    t = dict(L[code]); t.update(X[code]); e = html.escape
    if code == 'uz':
        import sys; sys.path.insert(0, str(HERE)); from yangilotin import deep
        t = deep(t)
    LN = [('uz', 'ÖZ', 'Özbekça'), ('ru', 'RU', 'Русский'), ('en', 'EN', 'English')]
    cur = [x for x in LN if x[0] == code][0]
    sfx = 'moliya/' if kind == 'moliya' else ''
    items = ''.join(f'<a href="{L[c]["path"]}{sfx}" hreflang="{c}" lang="{c}"' + (' aria-current="true"' if c == code else '') + f'><b>{ab}</b>{nmx}</a>' for c, ab, nmx in LN)
    langs = f'<details class="lng"><summary aria-label="{ {"uz":"Til","ru":"Язык","en":"Language"}[code] }"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg><span>{cur[1]}</span><i></i></summary><div class="lng-m">{items}</div></details>'
    alts = ''.join(f'<link rel="alternate" hreflang="{c}" href="https://wefb.uz{L[c]["path"]}{sfx}">\n' for c in L) + f'<link rel="alternate" hreflang="x-default" href="https://wefb.uz/{sfx}">\n'
    ids = ['biz', 'yonalishlar', 'moliya', 'brendlar', 'hamkorlik']
    nav = ''.join((f'<a href="{t["path"]}moliya/"' + (' aria-current="page"' if kind == 'moliya' else '') + f'>{e(n)}</a>') if i == 'moliya' else (f'<a href="{t["path"] if kind == "moliya" else ""}#{i}">{e(n)}</a>') for i, n in zip(ids, t['nav']))
    PT = (t['fm'] + ' — WEFB') if kind == 'moliya' else t['title']
    PD = t['fmh'] if kind == 'moliya' else t['desc']
    dirs = ''.join(f'<div class="dir reveal"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[i]}</svg><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(t['acts']))
    dirs += f'<a class="dir new reveal" href="#hamkorlik"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[5]}</svg><h3>{e(t["newdir"])}</h3><p>{e(t["newdirp"])}</p></a>'
    vals = ''.join(f'<div class="reveal"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in t['vals'])
    rot = ''.join(f'<span>{e(w)}</span>' for w in t['rot'])
    TJ = json.dumps({k: t[k] for k in ['cbu', 'gold', 'gold10', 'stocks', 'sum', 'nodata', 'eff', 'sumname', 'bestbuy', 'bestsell', 'sec', 'allst', 'newco', 'remco', 'nodeal', 'stcount', 'more', 'less']}, ensure_ascii=False)
    subj = html.escape(t['subj'])
    fut = e(t['future'])
    import re as _re
    fut = _re.sub(r'^(WEFB — (?:«|“)World Economy (?:&amp;|&) Finance Bank(?:»|”))(\S*)\s+(.*)$', lambda m: '<span class="nw"><span class="bn">' + m.group(1) + '</span>' + m.group(2) + '</span><span class="rest">' + m.group(3) + '</span>', fut, count=1)
    HOME_MAIN = f'''<main>
<section class="hero" id="biz"><div class="wrap">
<div>
<p class="eyebrow">{e(t["eyebrow"])}</p>
<h1>{e(t["h1"])}</h1>
<p class="lead">{e(t["lead"])}</p>
<p class="rot">{e(t["rotpre"])} <span class="w">{rot}</span></p>
</div>
<aside class="livecard">
<div class="lc-h"><span><span class="dot"></span>{e(t["live"])} · <span id="lc-date" class="num-f"></span></span><span>{e(t["cbu"])}</span></div>
<div id="lc-body"><div class="lc-row"><span>{e(t["loading"])}</span></div></div>
<div class="lc-f"><span>{e(t["src"])}: cbu.uz<span id="lc-eff" class="num-f"></span></span><a href="{t["path"]}moliya/">{e(t["allrates"])} →</a></div>
</aside>
</div></section>

<section class="sec alt" id="yonalishlar"><div class="wrap">
<div class="head"><div><h2>{e(t["s1"])}</h2></div><p>{e(t["s1p"])}</p></div>
<div class="dirs">{dirs}</div>
</div></section>

<section class="sec alt"><div class="wrap">
<div class="head"><div><h2>{e(t["s2"])}</h2></div></div>
<div class="vals">{vals}</div>
</div></section>

<section class="sec" id="brendlar"><div class="wrap">
<div class="head"><div><h2>{e(t["s3"])}</h2></div><p>{e(t["s3p"])}</p></div>
<div class="brands">
<a class="brand reveal" href="https://thehisobchi.uz" target="_blank" rel="noopener">
<span class="tile"><img src="/assets/thehisobchi-logo.png" alt="THE HISOBCHI" width="520" height="215"></span>
<span class="info">
<span class="top"><span class="name">THE HISOBCHI</span><span class="kind">{e(t["th"])}</span></span>
<span class="desc">{e(t["thd"])}</span>
<span class="go">thehisobchi.uz <span>→</span></span>
</span>
</a>
</div>
</div></section>

<section class="sec alt" id="hamkorlik"><div class="wrap">
<div class="partner reveal"><div><h2>{e(t["partner"])}</h2><p>{e(t["partnerp"])}</p></div>
<a class="btn" href="mailto:info@wefb.uz?subject={subj}">{e(t["write"])} →</a></div>
</div></section>

<section class="sec future" id="rahbariyat"><div class="wrap">
<blockquote>{fut}</blockquote>
<p class="sign"><span class="person">{"Gulzodabonu J. Ibrokhimova" if code=="en" else "Gulzodabonu J. Ibroximova"}</span><span class="role">{e(t["role"])}</span></p>
<small>{e(t["disc"])}</small>
</div></section>
</main>'''
    MOL_MAIN = f'''<main>
<section class="ph"><div class="wrap">
<p class="eyebrow live"><span class="dot"></span>{e(t["live"])} · <span id="ph-date" class="num-f"></span></p>
<h1>{e(t["fm"])}</h1>
<p class="lead">{e(t["fmh"])}</p>
<p class="ph-upd">{e(t["upd"])}: <span id="fm-upd" class="num-f">—</span></p>
<p class="stale" id="stale" hidden>{e(t["stale"])}</p>
</div></section>
<section class="sec mol"><div class="wrap">
<div class="fm">
<div class="card reveal" id="kurslar"><h3>{e(t["cur"])} <small>{e(t["mbnote"])} · cbu.uz · <span id="cur-date" class="num-f"></span></small></h3>
<input id="cur-q" class="q" type="search" placeholder="{e(t["search"])}" aria-label="{e(t["search"])}">
<table><tbody id="cur-body"><tr><td class="n">{e(t["loading"])}</td></tr></tbody></table>
<button class="more" id="cur-more" type="button" style="display:none"></button>
</div>
<div class="side">
<div class="card reveal conv" id="kalkulyator"><h3>{e(t["calc"])} <small>cbu.uz</small></h3>
<label class="lb" for="cv-amt">{e(t["amount"])}</label>
<input id="cv-amt" class="big" type="text" inputmode="decimal" value="100">
<div class="row2"><div><label class="lb" for="cv-from">{e(t["from_"])}</label><select id="cv-from"></select></div>
<button class="swap" id="cv-swap" type="button" aria-label="{e(t["swap"])}" title="{e(t["swap"])}">⇄</button>
<div><label class="lb" for="cv-to">{e(t["to_"])}</label><select id="cv-to"></select></div></div>
<div class="res"><span class="n" id="cv-eq"></span><b class="num-f" id="cv-out">—</b></div>
</div>
<div class="card reveal"><h3>{e(t["gold"])} <small>cbu.uz · <span id="gold-date" class="num-f"></span></small></h3>
<table><thead><tr><th>{e(t["w"])}</th><th>{e(t["sale"])}</th><th>{e(t["buy"])}</th></tr></thead><tbody id="gold-body"></tbody></table>
</div>
</div>
</div>
<div class="card reveal banks" id="banklar"><div class="bh"><h3>{e(t["banks"])} <small>{e(t["banksp"])}</small></h3>
<div class="tabs" id="bk-tabs" role="tablist"></div></div>
<div class="best" id="bk-best"></div>
<p class="stocks-empty" id="bk-empty">{e(t["banks_wait"])}</p>
<table id="bk-wrap" style="display:none"><thead><tr><th>{e(t["bank"])}</th><th class="sort" data-k="1">{e(t["bbuy"])}</th><th class="sort" data-k="2">{e(t["bsell"])}</th><th class="hm">{e(t["bupd"])}</th></tr></thead><tbody id="bk-body"></tbody></table>
<button class="more" id="bk-more" type="button" style="display:none"></button>
</div>
<div class="card reveal stk" id="aksiyalar"><h3>{e(t["stocks"])} <small>uzse.uz · {e(t["stcount"])}: <span id="st-count" class="num-f">—</span> · <span id="st-date" class="num-f"></span></small></h3>
<div class="tabs chips" id="st-tabs" role="tablist"></div>
<input id="st-q" class="q" type="search" placeholder="{e(t["stsearch"])}" aria-label="{e(t["stsearch"])}">
<p class="stocks-empty" id="st-empty">{e(t["stocks_wait"])}</p>
<table id="st-wrap" style="display:none"><thead><tr><th>{e(t["co"])}</th><th>{e(t["price"])}</th><th>{e(t["chg"])}</th><th class="hm">{e(t["lastdeal"])}</th></tr></thead><tbody id="st-body"></tbody></table>
<button class="more" id="st-more" type="button" style="display:none"></button>
</div>
<p class="fm-note">{e(t["note"])}</p>
</div></section>
</main>'''
    MAIN = MOL_MAIN if kind == 'moliya' else HOME_MAIN
    return f'''<!doctype html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(PT)}</title>
<meta name="description" content="{e(PD)}">
<meta name="theme-color" content="#10302A">
<link rel="canonical" href="https://wefb.uz{t["path"]}{sfx}">
{alts}<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="64x64" href="/favicon-64.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="WEFB">
<meta property="og:title" content="{e(PT)}"><meta property="og:description" content="{e(PD)}">
<meta property="og:url" content="https://wefb.uz{t["path"]}{sfx}"><meta property="og:image" content="https://wefb.uz/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@300;400;500&display=swap&subset=cyrillic,latin-ext" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="tick" id="tick" aria-label="{e(t["fm"])}"><div class="tick-track" id="tick-track"><span class="ti">{e(t["loading"])}</span></div></div>
<header class="hdr"><div class="wrap">
<a class="logo" href="{t["path"]}" aria-label="{e(t["home"])}"><img src="/assets/wefb-logo.png" alt="WEFB" width="480" height="123"></a>
<nav class="nav">{nav}<span class="lang">{langs}</span><span class="widw" data-s="{ html.escape(json.dumps(WID_YOZ[code], ensure_ascii=False)) }"><a class="wid" title="{ WID_YOZ[code]["ar"] }" href="https://thehisobchi.uz/kabinet.html?qayt=wefb.uz" aria-label="{ WID_YOZ[code]["ar"] }"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.6"/><path d="M4.8 19.5c1.3-3.4 4-5.2 7.2-5.2s5.9 1.8 7.2 5.2"/></svg><span>WEFB ID</span></a></span><button class="burger" id="burger" type="button" aria-label="{ {"uz":"Menyu","ru":"Меню","en":"Menu"}[code] }" aria-expanded="false" aria-controls="mnav"><i></i><i></i><i></i></button></nav>
</div>
<div class="mnav" id="mnav" hidden><div class="wrap">{nav}</div></div>
</header>
{MAIN}
<footer class="ftr" id="aloqa"><div class="wrap">
<a class="flogo" href="{t["path"]}" aria-label="WEFB"><img src="/assets/wefb-logo-orbit.png" alt="WEFB" width="538" height="360"></a>
<span class="mail"><em>{e(t["contact"])}</em><a href="mailto:info@wefb.uz">info@wefb.uz</a></span>
<span class="copy">© <span id="yr">2026</span> WEFB</span>
</div></footer>
<script>window.__T={TJ};</script>
<script>{JS}</script>
<script>{WIDJS}</script>
</body>
</html>
'''

for code, t in L.items():
    d = base if t['path'] == '/' else base / t['path'].strip('/')
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(page(code), encoding='utf-8')
    (d / 'moliya').mkdir(exist_ok=True)
    (d / 'moliya' / 'index.html').write_text(page(code, 'moliya'), encoding='utf-8')
    print(code, len(page(code)), len(page(code, 'moliya')))

# sitemap.xml va robots.txt (sanasiz — eskirib qoladigan sana yozilmaydi)
urls = []
for code, t in L.items():
    for sfx in ('', 'moliya/'):
        urls.append(f'https://wefb.uz{t["path"]}{sfx}')
(base / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
(base / 'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /data/probe/\n\nSitemap: https://wefb.uz/sitemap.xml\n', encoding='utf-8')
print('sitemap', len(urls))

# Nazorat (02.01.2027, Bratan: «hammaga örgat»): har bir sahifada WEFB ID tugmasi va kirgan odam uçun dumaloq avatar bölishi şart.
# Bittasi tuşib qolsa — sayt qurilmaydi (GitHub xat yuboradi), kamçilik jonli saytga çiqmaydi.
_xato = []
for code, t in L.items():
    d = base if t['path'] == '/' else base / t['path'].strip('/')
    for f in (d / 'index.html', d / 'moliya' / 'index.html'):
        h = f.read_text(encoding='utf-8')
        if h.count('class="widw"') != 1 or 'class="wid" title="' not in h: _xato.append(f'{f}: WEFB ID tugmasi yöq yoki sichqonça yozuvi yöq')
        if "'/hisob/sayt/men'" not in h or "B.title=" not in h or "'/hisob/sayt/almash'" not in h: _xato.append(f'{f}: kirgan odamning avatari (WEFB ID) skripti yöq')
if _xato:
    print('\n'.join('XATO: ' + x for x in _xato)); raise SystemExit(1)
print('WEFB ID nazorati: hammasi joyida')

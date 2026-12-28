// Gönderi görsellerini üretir: node gorsel/uret.js  (Playwright ve Inter yazı tipi gerekir)
// Fotoğraflı gönderilerin kaynak dosyaları depoda durmaz: KAYNAK=/klasor node gorsel/uret.js
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const LACI = '#2b2f86', KOYU = '#1b1e5c', ALTIN = '#d9b526', ACIK = '#f4f5fb';
const logo = 'data:image/jpeg;base64,' + fs.readFileSync(path.join(__dirname, 'logo.jpeg'), 'base64');

// Logodaki gibi eğik uzatılmış kesitler
const daire = r => `M${-r} 0a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`;
const poli = p => 'M' + p.map(a => a.join(' ')).join('L') + 'z';
const alti = r => poli([...Array(6)].map((_, i) => [r * Math.cos(i * Math.PI / 3), r * Math.sin(i * Math.PI / 3)].map(v => +v.toFixed(1))));
const dik = (w, h) => poli([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]);
const mentese = 'M-110 -22H20A52 52 0 1 1 20 22H-110zM66 -20a20 20 0 1 0 .1 0z';
const ozel = poli([[-80, -70], [80, -70], [80, -30], [25, -30], [25, 30], [80, 30], [80, 70], [-80, 70], [-80, 30], [-25, 30], [-25, -30], [-80, -30]]);
let sira = 0;
function cubuk(d, x, y, boy, yan = KOYU, s = 1) {
  let k = '';
  const n = Math.round(boy / 2);
  for (let i = n; i > 0; i--) k += `<use href="#K" x="${-i * 1.5}" y="${i * 1.7}"/>`;
  const id = 'k' + ++sira;
  return `<g transform="translate(${x} ${y}) scale(${s})"><defs><path id="${id}" d="${d}" fill-rule="evenodd"/></defs>
    <g fill="${yan}">${k.replaceAll('#K', '#' + id)}</g><use href="#${id}" fill="${ALTIN}" stroke="#fff" stroke-width="4"/></g>`;
}
const svg = (w, h, ic) => `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${ic}</svg>`;

// Kaynak fotoğraf; yalnızca o gönderi ilk kez üretilirken okunur
const foto = (ad, stil) => () => `<img class="foto" style="${stil}" src="data:image/jpeg;base64,${fs.readFileSync(path.join(process.env.KAYNAK || '', ad), 'base64')}">`;
const KREM = '#fbf9f0';

const G = {
  '01-tanitim': [ALTIN, `<h1>Pirincin<br>üreticisi.</h1><p>1986’dan beri MS58 pirinç çubuk, profil ve biyet üretiyoruz.</p>`,
    svg(1080, 620, cubuk(dik(210, 210), 890, 200, 420, LACI) + cubuk(alti(130), 580, 200, 420, LACI) + cubuk(daire(115), 270, 200, 420, LACI)), KOYU],
  '02-ms58-nedir': [LACI, `<h1>MS58 nedir?</h1><p>Adını bakır oranından alan bakır-çinko alaşımı.</p>
    <div class="oran"><div style="flex:58;background:${ALTIN};color:${KOYU}"><b>%57–59</b>Bakır</div><div style="flex:39;background:#fff;color:${KOYU}"><b>%38–40</b>Çinko</div></div>
    <div class="kursun"><b>%1,5–3,5</b><span>Kurşun. Miktarı alaşıma göre değişir, talaşlı işlemeyi kolaylaştırır.</span></div>`, '', '#fff'],
  '03-cw614n-cw617n': [ACIK, `<h1>CW614N mi,<br>CW617N mi?</h1>
    <div class="iki"><div style="background:${LACI};color:#fff"><b>CW614N</b><i>CuZn39Pb3</i><span>Otomat çubuk</span><span>Kurşun %2,5–3,5</span><span>Talaşlı imalat için</span></div>
    <div style="background:${ALTIN};color:${KOYU}"><b>CW617N</b><i>CuZn40Pb2</i><span>Pres malı çubuk</span><span>Kurşun %1,5–2,5</span><span>Sıcak dövme için</span></div></div>`, '', KOYU],
  '04-profiller': [LACI, `<h1>Çizimi gönderin,<br>profilini üretelim.</h1>`,
    svg(1080, 660, [[dik(130, 130), 200, 110, 'Kare'], [dik(200, 64), 735, 110, 'Lama'], [mentese, 185, 420, 'Menteşe'], [ozel, 735, 420, 'Özel']]
      .map(([d, x, y, a]) => cubuk(d, x, y, 76, '#8f7510') + `<text x="${x < 400 ? 345 : 865}" y="${y + 16}" fill="#fff" font-size="46" font-weight="700">${a}</text>`).join('')), '#fff'],
  '05-agirlik-hesabi': [ACIK, `<h1>Pirinç çubuk<br>kaç kilo gelir?</h1><p>Ölçüyü mm yazın, 1 metrenin ağırlığını kg olarak bulun.</p>
    <table>${[[daire(38), 'Yuvarlak', 'çap² × 0,00665'], [alti(42), 'Altıköşe', 'anahtar ağzı² × 0,00734'], [dik(70, 70), 'Kare', 'kenar² × 0,00847']]
      .map(([d, a, f]) => `<tr><td>${svg(130, 120, cubuk(d, 78, 48, 22, LACI))}</td><td><b>${a}</b>${f}</td></tr>`).join('')}</table>
    <div class="ornek">Ø20 mm çubuk: 20 × 20 × 0,00665 = <b>2,66 kg/m</b></div>`, '', KOYU],
  '06-biyet': [ALTIN, `<h1>Pirinç biyet,<br>istediğiniz boyda.</h1><p>Yatay kontinü döküm sistemiyle üretiyor, talebinize göre kesiyoruz.</p>`,
    svg(1080, 540, [[870, 145, 260], [560, 145, 170], [250, 145, 80]].map(([x, y, b]) => cubuk(daire(125), x, y, b, LACI)).join('')), KOYU],
  '07-teklif': [LACI, `<h1>Hızlı teklif için<br>beş bilgi yeter.</h1><ol>${['Alaşım', 'Kesit', 'Ölçü', 'Boy', 'Miktar'].map((a, i) => `<li><b>${i + 1}</b>${a}</li>`).join('')}</ol>
    <p>Türkiye’nin her yerine gönderiyor, ihracat yapıyoruz.</p>`, '', '#fff'],
  '08-foto-cubuklar': [ACIK, `<h1 style="position:absolute;top:905px">Yuvarlak<br>ve altıköşe.</h1>`, foto('DSC_8807.jpg', 'height:1180px;left:-110px;top:0'), KOYU],
  '09-foto-lama': [KREM, `<h1>Lama profiller.</h1><p>İnceden kalına, dardan genişe.</p>`, foto('DSC_8945.jpg', 'width:1000px;left:0;bottom:180px'), KOYU],
  '10-foto-elektrik': ['#fdfbf4', `<h1>Elektrik için<br>pirinç profiller.</h1><p>Bağlantı ve aksam parçalarına uygun kesitler.</p>`, foto('DSC_8766.jpg', 'width:1060px;left:0;bottom:200px'), KOYU],
  '11-foto-mentese': [KREM, `<h1>Menteşe<br>profilleri.</h1><p>Mobilya ve kapı sistemleri için.</p>`, foto('DSC_8937.jpg', 'width:1060px;left:0;bottom:270px'), KOYU],
  '12-foto-ozel-kesit': [KREM, `<h1>Standart dışı<br>kesitler.</h1><p>Çiziminize göre pirinç profil üretiyoruz.</p>`, foto('DSC_8775.jpg', 'width:1060px;left:0;bottom:210px'), KOYU],
  '13-foto-kosebent': [KREM, `<h1>Pirinç<br>köşebent.</h1><p>Farklı kol boyu ve kalınlıklarda.</p>`, foto('DSC_8758.jpg', 'width:1080px;left:0;bottom:210px'), KOYU],
  '14-pirinc-bronz': [ALTIN, `<h1>Pirinç mi,<br>bronz mu?</h1><p>İkisinin de temeli bakır. Farkı yanına eklenen metal belirler.</p>
    <div class="iki" style="margin-top:56px"><div style="height:480px;background:${LACI};color:#fff"><b>Pirinç</b><i>Bakır + çinko</i><span>Kolay işlenir</span><span>Sarı, parlak renk</span></div>
    <div style="height:480px;background:#fff;color:${KOYU}"><b>Bronz</b><i>Bakır + kalay</i><span>Aşınmaya dayanır</span><span>Kızıla çalan renk</span></div></div>`, '', KOYU],
  '15-foto-profil-demeti': [KOYU, `<h1 style="position:absolute;top:915px;text-shadow:0 0 40px #000a">Demet demet<br>pirinç profil.</h1>`, foto('P1030250.jpg', 'width:1080px;left:0;top:-250px'), '#fff'],
  '16-anahtar-agzi': [ACIK, `<h1>Altıköşe çubuk<br>nasıl ölçülür?</h1><p>Karşılıklı iki düz yüzeyin arası, yani anahtar ağzı (AA) esas alınır.</p>`,
    svg(1080, 660, `<g transform="translate(540 235)"><g transform="rotate(30)"><path d="${alti(200)}" fill="${ALTIN}" stroke="${KOYU}" stroke-width="6"/></g>
      <g stroke="${KOYU}" stroke-width="6" fill="none"><path d="M-173 0H173M-150 -20L-173 0L-150 20M150 -20L173 0L150 20"/></g>
      <text y="-28" text-anchor="middle" font-size="60" font-weight="800" fill="${KOYU}">AA</text></g>
      <text x="80" y="535" font-size="42" font-weight="700" fill="${KOYU}">Köşeden köşeye ≈ AA × 1,155</text><text x="80" y="590" font-size="38" font-weight="500" fill="${KOYU}">AA 17 mm ise yaklaşık 19,6 mm</text>`), KOYU],
  '18-foto-uretimin-icinden': [LACI, `<div style="position:absolute;left:0;top:0;width:1080px;height:262px;background:${LACI}"></div><h1 style="position:relative">Üretimin içinden.</h1>`, foto('P1030255.jpg', 'width:1080px;left:0;top:0'), '#fff'],
  '17-foto-atolye': [LACI, `<h1>Atölyemizden<br>bir kare.</h1>`, foto('P1030252.jpg', 'width:1080px;left:0;bottom:170px;clip-path:inset(0)'), '#fff'],
};
const css = `*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;font-family:'Inter Display',Inter;position:relative;overflow:hidden}
main{padding:84px 80px 0;position:relative;z-index:1}.foto{position:absolute}h1{font-size:104px;line-height:1.02;font-weight:800;letter-spacing:-.025em}p{font-size:42px;line-height:1.35;font-weight:500;margin-top:32px;max-width:880px}
body>svg{position:absolute;left:0;bottom:170px}svg text{font-family:'Inter Display'}
footer{z-index:1;position:absolute;bottom:0;left:0;right:0;height:170px;background:#fff;color:${LACI};display:flex;align-items:center;justify-content:space-between;padding:0 80px;font-size:36px;font-weight:700}footer img{height:138px}footer div{text-align:right;line-height:1.4}
.oran{display:flex;height:440px;margin-top:64px;gap:8px}.oran div{padding:36px;font-size:44px;font-weight:600}.oran b{display:block;font-size:76px;font-weight:800;letter-spacing:-.02em;white-space:nowrap}
.kursun{display:flex;gap:44px;align-items:center;margin-top:48px;font-size:36px;line-height:1.35;font-weight:500}.kursun b{font-size:68px;font-weight:800;color:${ALTIN};white-space:nowrap}
.iki{display:flex;gap:24px;margin-top:72px}.iki div{flex:1;padding:48px 40px;height:640px;display:flex;flex-direction:column}.iki b{font-size:84px;font-weight:800;letter-spacing:-.02em}.iki i{font-style:normal;font-size:40px;font-weight:600;margin-bottom:auto}.iki span{font-size:38px;font-weight:600;padding:22px 0;border-top:3px solid currentColor}
table{margin-top:44px;font-size:44px;font-weight:500;border-spacing:0}td{padding:12px 0;vertical-align:middle}td b{display:block;font-weight:800}td:first-child{width:190px}
.ornek{margin-top:32px;background:${LACI};color:#fff;font-size:38px;font-weight:500;padding:30px 36px}.ornek b{color:${ALTIN};font-weight:800}
ol{list-style:none;padding:0;margin-top:48px}li{font-size:62px;font-weight:700;padding:15px 0;display:flex;gap:40px;border-bottom:3px solid #5a5eb0}li b{color:${ALTIN};width:44px}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const [ad, [zemin, ust, alt, yazi]] of Object.entries(G)) {
    const hedef = path.join(__dirname, '../fotograflar', ad + '.jpg');
    if (fs.existsSync(hedef)) continue; // hazır görsellere dokunma
    await p.setContent(`<html lang="tr"><style>${css}</style><body style="background:${zemin};color:${yazi}"><main>${ust}</main>${typeof alt === 'function' ? alt() : alt}
      <footer><img src="${logo}"><div>+90 262 751 33 26<br>hasmetal.com</div></footer></body></html>`);
    await p.evaluate(() => document.fonts.ready);
    const alti = await p.evaluate(() => Math.round(document.querySelector('main').getBoundingClientRect().bottom));
    console.log(ad, 'içerik altı', alti);
    await p.screenshot({ path: hedef, type: 'jpeg', quality: 95 });
  }
  await b.close();
})();

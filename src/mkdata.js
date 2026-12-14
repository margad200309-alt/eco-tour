const fs=require('fs');const d=JSON.parse(fs.readFileSync(require('path').join(__dirname,'tours.json'),'utf8'));
const extra={
 gobi:{season:["5–9-р сар","May to September"],stay:["Жуулчны гэр бааз","Tourist ger camps"],region:["Өмнөговь, Дундговь","South and Middle Gobi"]},
 central:{season:["6–9-р сар","June to September"],stay:["Гэр бааз, нэг шөнө малчин айлд","Ger camps, one night with a nomad family"],region:["Төв Монгол, Өвөрхангай","Central Mongolia, Övörkhangai"]},
 khuvsgul:{season:["6–8-р сар","June to August"],stay:["Нуурын эргийн гэр бааз","Lakeshore ger camps"],region:["Хөвсгөл аймаг","Khövsgöl province"]},
 naadam:{season:["7-р сар · Наадам 11–13","July · Naadam 11–13"],stay:["Зочид буудал, гэр бааз","Hotel and ger camp"],region:["Улаанбаатар, Тэрэлж","Ulaanbaatar and Terelj"]},
 eagle:{season:["10-р сарын эхээр","Early October"],stay:["Казах айл, гэр бааз","Kazakh family stay and ger camp"],region:["Баян-Өлгий аймаг","Bayan-Ölgii province"]},
 winter:{season:["12–3-р сар","December to March"],stay:["Дулаан гэр бааз, малчин айл","Heated ger camp and a nomad family"],region:["Тэрэлжийн байгалийн цогцолборт газар","Gorkhi-Terelj National Park"]}
};
const tr={gobi:["4x4 машин","4x4 vehicle"],central:["4x4 машин","4x4 vehicle"],khuvsgul:["4x4 машин, морь","4x4 vehicle and horses"],naadam:["4x4 машин","4x4 vehicle"],eagle:["Дотоодын нислэг, 4x4 машин","Domestic flight and 4x4 vehicle"],winter:["4x4 машин, нохой чарга","4x4 vehicle and dog sled"]};
d.tours.forEach(t=>{t.mn.transport=tr[t.id][0];t.en.transport=tr[t.id][1];const e=extra[t.id];t.mn.season=e.season[0];t.en.season=e.season[1];t.mn.stay=e.stay[0];t.en.stay=e.stay[1];t.mn.region=e.region[0];t.en.region=e.region[1];});
fs.writeFileSync(require('path').join(process.env.ECU_OUT||require('path').join(__dirname,'..'),'js/data.js'),'window.ECU='+JSON.stringify(d)+';\n');
console.log('ok');

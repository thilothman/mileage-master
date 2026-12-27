// Pure logic (also unit-tested in node)
function fmtKm(n){return Number(n).toLocaleString('en-US',{maximumFractionDigits:1})}
function calcLitres(rs,price){return Math.round(rs/price*100)/100}
function calcTank(startKm,endKm,litres){var d=Math.round((endKm-startKm)*10)/10;return{distance:d,kmpl:d>0&&litres>0?Math.round(d/litres*10)/10:null}}
// lines: [{t,h,w}] from the on-device reader. ref = last known odometer (number or null).
// This bike's last wheel is 100 m (tenths of a km). A 6+ digit read means whole km + tenths wheel: 237723 -> 23772.3.
// Nothing is dropped or invented: the user always sees the raw read in the note and can edit the value.
function interp(raw){var v=raw,note='';if(raw.indexOf('.')<0&&raw.length>=6){v=raw.slice(0,-1)+'.'+raw.slice(-1);note='Read '+raw+'. The last wheel is 100 m, so I used '+fmtKm(+v)+' km.'}return{value:v,note:note}}
function pickOdometer(lines,ref){
  var map={},saw=[];
  (lines||[]).forEach(function(l){
    var raw=String(l.t||'');if(saw.indexOf(raw.replace(/\s+/g,' ').trim())<0&&raw.trim())saw.push(raw.replace(/\s+/g,' ').trim());
    var s=raw.replace(/[\s,]/g,'').replace(/km$/i,''),fixed=false;
    if(/^[0-9OoIl|.]+$/.test(s)&&(s.match(/[0-9]/g)||[]).length>=3)s=s.replace(/[Oo]/g,'0').replace(/[Il|]/g,'1');
    else if(l.c&&/^[0-9OoDQIl|itTBSsZz]+$/.test(s)&&(s.match(/[0-9]/g)||[]).length>=2&&(s.match(/[^0-9]/g)||[]).length<=2&&s.length>=4&&s.length<=7){
      s=s.replace(/[OoDQ]/g,'0').replace(/[Il|itT]/g,'1').replace(/B/g,'8').replace(/[Ss]/g,'5').replace(/[Zz]/g,'2');fixed=true}
    if(/^\d+\.?\d?$/.test(s)){var d=s.replace('.','');if(d.length>=4&&d.length<=7){
      var k=s.replace(/^0+(?=\d)/,'');
      var m=map[k]||(map[k]={raw:k,passes:{},h:0,fixed:true,from:raw.trim()});m.passes[l.p||0]=1;m.h=Math.max(m.h,l.h||0);if(!fixed)m.fixed=false}}
  });
  var c=Object.keys(map).map(function(k){var m=map[k],x=interp(m.raw),v=+x.value;
    m.value=x.value;m.note0=x.note;m.votes=Object.keys(m.passes).length;
    m.plausible=ref==null||(v>=ref&&v<=ref+3000);return m});
  if(!c.length)return{value:null,note:'Could not read the number. Type it below.',saw:saw.slice(0,8)};
  c.sort(function(a,b){return (b.plausible-a.plausible)||(b.votes-a.votes)||(a.fixed-b.fixed)||(b.h-a.h)||(b.raw.length-a.raw.length)});
  var top=c[0],note=top.note0,v=+top.value;
  if(top.fixed)note+=(note?' ':'')+'The reader saw "'+top.from+'" and I treated letters as digits. Check every digit.';
  if(ref!=null){
    if(v<ref)note+=(note?' ':'')+'Lower than the last reading ('+fmtKm(ref)+' km).';
    else if(v>ref+3000)note+=(note?' ':'')+'Much higher than the last reading ('+fmtKm(ref)+' km). Check the number.';
  }
  var alts=c.slice(1,4).map(function(m){return{value:m.value,raw:m.fixed?m.from:m.raw}});
  return{value:top.value,note:note,raw:top.raw,votes:top.votes,alts:alts};
}
if(typeof module!=='undefined')module.exports={pickOdometer,calcLitres,calcTank};

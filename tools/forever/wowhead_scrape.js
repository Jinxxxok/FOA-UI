// Wowhead 포에버 BiS 공략 칸별 표 받기 (wowhead.com 페이지의 개발자 콘솔 · 같은 사이트 fetch)
//  결과: window.__bis 문자열 → raid_wowhead_raw.txt 로 저장 → refresh_raid_wowhead.py
//  공략 본문은 HTML 안의 마크업 문자열([h3 toc="칸"] · [table] [tr] [td]등급[/td] [td][item=번호][/td])에서 읽는다
const SPECS = "WARRIOR:arms|warrior/arms/bis-gear WARRIOR:fury|warrior/fury/bis-gear WARRIOR:prot|warrior/protection/bis-gear PALADIN:holy|paladin/holy/bis-gear PALADIN:prot|paladin/protection/bis-gear PALADIN:ret|paladin/retribution/bis-gear HUNTER:bm|hunter/beast-mastery/bis-gear HUNTER:mm|hunter/marksmanship/bis-gear HUNTER:sv|hunter/survival/bis-gear ROGUE:assassination|rogue/assassination/bis-gear ROGUE:combat|rogue/combat/bis-gear ROGUE:subtlety|rogue/subtlety/bis-gear PRIEST:disc|priest/discipline/bis-gear PRIEST:holy|priest/holy/bis-gear PRIEST:shadow|priest/shadow/bis-gear SHAMAN:ele|shaman/elemental/bis-gear SHAMAN:enh|shaman/enhancement/bis-gear SHAMAN:resto|shaman/restoration/bis-gear MAGE:arcane|mage/arcane/bis-gear MAGE:fire|mage/fire/bis-gear MAGE:frost|mage/frost/bis-gear WARLOCK:aff|warlock/affliction/bis-gear WARLOCK:demo|warlock/demonology/bis-gear WARLOCK:destro|warlock/destruction/bis-gear DRUID:balance|druid/balance/bis-gear DRUID:feral|druid/feral/bis-gear-dps DRUID:guardian|druid/feral/bis-gear-tank DRUID:resto|druid/restoration/bis-gear".split(' ');
function parse(h) {
  let i = h.indexOf('[h2'); if (i < 0) i = h.indexOf('[h3');
  let r = h.slice(i); const em = r.search(/[^\\]"\);/); if (em > 0) r = r.slice(0, em + 1);   // 마크업 문자열 끝 (본문 속 \") 은 건너뜀)
  const m = r.replace(/\\r\\n/g, '\n').replace(/\\\//g, '/').replace(/\\"/g, '"');
  const out = []; let slot = null, n = 0;
  const re = /\[(h2|h3)([^\]]*)\]|\[table[^\]]*\]([\s\S]*?)\[\/table\]/g; let x;
  while ((x = re.exec(m))) {
    if (x[1]) { if (x[1] === 'h2') slot = null; else { slot = (x[2].match(/toc="([^"]*)"/) || [])[1] || 'H3?'; n = 0; } continue; }
    if (!slot) continue;
    n++;
    const rows = [];
    for (const tr of x[3].split(/\[tr[^\]]*\]/).slice(1)) {
      const cells = tr.split(/\[td[^\]]*\]/).slice(1).map(c => c.replace(/\[\/td\][\s\S]*$/, ''));
      if (cells.length < 2) continue;
      const lab = cells[0].replace(/\[br\]/g, ' ').replace(/\[[^\]]*\]/g, ' ').replace(/\s+/g, ' ').trim();
      const ids = [...cells[1].matchAll(/\[item=(\d+)/g)].map(a => a[1]);
      if (!ids.length || /^rank$/i.test(lab)) continue;
      rows.push(lab + '=' + ids.join('/'));
    }
    if (rows.length) out.push('S\t' + slot + '\t' + n + '\t' + rows.join('\u00a6'));
  }
  return out;
}
(async () => {
  const res = [];
  for (const s of SPECS) {
    const [key, path] = s.split('|');
    const h = await (await fetch('/forever/guide/classes/' + path)).text();
    const d = (h.match(/dateModified\\?"\s*:\s*\\?"(\d{4}-\d{2}-\d{2})/) || [])[1] || '';
    res.push('@' + key + '\t' + d, ...parse(h));
    await new Promise(r => setTimeout(r, 800));
  }
  window.__bis = res.join('\n');
  console.log('done', res.length);
})();

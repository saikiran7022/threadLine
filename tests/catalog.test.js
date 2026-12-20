const assert = require("node:assert/strict");
const test = require("node:test");
const C = require("../site/catalog");
const briefs = require("../site/data/problem-briefs.json");
const raw = require("../data/cases.json");
const signals = require("../data/signals.json");
global.window = {};
require("../site/data.js");
require("../site/data-cases.js");
const data = window.THREADLINE_DATA;
const cases = raw.map(C.normalize);
const ids = query => C.rank(briefs,query).map(b => b.id);

test("published data preserves every raw record, with all brief links in the slim index", () => {
  assert.deepEqual(data.briefs,briefs);
  assert.deepEqual(window.THREADLINE_CASES_FULL,raw);
  assert.deepEqual(data.signals,signals);
  assert.equal(C.byTitle(briefs).length,briefs.length);
  assert.equal(new Set(briefs.map(b => C.identity(b.id))).size,briefs.length);
  const sources = [];
  for (const b of briefs) {
    assert.notEqual(b.field,b.transfer.field);
    for (const key of ["problem","affected","tried","approach","evidence","limits","experiment"]) assert.ok(b[key]);
    for (const key of ["example","mechanism","borrow","limit"]) assert.ok(b.transfer[key]);
    for (const id of b.caseIds) assert.ok(data.cases.some(c => c.id === id));
    const refs = [...b.sources,b.transfer.source];
    assert.equal(C.sources(refs).length,refs.length);
    sources.push(...refs);
  }
  assert.equal(C.sources(sources).length,21);
});

test("speaker attribution is distinct from invented words in silence", () => {
  for (const q of [
    "Who said what in a 12 person meeting?",
    "I have a recording of 12 people talking over each other. How can I tell who is who?",
    "How do I separate voices in a group conversation?",
    "Which of the twelve people said each line?",
    "How do I keep track of who is talking in a Zoom call?",
    "I have 12 people on a call and need names next to their lines",
    "Can we put names on comments from an interview?",
    "How do I identify participants in a transcript?",
    "Who talked first in this recording?",
    "Can I label speakers in my Whisper transcript?",
  ]) assert.deepEqual(ids(q),["speaker-labels"],q);
  for (const q of [
    "My transcript includes words when no one is speaking",
    "Captions appear during silence",
    "Whisper makes up sentences when nobody speaks",
    "Subtitles show fake words over dead air",
  ]) assert.deepEqual(ids(q),["phantom-captions"],q);
});

test("ambiguous words need domain evidence in both search paths", () => {
  for (const q of [
    "Which person owns this car?",
    "Why is my online checkout so slow?",
    "My data pipeline has a memory leak",
    "Which people work at this store?",
    "Who do I call about a broken car?",
    "Which Zoom call is next?",
    "My shopping cart hangs at checkout",
    "How to monitor errors in a deployment pipeline?",
  ]) {
    assert.deepEqual(ids(q),[],q);
    assert.deepEqual(C.analogies(cases,q),[],q);
  }
  assert.ok(C.analogies(cases,"We need to detect leaks in a buried water pipeline").some(c => c.id === "ates"));
});

test("find relevant briefs, not incidental word overlaps", () => {
  for (const [query,id] of [
    ["My EV charger looks online but won't start","charger-uptime"],
    ["Our Git status is slow in a big repository","sparse-checkout"],
    ["Air quality readings are off","purpleair-drift"],
    ["Solar panels losing power","solar-wash"],
    ["My drone loses tracking over featureless terrain","sand-tracking"],
  ]) assert.deepEqual(ids(query),[id],query);
  for (const q of ["Who is the president?", "My computer simulation costs too much",
    "my drone batteries are too heavy", "My cat won't sleep", "a fast car", "costs"]) {
    assert.deepEqual(ids(q),[],q);
  }
});

test("archive retrieves concrete mechanisms outside curated topics and rejects weak associations", () => {
  const batteries = C.analogies(cases,"How can we extend flight time without heavier batteries?", "Aerospace");
  assert.ok(batteries.some(c => c.id === "ev"));
  assert.ok(batteries.every(c => c.from !== "Aerospace" && c.why && c.test));
  assert.ok(!batteries.some(c => c.id === "diaica"));
  const compute = C.analogies(cases,"My computer simulation costs too much");
  assert.ok(compute.some(c => c.id === "nn"));
  assert.deepEqual(C.analogies(cases,"my drone won't turn on"),[]);
  assert.deepEqual(C.analogies(cases,"battery"),[]);
});

test("group identities without collapsing distinct HN discussions or losing evidence", () => {
  assert.equal(C.byTitle([{title:"Café / A-B"}, {title:"Cafe AB"}]).length,1);
  const links = [
    "https://www.test.com/case/?utm_source=x", "http://test.com/case#heading",
    "https://news.ycombinator.com/item?id=1", "https://news.ycombinator.com/item?id=2",
    "http://arxiv.org/abs/2606.11140v1", "https://arxiv.org/pdf/2606.11140v2.pdf",
    "javascript:alert(1)", "https://example.org/fix.123",
  ];
  assert.equal(C.sources(links.map(url => ({url}))).length,4);
  const {papers,notes} = C.research(signals);
  assert.equal(papers.length,47);
  assert.equal(papers.reduce((n,p) => n+p.cases.size,0),75);
  assert.equal(papers.flatMap(p => [...p.cases.values()].flat()).length,77);
  assert.equal([...notes.values()].reduce((n,m) => n+m.size,0),19);
  assert.equal(papers.find(p => p.key === "2606.11140").cases.size,5);
  assert.ok(!papers.some(p => /example\.org|fix\./.test(p.url)));
});

test("drop only verified initialisms, retaining location, dates and project codes", () => {
  const titles = [
    "Laser Powder Bed Fusion LPBF Nickel Superalloy",
    "Laser Powder Bed Fusion Nickel Superalloy",
    "Aquifer Thermal Energy Storage (early pilots)",
    "Aquifer Thermal Energy Storage (ATES) Early Pilots",
    "Aquifer Thermal Energy Storage (ATES) UK",
    "Aquifer Thermal Energy Storage (ATES) 1999",
    "Aquifer Thermal Energy Storage (TEST) Early Pilots",
  ];
  assert.equal(C.byTitle(titles.map(title => ({title}))).length,5);
  const {items,total} = C.caseResults(cases,{q:"aquifer thermal energy storage early pilots"});
  assert.equal(total,2);
  assert.equal(items.length,1);
  assert.equal(cases.filter(c => c.titleKey === items[0].titleKey && c.source_url).length,2);
});

test("archive filters retain raw counts and group after filtering", () => {
  assert.equal(C.filterCases(cases,{}).length,10987);
  const filter = {from:"Computing & AI",to:"Manufacturing"};
  const all = C.caseResults(cases,filter);
  const stalled = C.caseResults(cases,{...filter,status:"stalled"});
  assert.deepEqual([all.items.length,all.total],[1838,1841]);
  assert.deepEqual([stalled.items.length,stalled.total],[981,982]);
  assert.equal(C.filterCases(cases,{q:"zwentendorf"})[0].id,"zwentendorf");
  assert.ok(!data.cases.some(c => c.id === "zwentendorf"));
});

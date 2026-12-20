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
    "Can I label speakers in my Whisper transcript?",
  ]) assert.deepEqual(ids(q),["speaker-labels"],q);
  for (const q of [
    "My transcript includes words when no one is speaking",
    "Captions appear during silence",
    "Whisper makes up sentences when nobody speaks",
    "Subtitles show fake words over dead air",
  ]) assert.deepEqual(ids(q),["phantom-captions"],q);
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

test("archive filters match the data and deduplicate after filtering", () => {
  assert.equal(C.filterCases(cases,{}).length,10999);
  const filter = {from:"Computing & AI",to:"Manufacturing"};
  assert.equal(C.filterCases(cases,filter).length,1841);
  assert.equal(C.filterCases(cases,{...filter,status:"stalled"}).length,982);
  assert.equal(C.filterCases(cases,{q:"zwentendorf"})[0].id,"zwentendorf");
  assert.ok(!data.cases.some(c => c.id === "zwentendorf"));
});

/* Pure catalog operations, shared by the static app and offline tests. */
const Catalog = (() => {
  const identity = text => String(text ?? "").normalize("NFKD").toLowerCase()
    .replace(/\p{M}/gu, "").replace(/&/g, "and").replace(/[^\p{L}\p{N}]/gu, "");
  const unique = (items, key) => {
    const seen = new Set();
    return items.filter(item => {
      const id = key(item);
      if (!id || seen.has(id)) return false;
      seen.add(id);
      return true;
    });
  };
  // Only remove an acronym that repeats the initials immediately before it.
  // Keep project codes, qualifiers and unrelated uppercase words intact.
  function titleKey(title) {
    title = String(title ?? "");
    return identity(title.replace(/\b[A-Z]{2,8}\b/g, (token, offset) => {
      const prior = title.slice(0,offset).match(/[\p{L}\p{N}]+/gu) || [];
      const initials = prior.slice(-token.length).map(word => word[0]).join("").toUpperCase();
      return initials === token ? "" : token;
    }));
  }
  const byTitle = items => unique(items, item => item.titleKey || titleKey(item.title));

  function source(record) {
    try {
      const url = new URL(record.url);
      if (!/^https?:$/.test(url.protocol) || /(^|\.)example\.(org|net|com)$/.test(url.hostname)
          || /^fix\./i.test(record.arxiv_id)) return null;
      const arxiv = /(^|\.)arxiv\.org$/.test(url.hostname) &&
        url.pathname.match(/^\/(?:abs|pdf)\/(\d{4}\.\d{4,5})(v\d+)?(?:\.pdf)?\/?$/i);
      if (arxiv) {
        const id = arxiv[1] + (arxiv[2] || "");
        return { key: arxiv[1], title: record.title || id, id, url: `https://arxiv.org/abs/${id}` };
      }
      url.hash = "";
      for (const key of [...url.searchParams.keys()]) {
        if (/^(utm_|fbclid|gclid)/i.test(key)) url.searchParams.delete(key);
      }
      url.searchParams.sort();
      const key = url.host.replace(/^www\./, "") + url.pathname.replace(/\/+$/, "") + url.search;
      return { key, id: url.hostname, title: record.title || url.hostname, url: url.href };
    } catch {
      return null;
    }
  }
  const sources = list => unique((list || []).map(source).filter(Boolean), item => item.key);

  // Keep underlying rows for provenance, but show each paper ↔ case only once.
  function research(signals) {
    const papers = new Map(), byCase = new Map(), notes = new Map();
    for (const row of signals) {
      const id = row.caseId || row.case_id;
      if (!row.sources?.length) {
        if (!notes.has(id)) notes.set(id, new Map());
        notes.get(id).set(identity(row.headline), row);
        continue;
      }
      for (const src of sources(row.sources)) {
        if (!papers.has(src.key)) papers.set(src.key, { ...src, cases: new Map() });
        const paper = papers.get(src.key);
        if (!paper.cases.has(id)) paper.cases.set(id, []);
        paper.cases.get(id).push(row);
        if (!byCase.has(id)) byCase.set(id, new Set());
        byCase.get(id).add(paper);
      }
    }
    return { papers: [...papers.values()], byCase, notes };
  }

  const blockerAliases = new Map([
    ["Manufacturing precision", "Manufacturing precision & scale"],
    ["Regulation & trust", "Regulation & public trust"],
    ["Forecasting uncertainty", "Forecasting & uncertainty"],
    ["Extraction cost", "Drilling & extraction cost"],
  ]);
  function normalize(row) {
    return {
      ...row,
      titleKey: titleKey(row.title),
      from: row.from || row.field || "",
      blockerType: blockerAliases.get(row.blockerType) || row.blockerType || "",
      blocker: row.blocker || row.why_stalled || "",
      era: row.era || row.stalled || "",
      score: row.score ?? row.impactScore,
      unlocks: [...new Set(row.unlocks || [])],
      status: row.status || "stalled",
    };
  }
  function caseResults(cases, { q, from, to, status, blocker, sort }) {
    const terms = String(q || "").trim().toLowerCase().split(/\s+/).filter(Boolean);
    const matches = cases.filter(c => {
      if (from && c.from !== from || to && !c.unlocks.includes(to) ||
          status && c.status !== status || blocker && c.blockerType !== blocker) return false;
      if (!terms.length) return true;
      const text = [c.title, c.id, c.era, c.from, ...c.unlocks, c.blockerType, c.blurb,
        c.blocker, c.unlock, c.then, c.now].join(" ").toLowerCase();
      return terms.every(term => text.includes(term));
    });
    if (sort === "score") matches.sort((a,b) => (b.score || 0) - (a.score || 0));
    if (sort === "title") matches.sort((a,b) => a.title.localeCompare(b.title));
    if (!sort && terms.length) {
      const rank = c => terms.filter(term => c.title.toLowerCase().includes(term)).length;
      matches.sort((a,b) => rank(b) - rank(a));
    }
    return { items:byTitle(matches), total:matches.length };
  }
  const filterCases = (cases, filters) => caseResults(cases,filters).items;

  const stop = new Set(("a an and are as at be but can do does for from had has have how i if in is it its " +
    "me my need of on or our so that the their there this to too us we what when where which while who " +
    "why will with would you your problem problems help want find make using use get keep during over " +
    "actually also should after before only please getting high stop said fast cost costs much too time " +
    "line working work people one other each person need slow taking long way check still back").split(" "));
  const word = text => text.toLowerCase().replace(/ies$/, "y").replace(/(?<![su])s$/, "");
  // Domain plus intent, in any order. A transcript alone doesn't distinguish
  // attribution from invented words. Expand into vocabulary, never record IDs.
  const attribution = /\b(names|overlap\w*|apart|identify|separat\w*|label\w*|distinguish|attribut\w*|interrupt\w*|diari[sz]\w*|talking over|who is who)\b/;
  const concepts = [
    // A call or meeting without explicit speech needs more than "who"/"which".
    ["speaker diarization", /\b(speakers?|voices?|speaking|talking|talked|said|spoke|talkers?)\b/,
      /\b(whose|which|who|name|naming)\b/],
    ["speaker diarization", /\b(speakers?|voices?|speaking|talking|meetings?|calls?|conversations?|podcasts?|interviews?|talkers?|transcripts?)\b/,
      attribution],
    ["captions silence hallucinations", /\b(transcri\w*|whisper|captions?|subtitles?|words?|speech recognition|audio)\b/,
      /\b(silen\w*|quiet|pauses?|no one|nobody|nothing|invent\w*|made up|making up|fake|false|imaginary|noise|hallucinat\w*|dead air|no (audio|sound|speech)|phantom)\b/],
    ["ev charger", /\b(ev|electric car|vehicle|charging station|charge point|car|ccs)\b/, /charg|uptime|payment/],
    ["air quality", /\b(air|smoke|aqi|particulate|particle|pm2|pollution|humidity)\b/, /sensor|monitor|quality|pollution|readings|drift|aqi/],
    ["solar panels", /\b(solar|sunlight|photovoltaics?|pv)\b/, /panel|power|output|soil|dust|dirt|clean|wash|degrad/],
    ["visual odometry", /\b(flying|landing|camera|drone|robot|optical|visual)\b/, /featureless|textureless|track|no landmarks|blank|sand|flow|odometry/],
    ["git status", /\b(git|monorepo|repository|repo|version control|source tree|sparse index)\b/, /checkout|status|sparse|folder|files|slow|latency/],
  ];
  function words(text) {
    return new Set((String(text).toLowerCase().match(/[\p{L}\d]+/gu) || [])
      .filter(term => term.length > 1 && !stop.has(term)).map(word));
  }
  // A strong contextual match outranks incidental vocabulary in the description.
  function rank(items, query) {
    const q = query.toLowerCase();
    const intent = concepts.filter(([, domain, symptom]) => domain.test(q) && symptom.test(q));
    const terms = [...words(query)];
    if (!query.trim()) return byTitle(items);
    const results = [];
    for (const item of items) {
      const strong = words([item.title, ...(item.keywords || [])].join(" "));
      const weak = words([item.problem, item.affected, item.transfer?.mechanism].join(" "));
      const hits = terms.filter(term => strong.has(term) || weak.has(term));
      const context = intent.find(([phrase]) => [...words(phrase)].every(term => strong.has(term)));
      const distinctive = item.keywords?.some(key => identity(key) === identity(query)) ||
        hits.some(term => strong.has(term) &&
          /^(whisper|monorepo|purpleair|diarization|ingenuity|git|pm2|rdtool)$/.test(term));
      const primary = hits.filter(term => strong.has(term)).length;
      if (!context && !distinctive && primary < 2) continue;
      const score = (context ? 20 : 0) + primary * 4 + hits.length;
      results.push({ ...item, hits, rank:score });
    }
    const best = Math.max(0, ...results.map(r => r.rank));
    return byTitle(results.filter(r => r.rank >= best / 2)
      .sort((a,b) => b.rank - a.rank));
  }

  // A trigger and a constraint must both be present. A shared category alone
  // isn't enough: require a concrete mechanism in the archived unlock too.
  const bridges = [
    ["Energy density", /batter(y|ies)|power pack|energy storage/, /heavy|weight|mass|flight time|endurance|range|runtime|last|density|lighter/,
      /lithium.ion|li-ion|\bwh\/kg|silicon.anode|cell chemistry/i, "Energy stored per unit of mass",
      "Compare usable watt-hours at a fixed total mass under the same load. Include the packaging and check peak power; cell ratings alone can overstate system gains."],
    ["Compute cost", /computation|compute\b|simulation|data processing|model training|rendering|cpu|gpu/, /expensive|cost|slow|time|parallel|hours|latency|speed/,
      /parallel|gpu|accelerator|cuda/i, "Parallel work instead of a serial bottleneck",
      "Replay one representative batch before and after parallelizing independent work. Include data transfer and check output agreement; a serial step can erase the gain."],
    ["Material limits", /corros|\brust|degrad|durab/, /metal|salt|pipe|coating|steel|alloy|marine|seawater/,
      /corrosion|rust/i, "A surface or alloy that tolerates the environment",
      "Compare published degradation rates against the same exposure and temperature. Reject comparisons with different chemistry or maintenance requirements."],
    ["Sensing & observability", /\b(buried|underground|downhole|subsea|borehole|aquifer|reservoir|pipeline carrying (water|gas|oil)|(water|gas|oil|fuel|sewer|steam) (pipe|pipeline|main)s?)\b/, /leak|monitor|detect|sensor|fault|measure/,
      /distributed (fiber|fibre|acoustic)/i, "Indirect sensing along an inaccessible route",
      "Replay known events against a remote sensing trace. Count missed events and nuisance alerts, then check that site noise and sensor spacing are comparable."],
    ["Forecasting & uncertainty", /weather|\bwind\b|storm|flood|\brain\b/, /predict|forecast|uncertain|warning/,
      /weather prediction|weather model/i, "Using a model to anticipate changing conditions",
      "Backtest the model and a simple persistence forecast on a held-out season. Compare misses at equal false-alarm rates; rare events may not be represented."],
    ["Material limits", /film|sheet|membrane|fabric|surface/, /thin|lightweight|deploy|fold|tear|weight/,
      /ultrathin|laminated|reflective film/i, "A thin deployable surface",
      "Compare mass per square metre and usable area after repeated folding. Discard options that fail the required strength or service environment."],
    ["Drilling & extraction cost", /drill|rock|borehole|underground/, /expensive|slow|depth|cost|deep/,
      /drill|borehole/i, "Reducing the cost of reaching depth",
      "Benchmark time and cost per metre against comparable geological logs. Include tool changes; different rock hardness can reverse the ranking."],
    ["Membrane / interface efficiency", /desalin|membrane|saltwater|brine/, /separat|efficien|filter|power|energy|throughput/,
      /nanofluid|membrane|selectiv/i, "Selective transport through an interface",
      "Compare selectivity at equal flow and pressure using existing measurements. Include fouling and pumping losses before assuming a benefit."],
  ];

  function analogies(cases, query, target) {
    const q = query.toLowerCase();
    const results = [];
    for (const [blocker, trigger, constraint, mechanism, why, test] of bridges) {
      if (!trigger.test(q) || !constraint.test(q)) continue;
      // Generated catalog summaries often repeat boilerplate category text
      // under “unlock”. Never match against that as if it were an observation.
      const pool = cases.filter(c => c.blockerType === blocker && c.from !== target &&
        (c.source_url || (c.now && !c.source_page)) && c.unlocks.some(f => f !== c.from) && mechanism.test(c.unlock));
      pool.sort((a,b) => Number(!!b.source_url) - Number(!!a.source_url)
        || Number(!!b.now) - Number(!!a.now));
      for (const c of unique(pool, c => c.from).slice(0, 3)) results.push({ ...c, why, test });
    }
    return byTitle(results);
  }
  return { identity, unique, byTitle, source, sources, research, normalize, caseResults, filterCases, rank, analogies };
})();
if (typeof module !== "undefined") module.exports = Catalog;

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
  const byTitle = items => unique(items, item => identity(item.title));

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
      from: row.from || row.field || "",
      blockerType: blockerAliases.get(row.blockerType) || row.blockerType || "",
      blocker: row.blocker || row.why_stalled || "",
      era: row.era || row.stalled || "",
      score: row.score ?? row.impactScore,
      unlocks: [...new Set(row.unlocks || [])],
      status: row.status || "stalled",
    };
  }
  function filterCases(cases, { q, from, to, status, blocker, sort }) {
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
    return byTitle(matches);
  }

  const stop = new Set(("a an and are as at be but can do does for from had has have how i if in is it its " +
    "me my need of on or our so that the their there this to too us we what when where which while who " +
    "why will with would you your problem problems help want find make using use get keep can during over " +
    "actually also should there after before on only please during").split(" "));
  const word = text => text.toLowerCase().replace(/ies$/, "y").replace(/(?<!s)s$/, "");
  const language = [
    [/\b(who (was talking|spoke|said what)|tell .*voices apart|label (the )?voices|speaker identification|distinguish voices)\b/i, "speaker diarization"],
    [/\b(silent|no (sound|speech)|nobody (talks|speaks)|no one (speaks|is talking)|quiet audio)\b/i, "silence"],
    [/\b(invent\w*|made up|making up|fake words|imaginary)\b/i, "hallucination"],
    [/\b(subtitles?|transcrib\w*)\b/i, "captions"],
    [/\b(charging station|charge point|car won.t charge)\b/i, "ev charger"],
    [/\b(air pollution|aqi|particulate)\b/i, "air quality"],
    [/\b(sunlight|photovoltaics?|pv)\b/i, "solar"],
  ];
  function words(text) {
    return new Set((String(text).toLowerCase().match(/[\p{L}\d]+/gu) || [])
      .filter(term => term.length > 1 && !stop.has(term)).map(word));
  }
  // Award a term once, in the strongest matching field. Do not show made-up
  // confidence percentages: the visible reasons are the actual shared words.
  function rank(items, query) {
    const aliases = language.filter(([pattern]) => pattern.test(query)).map(([, term]) => term);
    const terms = [...words([query, ...aliases].join(" "))];
    if (!query.trim()) return byTitle(items);
    if (!terms.length) return [];
    const results = [];
    for (const item of items) {
      const strong = words([item.title, ...(item.keywords || [])].join(" "));
      const weak = words([item.problem, item.affected, item.transfer?.mechanism].join(" "));
      const hits = terms.filter(term => strong.has(term) || weak.has(term));
      const score = hits.reduce((total, term) => total + (strong.has(term) ? 4 : 1), 0);
      if (score >= 4) results.push({ ...item, hits, rank: score });
    }
    const best = Math.max(0, ...results.map(r => r.rank));
    return byTitle(results.filter(r => r.rank >= best / 2 && (terms.length <= 2 || r.rank > 4 || aliases.length))
      .sort((a,b) => b.rank - a.rank));
  }

  // A trigger and a constraint must both be present. A shared category alone
  // isn't enough: require a concrete mechanism in the archived unlock too.
  const bridges = [
    ["Energy density", /batter(y|ies)|power pack|energy storage/, /heavy|weight|mass|flight time|endurance|range|runtime|last|density|lighter/,
      /lithium.ion|li-ion|wh\/kg|silicon.anode|cell chemistry/i, "Energy stored per unit of mass",
      "Compare usable watt-hours at a fixed total mass under the same load. Include the packaging and check peak power; cell ratings alone can overstate system gains."],
    ["Compute cost", /comput|simulation|processing|training|rendering|cpu|gpu/, /expensive|cost|slow|time|parallel|hours|latency|speed/,
      /parallel|gpu|accelerator|cuda/i, "Parallel work instead of a serial bottleneck",
      "Replay one representative batch before and after parallelizing independent work. Include data transfer and check output agreement; a serial step can erase the gain."],
    ["Material limits", /corros|rust|degrad|durab/, /metal|salt|pipe|coating|steel|alloy|marine|seawater/,
      /corrosion|rust/i, "A surface or alloy that tolerates the environment",
      "Compare published degradation rates against the same exposure and temperature. Reject comparisons with different chemistry or maintenance requirements."],
    ["Sensing & observability", /buried|underground|pipeline|downhole|inaccessible|remote/, /leak|monitor|detect|sensor|fault|measure/,
      /distributed (fiber|fibre|acoustic)/i, "Indirect sensing along an inaccessible route",
      "Replay known events against a remote sensing trace. Count missed events and nuisance alerts, then check that site noise and sensor spacing are comparable."],
    ["Forecasting & uncertainty", /weather|wind|storm|flood|rain|demand|outage/, /predict|forecast|uncertain|warning/,
      /ensemble|probabilistic|uncertainty/i, "A range of forecasts instead of one prediction",
      "Backtest an ensemble and a single estimate on a held-out season. Compare misses at equal false-alarm rates; rare events may not be represented."],
    ["Material limits", /film|sheet|membrane|fabric|surface/, /thin|lightweight|deploy|fold|tear|weight/,
      /film|laminate/i, "A thin deployable surface",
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
      const pool = cases.filter(c => c.blockerType === blocker && c.from !== target &&
        (c.source_url || c.now) && c.unlocks.some(f => f !== c.from) && mechanism.test(c.unlock));
      pool.sort((a,b) => Number(!!b.source_url) - Number(!!a.source_url)
        || Number(!!b.now) - Number(!!a.now));
      for (const c of unique(pool, c => c.from).slice(0, 3)) results.push({ ...c, why, test });
    }
    return byTitle(results);
  }
  return { identity, unique, byTitle, source, sources, research, normalize, filterCases, rank, analogies };
})();
if (typeof module !== "undefined") module.exports = Catalog;

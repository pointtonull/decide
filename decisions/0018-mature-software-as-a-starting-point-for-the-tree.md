# 0018: mature software as a starting point for the tree: none found does what the tree does, the engine stays ours, and two ideas are worth borrowing

Date: 2026-12-14. Status: proposed; an evaluation from documentation, package metadata and source searches, nothing
installed or run, nothing added to `pyproject.toml`, no code, test or skill text changed (the scripts are throwaway, outside
the repo). Follows ADR 0013 (the tree as a record and a check), ADR 0014 (the stop test and the ranking from the
person's order alone), ADR 0016 (the libraries: none added) and ADR 0017 (the replay and the gaps it found). TODO task:
`tree: is there mature software we can use as starting point?`.

## Context

ADR 0016 looked at *libraries* for the three jobs of the tree (the engine, the tree, the drawing) and found the standard
library enough. This ADR asks the other question: is there a finished *application or method with code* for deciding
with a person that the tree could start from, as a dependency, a fork, or a design to borrow? What a starting point has
to do is set by the ADRs already written, so the candidates are dropped at the first test they fail, in this order:

1. **No numbers as input.** It takes ordinal answers only: a yes, a pick, a comparison (ADR 0001 decision 4, ADR 0013
   decision 3, ADR 0014 decision 1).
2. **It chooses the next question or says when to stop** from what has been answered (ADR 0014 decisions 2 to 4), or
   infers answers so that questions can be skipped. A tool that only records or draws is ADR 0015's and 0016's ground.
3. **It fits a public MIT repo**: a licence that allows it, maintained, runs as a library or plain CLI on Python 3.13,
   no GUI or server (ADR 0003, `CLAUDE.md` ground rules). A commercial or GUI-only tool can still be a *design
   reference*, which is recorded apart and never as a dependency.
4. **It keeps the person's order of options and does not lean** (SKILL.md rule 2).

"Mature" here is only what the metadata shows: a release in the last two years, a stated licence, documentation. No
issue tracker was read.

## Decision

1. **No software found is a starting point. The engine stays the standard-library one of ADR 0016 decision 1.** What the
   tree needs is a table of the outcome of each option in each state, an order the person gave, and a stop test and a
   ranking of the open unknowns over it. Each family below fails one of the four tests (the table says which), and the
   three nearest fail on different ones:
   - **PAPRIKA is the nearest overall**: ordinal answers, picks the next question, skips the ones earlier answers
     imply. It is closed, and what it asks about is pairs of attribute profiles to score, not unknowns over states of
     the world, so there is nothing in it for a stop test.
   - **GeNIe is the nearest in purpose**: it ranks questions by value of information, from probabilities, and is not open.
   - **DEX is the nearest in input**: it takes ordinal values and asks the person nothing.

   What none of them does is the combination the tree is for: ordinal answers over states of the world, a stop test,
   and a ranking of the unknowns by what they leave to ask.
2. **Verdict per family**, the flagship first, the test it failed in bold:

   | family | flagship, as checked | licence | verdict |
   | --- | --- | --- | --- |
   | numeric decision-analysis suites | GeNIe / SMILE (BayesFusion), OpenMarkov, SilverDecisions; TreeAge, PrecisionTree, DPL, Analytica, Hugin, Netica only named | GeNIe: free for teaching and research only, else by contact; OpenMarkov: none found in the repo; SilverDecisions: LGPL-3.0 | **fail 1** (SilverDecisions: 1 not checked, **fails 3**: a browser app, last push 2023-03-04). One design reference: GeNIe's question ranking (decision 4) |
   | DEX / DEXi | DEXiPy 1.0.0 (Python, reads models made in DEXi or DEXiWin) | DEXiPy MIT; DEXiWin GPL-3.0 or later and the classic DEXi without source (both from search-result summaries) | passes 1 (ordinal value sets), **fails 2**: evaluates alternatives against a model, asks the person nothing, and cannot make or edit a model in Python |
   | PAPRIKA (1000minds) | 1000minds | proprietary; patent US 7552104 shown as expired by Google Patents (2024-06-14), five other patents unchecked | passes 1 and 2, **fails 3**: closed, no API found, no open-source version found. **Design reference** (decision 3a) |
   | robust ordinal regression (UTA-GMS, GRIP) | R packages `rorutadis` 0.4.2 (2017-01-17) and `MCDA` 0.1.0 (2023-11-24) | GPL-3, EUPL | **fails 3**: the software found is R and GPL-3 or EUPL, and `rorutadis` has not been released since 2017. (Its method works on additive value functions over numeric criterion scores, from a search summary, not read.) **Design reference** (decision 3b) |
   | Even Swaps | Smart-Swaps (Aalto), a web tool, 2007 paper | not found | **fails 1**: swaps are value trade-offs between attributes |
   | Python MCDA packages | pymcdm 1.4.1 (MIT), scikit-criteria 0.10 (BSD-3-Clause), pyDecision 5.1.8 (licence field "GNU", GitHub says none) | as listed | **fail 1** (a numeric decision matrix, weights, and MIN or MAX per criterion) and 2 (no question selection in any) |
   | possibilistic and qualitative decision trees (Dubois, Prade, Sabbadin, Fargier) | none | none | no code found, papers only |

   The stop rule of the search was applied: once a family's flagship failed 1 or 2 on a primary source, the rest of the
   family was not dug into.
3. **Two ideas are worth borrowing. Neither is code, and neither is built here.** Both belong to tasks already in
   `TODO.md`, and this ADR adds none.
   a. **From PAPRIKA: ask the person's order of the outcomes by the pair whose answer settles the most others, and never
      ask a pair that earlier answers already imply.** 1000minds says PAPRIKA "selects your next question" so as to
      eliminate as many future questions as possible, and "immediately identifies and eliminates ... all other pairs
      ... whose rankings are logically implied" (X over Y and Y over Z implies X over Z); the answers are ordinal
      ("left, right or equal"), and the Wikipedia article says the decision maker "may cease ranking whenever she
      likes". That is ADR 0014 decision 4's rule (ask what leaves the least to ask) and decision 7's partial order (a
      stop that holds on the comparisons made holds however the rest were completed), applied to pairs of outcomes. It speaks to the open `skill: decide-together: get the person's order
      of the outcomes ...` and to how one order question is picked over another. It does not settle where an order
      question ranks among the *unknowns*, which is the open `tree: evaluate: where an order question ...` task, and
      its numeric output (points from linear programming) is what the project rules out, so only the question half is
      taken. The skipping itself is a transitive closure, which ADR 0016 decision 3 leaves to a few lines of the
      engine (or `nx.transitive_closure` if networkx is ever added). Only the idea is taken: the claims of the patents
      were not read, and a use of more than the idea needs them read.
   b. **From robust ordinal regression: the names "necessary" and "possible" for a fact that holds under every way the
      person's order could be completed, or under some.** Greco, Mousseau and Słowiński's method gives the decision
      maker a necessary and a possible recommendation: the necessary relation holds when every compatible value
      function prefers a to b, the possible one when at least one does, and more comparisons from the person enrich
      the first and narrow the second until they meet (EJOR 2008, as summarised in search results; the paper was not
      read). ADR 0014 decision 7 says
      the same thing in a sentence and left the verdicts under a partial order unchecked. When that check is made, this
      is the literature to read first. It is for additive value functions over numeric criterion scores, so its proofs
      are not the tree's, and no code is wanted.
4. **GeNIe's question ranking is the one external confirmation of the job, not of the method.** BayesFusion's own page
   lists "value of information calculation that rank-orders possible diagnostic tests and questions" next to chance
   nodes "with general, Noisy MAX and Noisy Adder distributions". A tool built to rank questions exists and takes the
   probabilities this project does not have. It is the same job as ADR 0014 decision 4 over different inputs.

## Alternatives

- **Fork or depend on a numeric suite and feed it invented numbers.** Rejected: ADR 0013 ("Scored payoffs",
  "Equal weights") and ADR 0001 decision 4 already rule that out. The suites that compute a value of information
  need the numbers by construction, and the one that ranks questions (GeNIe) is also closed.
- **DEXiPy as the engine, with the tree written as a DEX model.** Not taken. A DEX model is a hierarchy of *attributes*
  of an alternative, aggregated by decision tables made beforehand in the DEXi GUI. The tree here is a table of options
  by *states of the world* grown a question at a time, and DEXiPy cannot build or edit a model. If a person's decision
  ever comes as several ordinal attributes to weigh and not as unknowns to resolve, it would be the thing to try (Revisit
  when).
- **The Python MCDA packages for ranking options.** Not taken: ranking options by weighted criteria is not the stop
  test, and their input is a numeric matrix with weights. Their "ordinal" hits are utilities to compare rankings
  (scikit-criteria) and the Ordinal Priority Approach (pyDecision), which ranks experts, criteria and alternatives
  from numeric inputs.
- **Write nothing, ask the model as now.** ADR 0013's alternative, not this ADR's.

## Consequences

- The project's own code is the engine, as ADR 0016 said: about 50 lines and their tests, and no dependency or licence to
  track. This ADR removes the doubt that a finished tool would have saved that work.
- **The tree is not a thing existing software does.** Ordinal-only answers over states, a stop test, and a ranking of the
  unknowns by what they leave to ask were found in no tool. That is a limit of this search (Evidence), not a proof, and
  it also means the first use (the open `tree: try` task) is the only test of whether the idea earns its keep.
- The two borrowed ideas change no ADR and add no task. They are pointers for the order-question tasks already open, and
  3a would let that work start from "ask the pair that implies most" and not from a blank page.
- Public repo: the facts here are about public tools; no decision of the person's is described, and the examples are the
  tools' own.
- A tool read only from search-result summaries (DEXiWin's and DEXi's licences) is marked as such; nothing here relies on
  those two for a decision.

## Revisit when

- A tool turns up that takes ordinal answers over states of the world and ranks or stops questions: reopen decision 1.
  Also when ADR 0013's revisit line fires and a person gives numbers of their own, since GeNIe, OpenMarkov and the
  numeric packages then become relevant for the arithmetic (ADR 0016 says a few lines may still do).
- The order questions are built (`skill: decide-together: get the person's order of the outcomes ...`): read Hansen and
  Ombler (J. Multi-Criteria Decision Analysis 15, 2008) before taking anything of PAPRIKA beyond decision 3a, and the
  other patents' status in the places that matter.
- ADR 0014's verdicts under a partial order are checked: read the robust ordinal regression papers (decision 3b) and
  consider `nx.transitive_closure` (ADR 0016).
- A decision comes as several ordinal attributes to weigh: try DEXiPy on a model made in DEXiWin, and read the DEXiWin
  manual and licence from a source that is reachable (the DEX site was not, Evidence).

## Evidence

All of it fetched or run on 2026-12-14; scratch files in `/tmp/decide-sw-eval` (not in the repo, not kept).

- **Searches**: eight web searches, one per family or product (DEXi, PAPRIKA, robust ordinal regression, Even Swaps,
  possibilistic trees, the three Python MCDA packages, OpenMarkov, GeNIe) and a ninth for possibilistic code. Their
  results are titles and a model-written summary, not the pages, so a claim that rests only on one is marked above or
  here.
- **PyPI JSON API** (`pypi.org/pypi/<name>/json`):

  | package | version | last upload | licence | runtime dependencies |
  | --- | --- | --- | --- | --- |
  | dexipy | 1.0.0 | 2024-10-09 | MIT (its repository's `LICENSE.md`) | matplotlib |
  | pymcdm | 1.4.1 | 2026-11-30 | MIT | numpy, scipy, pandas, matplotlib, tabulate |
  | scikit-criteria | 0.10 | 2026-08-06 | BSD-3-Clause (text in the field) | numpy, networkx, pandas, scipy, scikit-learn, pulp, seaborn, others |
  | pyDecision | 5.1.8 | 2026-10-12 | field "GNU"; GitHub `NOASSERTION` | flask, openai, google-genai, llmx, scikit-learn, others |

  GitHub (`gh api repos/...`): scikit-criteria BSD-3-Clause, last push 2026-11-10; pyDecision no licence detected, last
  push 2026-10-15; SilverDecisions LGPL-3.0, last push 2023-03-04, JavaScript; OpenMarkov no licence field, last push
  2026-12-11, Java.
- **DEX**: the DEXiPy README and `LICENSE.md` from `repo.ijs.si/markobohanec/dexipy` (MIT, 2022-2024; "restricted to
  using models produced externally by the DEXi/DEXiWin software and does not provide functionality for creating and/or
  editing DEXi models"); DEXiPy's "Basic Concepts" page and the "DEX Software" page, both read from the Internet Archive's
  copies (2024-12-07 and 2025) because `dex.ijs.si` refused the connection from this machine (the fetch agent and `curl`
  both). DEXiPy's functions as listed there: read a model, define alternatives, `evaluate`, `selective_explanation`,
  `plus_minus`, `compare_alternatives`, charts; none asks the person. The page says "DEX software is free and
  distributed under liberal licenses, such as MIT or GPL, depending on the product. DEXi Suite is open-source." The
  DEXiWin GPL-3.0-or-later and the classic DEXi "freeware, no source" come from a search-result summary of `dex.ijs.si`
  pages, which were not opened. The DEXi and DEXiWin manuals were not read, so what DEXi's "selective explanation" and
  "plus-minus" analyses do beyond their names is not known here.
- **PAPRIKA / 1000minds** (by a fetch agent): `1000minds.com/paprika` (verbatim for its first part), the Wikipedia
  articles "Potentially all pairwise rankings of all possible alternatives" and "1000minds" (infobox: licence
  "Proprietary"), `1000minds.com/intellectual-property` (US 7552104, AU, PCT, NZ 526447, NZ 607753, NZ 527785) and
  Google Patents for US 7552104 B2 (priority 2003-06-13, "Expired - Lifetime", anticipated expiration 2024-06-14, with
  Google's note that the status is not a legal conclusion). A GitHub repository search for "PAPRIKA pairwise ranking"
  returned no results; PyPI's search page returned a challenge page and was not read. So "no open-source version" is one
  query and half a check. The 1000minds pricing page was not fetched, so "no API" is only that none was found on the
  pages read.
- **GeNIe, SMILE, OpenMarkov, SilverDecisions** (by a fetch agent, quotes verbatim from the pages): `bayesfusion.com/genie`
  ("Chance nodes with general, Noisy MAX and Noisy Adder distributions", the value-of-information line quoted in decision 4,
  "GeNIe Modeler is a graphical user interface (GUI) to SMILE Engine"), `bayesfusion.com/smile` (a C++ library with
  Java, Python, R and .NET wrappers, "optimal selection of questions and tests"), `bayesfusion.com/downloads` (free "for
  academic teaching and research use", a 30-day trial for business, licensing terms by contact). Source availability,
  and whether a chance node needs a full table, were not found stated. OpenMarkov: the repository README, a Maven layout,
  no `LICENSE` file at its top level and none in `pom.xml`; the project's site refused the connection, so its licence is
  unknown here. A GitHub code search of the repository found `AnalysisType.EVPI` in `sensitivityAnalysis` and an EVPI
  label in the `costEffectiveness` resources (at most six results per query were shown), which suggests a
  probabilistic analysis; that was not checked in the code. SilverDecisions: site says "free and open source decision tree software",
  LGPL-3 on GitHub; whether it needs probabilities and payoffs was not found.
- **Python MCDA, source of the wheels** (downloaded into their own directories, searched with `grep`, never imported or
  run): pymcdm 81 files, scikit-criteria 74, pyDecision 106. Hits for "next question", "value of information" and
  "EVPI": none in all three. "ordinal": none in pymcdm; three in scikit-criteria (rank-comparison and statistics
  helpers); five files in pyDecision (the Ordinal Priority Approach, a web page entry and a comment). scikit-criteria's
  `DecisionMatrix` takes "the alternative matrix, weights and objectives (MIN, MAX)" (its module docstring),
  pyDecision's `topsis_method(dataset, weights, criterion_type, ...)` takes a numeric array, and pymcdm's base
  `__call__(self, matrix, weights, types, ...)` ranks "alternatives from decision matrix `matrix`, with criteria weights
  `weights` and criteria types `types`" (only TOPSIS's `_method` was read besides it, not the other 25-odd methods).
- **Robust ordinal regression**: the abstract of Greco, Mousseau, Słowiński, EJOR 2008 and two survey snippets, through
  search results (necessary and possible relations, interactive use); CRAN's API for `rorutadis` (0.4.2, 2017-01-17,
  GPL-3, "Robust Ordinal Regression UTADIS", sorting) and `MCDA` (0.1.0, 2023-11-24, EUPL). The Decision Deck and diviz
  tools were not found by search and not opened.
- **Even Swaps**: the Smart-Swaps abstract at `sal.aalto.fi` (Mustajoki and Hämäläinen, Decision Support Systems 44,
  2007: "an elimination process based on value trade-offs", "preference programming"). A PHP package with a BSD licence
  listed on PHP Classes was seen in search results, not opened.
- **Possibilistic decision trees**: two searches found papers and theses (Ben Amor, Fargier, Sabbadin and others,
  optimistic and pessimistic criteria, dynamic programming for trees and influence diagrams) and a 2009 mention of a
  toolbox for possibilistic influence diagrams (PIDT); no repository and no download page. None of the papers was read in
  full.
- **Not searched at all**: DMN rule engines (decision tables), argument-mapping tools, conditional-preference-network
  (CP-net) software, and chat assistants for decisions. They are neighbours, not the families the task named, and the
  stop rule was applied to the rest.
- **What limits the result**: nothing was installed, imported or run; the commercial suites were named, not opened, except
  BayesFusion's pages (TreeAge's page returned only its title); Hugin and Netica were not opened; the claim "none does
  what the tree does" rests on nine searches and the reads above, and a tool that a different search would find is
  possible. A fetch agent's summaries were used for the pages read through it, and one of its own summaries contradicted
  the verbatim text it had fetched (about the word "patented" on the 1000minds page), so only text it marked verbatim is
  used for quotes.

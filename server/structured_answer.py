"""Deterministic structured-answer channel (SP2 Phase 1).

resolve(query) anchors known entities against the full meta.yaml vocabulary, detects
generic capability-intent cues, and assembles a StructuredFacts bundle of TRUE facts to
inject into the LLM context. Conservative by construction: zero hardcoded q-ids or
variable names; intent misfire is at worst recall-additive (extra true facts), never a
wrong answer; correctness of counts is back-stopped by the grounding gate, decoupled
from intent detection."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import structlog

from server.attribute_filter import META_KEY, parse_attribute_ask
from server.meta_store import MetaStore

log = structlog.get_logger()

# Generic language shapes — NOT tied to any q-id or variable. Each cue gates firing.
_COUNT_CUES = ("how many", "number of", "count of", "how much")
_ENUM_CUES = ("which domain", "what domain", "list ", "all domains", "every domain",
              "which variables", "what variables", "enumerate")
_ATTR_CUES = ("label", "role", "core designation", " core ", "data type", " type ",
              "what is the label", "definition of")
_CODELIST_CUES = ("codelist", "controlled term", "ct code", "terminology", "code list")


def detect_intents(query: str) -> set[str]:
    ql = query.lower()
    intents: set[str] = set()
    if any(c in ql for c in _COUNT_CUES):
        intents.add("count")
    if any(c in ql for c in _ENUM_CUES):
        intents.add("enumerate")
    if any(c in ql for c in _ATTR_CUES):
        intents.add("attribute")
    if any(c in ql for c in _CODELIST_CUES):
        intents.add("codelist")
    return intents


@dataclass(frozen=True)
class CheckableCount:
    subject: str   # e.g. "TAETORD"
    kind: str      # "domains" | "variables"
    value: int     # e.g. 43
    # Other counts that are legitimately stated about the same subject and must not be
    # read as a misstatement of `value` (e.g. the sizes of a domain's attribute groups
    # next to its total variable count). Empty for every pre-existing count.
    also_ok: tuple[int, ...] = ()


@dataclass
class StructuredFacts:
    text_block: str
    checkable_counts: list[CheckableCount] = field(default_factory=list)
    advisory_block: str = ""  # SP3: non-authoritative, non-exhaustive (curated relations)


_VAR_TOKEN_RE = re.compile(r"\b[A-Z][A-Z0-9]{1,7}\b")
_CT_TOKEN_RE = re.compile(r"\bC\d{4,6}\b")


def _statable_counts(group_sizes: dict[str, int], asked: set[str], total: int) -> set[int]:
    """Counts a correct answer may state about one attribute's grouping of a domain:
    every group's size and its complement ("54 variables are not Required" — with the
    three Core groups a complement is also every two-group sum: "24 are Required or
    Expected"), plus the sum of the groups the question named and its complement ("38
    variables with a Qualifier role"). Not every subset sum: nine Role groups would
    allow almost any number and blind the gate."""
    sizes = list(group_sizes.values())
    out = set(sizes) | {total - n for n in sizes}
    named = sum(n for val, n in group_sizes.items() if val in asked)
    if named:
        out |= {named, total - named}
    return {n for n in out if 0 < n < total}


# Value order of the grouped attribute lines; attributes not listed keep first-seen order.
_GROUP_ORDER = {"Core": ("Req", "Exp", "Perm")}
# Cap on domains one question gets an attribute table for (same cap as the S1 spec seats).
_MAX_TABLE_DOMAINS = 3


class StructuredAnswerer:
    def __init__(self, store: MetaStore, lookup=None):
        """`lookup` (a server.structured_lookup.StructuredLookup, shared vocabulary with
        S1) switches on the per-domain attribute facts (F-2): the grouped attribute
        table and domain-own values on the named-variable line. None = legacy output,
        byte-identical to before the lever existed."""
        self.store = store
        self.lookup = lookup

    def _asked_domains(self, query: str) -> list[str]:
        return self.lookup.query_domains(query) if self.lookup is not None else []

    def _attribute_table(self, query: str) -> tuple[str, list[str]]:
        """Variables of the asked domain(s) grouped by the asked attribute, from each
        domain's OWN records — the deterministic answer to "which variables of X are
        Req / Timing / Num", which per-variable chunks cannot be ranked for. Names the
        source file per domain so the answer can cite a file that S1 also seats.
        Returns (text, {domain: counts an answer may legitimately state about that
        domain's variables besides the total}); ("", {}) when it does not apply."""
        if self.lookup is None:
            return "", {}
        ask = parse_attribute_ask(query)
        if ask is None:
            return "", {}
        if not self.lookup.has_domain_context(query):
            return "", {}  # "required vars for the PR pipeline": PR is not a domain here
        domains = self._asked_domains(query)
        if not 1 <= len(domains) <= _MAX_TABLE_DOMAINS:
            return "", {}
        if self.lookup.names_domain_specific_variable(query):
            return "", {}  # a question about one named variable, not about the variable set
        lines: list[str] = []
        covered: dict[str, set[int]] = {}
        for dom in domains:
            recs = self.store.domain_variable_records(dom)
            if not recs:
                continue
            sizes = covered.setdefault(dom, set())
            for attr in ask.attrs:
                groups: dict[str, list[str]] = {}
                for rec in recs:
                    groups.setdefault(rec[META_KEY[attr]], []).append(rec["name"])
                order = [v for v in _GROUP_ORDER.get(attr, ()) if v in groups]
                order += [v for v in groups if v not in order]
                lines.append(
                    f"- Domain **{dom}** — variables grouped by {attr} "
                    f"(from domains/{dom}/spec.md; all {len(recs)} variables, each listed once):"
                )
                # Each group line carries its domain: merge_facts de-dupes whole lines,
                # and two domains often share a group verbatim ("Role = Identifier (2):
                # STUDYID, DOMAIN") — without the domain the second one would be dropped.
                lines += [f"  - {dom} — {attr} = {val} ({len(groups[val])}): {', '.join(groups[val])}"
                          for val in order]
                sizes.update(_statable_counts(
                    {val: len(names) for val, names in groups.items()},
                    {v for a, v in ask.values if a == attr}, len(recs)))
            # a question filtering on several attributes at once ("Char AND Permissible")
            # is answered with the size of the intersection
            named = {a: {v for a2, v in ask.values if a2 == a} for a in ask.attrs}
            if sum(1 for vals in named.values() if vals) >= 2:
                both = sum(1 for r in recs
                           if all(r[META_KEY[a]] in vals for a, vals in named.items() if vals))
                if 0 < both < len(recs):
                    sizes.add(both)
        return "\n".join(lines), covered

    def _anchored_variables(self, query: str) -> list[str]:
        # only uppercase tokens that are real meta.yaml variables (entity anchoring)
        return [t for t in _VAR_TOKEN_RE.findall(query) if t in self.store.known_variables]

    def _anchored_codelists(self, query: str) -> list[str]:
        return [c for c in _CT_TOKEN_RE.findall(query) if c in self.store.known_ctcodes]

    def _anchored_domains(self, query: str) -> list[str]:
        # Gate: only anchor 2-letter domain codes when the query carries an SDTM/domain context
        # signal. Without this, common English abbreviations (PR, DM, CO, IS, …) collide with
        # SDTM domain codes and cause false anchoring on off-topic queries.
        # Variable anchoring (long tokens) and codelist anchoring (Cxxxx) are unaffected.
        ql = query.lower()
        if "domain" not in ql and "sdtm" not in ql:
            return []
        return [t for t in _VAR_TOKEN_RE.findall(query) if t in self.store.known_domains]

    def resolve(self, query: str) -> StructuredFacts | None:
        base = self._resolve_entities(query)
        try:
            table, group_sizes = self._attribute_table(query)
        except Exception:  # noqa: BLE001
            # The table is an addition. If it breaks, keep the facts and the counting
            # gate that existed before it (the router would otherwise drop them all with
            # the exception) — and say so in the log rather than fail silently.
            log.warning("attribute_table_failed", exc_info=True)
            return base
        if not table:
            return base
        if base is None:
            return StructuredFacts(text_block=table)
        # An answer to "which variables of EX are Timing" states GROUP sizes ("12 Timing
        # variables"). The counting gate knew only the domain total (37) and read "12
        # variables" next to "EX" as a wrong total, appending a correction (seen
        # end-to-end, .work/13_retrieval_gaps/evidence/e2e h2_08). The counts the table
        # supports (group sizes and their sums, see _statable_counts) are therefore
        # allowed alongside the total; any other number is still a violation ("EX has
        # 30 variables").
        counts = [
            CheckableCount(c.subject, c.kind, c.value,
                           also_ok=tuple(sorted(group_sizes[c.subject] - {c.value})))
            if c.kind == "variables" and c.subject in group_sizes else c
            for c in base.checkable_counts
        ]
        return StructuredFacts(text_block=f"{base.text_block}\n{table}",
                               checkable_counts=counts,
                               advisory_block=base.advisory_block)

    def _resolve_entities(self, query: str) -> StructuredFacts | None:
        intents = detect_intents(query)
        if not intents:
            return None  # must-not-fire: entity without capability intent
        variables = self._anchored_variables(query)
        codelists = self._anchored_codelists(query)
        domains = self._anchored_domains(query)
        if not variables and not codelists and not domains:
            # corpus-total fallback: explicit SDTM-wide count, no specific entity anchored
            ql = query.lower()
            corpus = any(p in ql for p in ("sdtm", "in total", "altogether", "the model"))
            if corpus and ("count" in intents or "enumerate" in intents):
                lines: list[str] = []
                if "domain" in ql:
                    lines.append(
                        f"- SDTM defines exactly **{self.store.n_domains}** domains."
                    )
                if "variable" in ql:
                    lines.append(
                        f"- SDTM defines **{self.store.n_unique_variables}** unique variables "
                        f"({self.store.n_variable_entries} variable entries across all domains)."
                    )
                if lines:
                    return StructuredFacts(
                        text_block="\n".join(lines), checkable_counts=[]
                    )
            return None  # must-not-fire: no anchored entity and no corpus phrase

        lines_: list[str] = []
        counts: list[CheckableCount] = []
        asked_domains = self._asked_domains(query)

        for var in dict.fromkeys(variables):  # de-dupe, preserve order
            attr = self.store.variable_attributes(var)
            if attr is None:
                continue
            domains_ = self.store.domains_for_variable(var)
            n = len(domains_)
            # F-2: Role/Core differ across domains for some variables; `attr` is the
            # first-seen domain's record. When the question names a domain that carries
            # the variable, state THAT domain's values (and say which) — otherwise the
            # block would contradict the grouped attribute table for the same domain.
            own = [(d, rec) for d in asked_domains
                   if (rec := self.store.variable_attributes_in_domain(var, d)) is not None]
            if own:
                lines_ += [
                    f"- **{var}** in domain {d} — {rec['label']} "
                    f"(Role: {rec['role']}; Type: {rec['type']}; Core: {rec['core']}) "
                    f"[from domains/{d}/spec.md]."
                    for d, rec in own
                ]
                # CT codes can be domain-specific too (FOCID carries C119013 only in OE)
                ct_codes = list(dict.fromkeys(c for _d, rec in own for c in rec["ct_codes"]))
            else:
                ct_codes = attr["ct_codes"]
                lines_.append(
                    f"- **{var}** — {attr['label']} "
                    f"(Role: {attr['role']}; Type: {attr['type']}; Core: {attr['core']})."
                )
            lines_.append(f"  Appears in exactly **{n}** SDTM domains: {', '.join(domains_)}.")
            if ct_codes:
                lines_.append(
                    f"  Controlled-terminology codes: {', '.join(ct_codes)}."
                )
            counts.append(CheckableCount(var, "domains", n))

        for code in dict.fromkeys(codelists):
            cl = self.store.codelist(code)
            if cl is None:
                continue
            doms = self.store.domains_for_codelist(code)
            vars_ = self.store.variables_for_codelist(code)
            lines_.append(
                f"- **{code}** — codelist \"{cl['name']}\" "
                f"(extensible: {cl['extensible']}; {cl['term_count']} terms; "
                f"file {cl['termfile']}). "
                f"Used by {len(vars_)} variables across {len(doms)} domains: {', '.join(doms)}."
            )
            if "enumerate" in intents:
                lines_.append(
                    f"  Variables using it: {', '.join(vars_)}."
                )
            counts.append(CheckableCount(code, "domains", len(doms)))
            counts.append(CheckableCount(code, "codelist_variables", len(vars_)))

        for dom in dict.fromkeys(domains):
            info = self.store.domain_info(dom)
            if info is None:
                continue
            nv = info["n_variables"]
            lines_.append(
                f"- Domain **{dom}** — {info['label']} "
                f"(Class: {info['class']}; Structure: {info['structure']}). "
                f"Contains exactly **{nv}** variables."
            )
            counts.append(CheckableCount(dom, "variables", nv))
            if "enumerate" in intents:
                lines_.append(
                    f"  Variables: {', '.join(self.store.variables_in_domain(dom))}."
                )

        if not lines_:
            return None
        return StructuredFacts(text_block="\n".join(lines_), checkable_counts=counts)


def build_structured_answerer(store: MetaStore, kb_root, attribute_facts: bool) -> StructuredAnswerer:
    """The one assembly point for StructuredAnswerer (server/main.py and
    eval/run_eval.py both call it, so prod and eval cannot wire it differently).
    `attribute_facts` is the domain_attribute_facts lever: on -> the answerer shares
    S1's domain/variable recogniser; off -> legacy output."""
    lookup = None
    if attribute_facts:
        from server.structured_lookup import StructuredLookup  # lazy: avoids an import cycle
        lookup = StructuredLookup(kb_root, store)
    return StructuredAnswerer(store, lookup=lookup)


def merge_facts(*facts: StructuredFacts | None) -> StructuredFacts | None:
    """Merge several StructuredFacts (SP2 + SP3) into one, de-duping text lines (exact),
    checkable_counts (by subject/kind/value), and advisory lines. Order = first-seen.
    Returns None if all None; returns the single object unchanged if only one present."""
    present = [f for f in facts if f is not None]
    if not present:
        return None
    if len(present) == 1:
        return present[0]

    def _dedup_lines(blocks: list[str]) -> str:
        seen: set[str] = set()
        out: list[str] = []
        for block in blocks:
            for ln in block.split("\n"):
                if not ln.strip():
                    out.append(ln)  # blank/whitespace lines always pass through
                elif ln not in seen:
                    seen.add(ln)
                    out.append(ln)
        return "\n".join(out)

    counts: list[CheckableCount] = []
    seen_c: set[tuple] = set()
    for f in present:
        for c in f.checkable_counts:
            key = (c.subject, c.kind, c.value)
            if key not in seen_c:
                seen_c.add(key)
                counts.append(c)
    return StructuredFacts(
        text_block=_dedup_lines([f.text_block for f in present]),
        checkable_counts=counts,
        advisory_block=_dedup_lines([f.advisory_block for f in present if f.advisory_block]),
    )


class CompositeAnswerer:
    """Merge several answerers' resolve() outputs (SP2 StructuredAnswerer + SP3
    GraphAnswerer) so app.state.answerer.resolve() returns one merged StructuredFacts —
    router/eval call sites are unchanged."""

    def __init__(self, answerers: list):
        self._answerers = answerers

    def resolve(self, query: str) -> StructuredFacts | None:
        return merge_facts(*[a.resolve(query) for a in self._answerers])


_FACTS_HEADER = "## Structured Facts (authoritative, exhaustive, from SDTM metadata)"

_ADVISORY_HEADER = ("## Related context (curated, non-exhaustive — derived from prose, "
                    "may be incomplete; do not claim this list is complete)")


def augment_context(facts: StructuredFacts | None, context: str) -> str:
    """Prepend the authoritative facts block (+ optional advisory block) ahead of the
    retrieved context. Shared by router.py (prod) and run_eval.py (eval)."""
    if facts is None:
        return context
    out = f"{_FACTS_HEADER}\n\n{facts.text_block}"
    if facts.advisory_block:
        out += f"\n\n{_ADVISORY_HEADER}\n\n{facts.advisory_block}"
    return f"{out}\n\n---\n\n{context}"

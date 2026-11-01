# Chapter 16.5
# Canonical MicroMaxocracy: the Domestic Branch in System Units

> **Editorial note:** Created in August 2026 in collaboration with ox-alpha, following the precedent of Ch. 9.5 (SDV-S): a ramification that does not replace Ch. 16 but **anchors it to the canon**, resolving the frictions of units, notation and processes detected when contrasting it with the implementation (`app/micromax_bp.py`) and with the general axioms. English translation by DeepSeek, October 2026.

> **Translator's note (31-10-2026).** The household acronyms are the ones this translation has used since February, following Ch. 16: **DDC** (direct domestic contributions), **EHC** (economic household contributions), **AET** (available energy time) and **SSI** (safety scale). The system units keep the same criterion: **VFV** = VHV, **VDF** = SDV, **IVT** = TVI, and **UEP** = PIU of the Spanish edition. The ecosystem floor keeps its corpus name, `SDV-E` (here VDF-E), as the synthetic one keeps `SDV-S`.

## 16.5.1 The Coherence Problem: Three Verifiable Frictions

MicroMaxocracy (Ch. 16) was designed as an entry door: deliberately simple, workable with paper and pencil. But contrasted with the general system, three frictions emerge that a mature maxocratic household should not inherit:

| # | Friction | Evidence | Axiom under tension |
|---|---|---|---|
| 1 | **The fact is born already valued**: the "domestic VFV" is a scalar (`time × effort × mental load × scope`), not the vector `[T, V, R]` | Formula Ch. 16 §16.2; single field in `log_cdd` | Fact/Value separation (Ch. 7 §7.5) and T13 |
| 2 | **EHC lives in fiat money**: the second account measures "% of income contributed" | Ch. 16 §16.3; `monthly_income` in the member configuration | The foundational premise: replacing fiat accounting (Ch. 5 §5.1) |
| 3 | **Notation collision**: the weights of the equilibrium are called α=0.6, β=0.3, γ=0.1 — but γ is already the axiomatic exponent of aversion to suffering (γ≥1) and α/β/δ are the weights of price | Glossary: two definitions of γ coexist today | T13 (transparency: one symbol, one meaning) |

There is a fourth, quieter gap: the household does not participate in the vital organs of the system — no γ check-ins, no protective INV1, no option to encode its agreements. This ramification closes all four.

## 16.5.2 Guiding Principle

> **The household is not a parallel system with borrowed vocabulary: it is the smallest fractal of the complete system.**

The rule is the same one that has governed since the cell (Ch. 1): each level inherits and expands the ethics of the lower level, never replaces it. That is why this ramification **does not change how the household is lived**; it changes in which units what is lived is accounted for, so that a household in Bogotá and a planetary cohort can be read in the same accounting language.

## 16.5.3 Single Unit: the Vectorial Domestic VFV

The fact/value separation (Ch. 7 §7.5) is restored inside the household:

### Layer 1 — The fact (objective vector)

Every domestic task is recorded as a vector:

$$VFV_{household} = [T, V, R]$$

- **T**: objective duration in hours (`duration_hours`), double entry included (T_direct; the T_inherited of appliances and infrastructure is optional at low resolution, Ch. 7 §7.3).
- **V**: lives affected when applicable (care of children, the sick, animals — weighted LCU, Ch. 9/9.5). In tasks with no sentient third parties, V = 0.
- **R**: household resources consumed (water, energy, inputs). An honest pencil estimate is valid.

### Layer 2 — The valuation (consensual coefficients)

The multipliers of the original design **do not disappear: they change layer**. Effort, mental load, scope and the FIC factors (attention, fragmentation, loneliness) become **explicit coefficients of social valuation**, negotiated by the household (exactly as the original Layer 2 prescribed):

$$VFV^{weighted}_{household} = T \times (w_e \cdot E) \times (w_m \cdot M) \times (w_a \cdot A)$$

The weighted metric exists **for the equilibrium calculation**, never to replace the vector: the datum stays clean forever (INV3 applied to the household: no VFV may be hidden or pre-mixed).

## 16.5.4 The Conversion of Money: Canonical EHC = IVT Sold

The second account frees itself from fiat with a direct translation:

$$EHC_{IVT} = \frac{\text{income contributed to the common fund}}{\text{the member's vital hourly rate}}$$

That is: **the hours of life each member sold to the market to sustain the household**. All accounts are thus in the same unit — hours of life — and the equilibrium becomes comparable between members (T2: fundamental temporal equality made arithmetic).

| Mode | How EHC is computed | When to use it |
|---|---|---|
| **Bridge** (transitional) | % of income contributed (as in Ch. 16) | Levels 0–1; households that do not yet know their hourly rate |
| **Canonical** (destination) | IVT sold (formula above) | Level 2 and beyond; requirement for agreements as MaxoContracts |

The vital hourly rate is declared by each member and reviewed in the annual audit — it is an honest declaration, not tax data: whoever donates unpaid work to the household declares a rate of 0 and their EHC_IVT is zero by choice, not by poverty.

## 16.5.5 Released Notation: Farewell to the Collision

The weights of the equilibrium are renamed so as to leave α, β, γ, δ exclusively to the axioms of price (Ch. 11 §11.6):

| Before (Ch. 16) | Now (canonical branch) | Meaning |
|---|---|---|
| α = 0.6 | **p₁** | weight of direct domestic contribution |
| β = 0.3 | **p₂** | weight of economic contribution (in IVT sold) |
| γ = 0.1 | **p₃** | weight of available energy time |

General style rule that this chapter institutes: **one Greek symbol, one single meaning across the whole corpus** (T13). Domestic weights use lowercase Latin consonants with a subscript.

## 16.5.6 Domestic γ and INV1: the Household That Listens to Life

The pattern of Bridge A (γ that listens to life) reaches the domestic fractal:

- **Well-being check-in per member** (an already existing weekly ritual, now with a record): each member reports their γ with a source. **Drops are always listened to**; improvements follow the agreed window (semantics identical to `MAXO_CHECKIN_WINDOW_DAYS`).
- **INV1-Household**: if any member's γ falls below 1.0 sustainedly, the **Detox Protocol** of Ch. 16 §16.5 is activated — which is thus recognized as the domestic form of ethical retraction: the system serves people, not the other way around.
- **Red SSI ≡ structural γ<1**: the Safety Scale was intuitively the same threshold; now we say it with the common notation. And under INV1-Household, red closes nothing: it activates **Domestic Shield Mode** — *one's own record is never blocked* (Right to a Protected Record); what is hidden from the other cohabitants are the figures of the person under protection. Protection that silences is not protection: it is violation with another face.

## 16.5.7 Domestic Agreements as Lightweight MaxoContracts (Optional, Level 3+)

When the household wants to armor a recurring agreement, it invents nothing: it uses the Ethical Legos (Ch. 17 §17.1) with templates already tested in the Cohort (§17.7: shared cleaning, interest-free lending, group meals):

- **ReciprocityBlock** (T17): balances the weighted VFV between members — asymmetry >70% requires explicit acknowledgment before activating, as in any contract.
- **WellnessProtectorBlock** (T16): monitors the domestic γ check-ins.
- **Ethical retraction**: detox with Tenderness — forgiveness modulates the consequence, never erases the accounting (Ch. 13 §13.13).

The domestic contract is **optional and reversible**: many households will live happily at Level 2 all their lives. Code should not be a prison in the kitchen either (INV4).

## 16.5.8 Domestic Traceability: Transparency Inward, Opacity Outward

Here the canonical branch states something the general system had not yet declared:

> **The household is the basic unit of Sacred Opacity.**

- **Inward**: every record is auditable by the members (intra-household T13) — ledgers, monthly audits, γ history, the provenance of each agreement.
- **Outward**: household data are collective Opaque Time (Ch. 5 §5.9B; Ch. 7 §7.9). They leave the household only aggregated, anonymized and voluntary (the data that feed public policy, Ch. 16 §16.7).

Radical transparency does not scale toward the interior of private life: it scales toward the shared truth of those who share a roof.

## 16.5.9 Complete Correspondence of Processes

| Domestic process (Ch. 16) | Analogue in the general system | Canonical change |
|---|---|---|
| Task ledger | VFV of exchanges (`forms/exchange`) | Vector [T,V,R] + coefficients in Layer 2 |
| Weekly check-in | γ check-ins (`/contracts/<id>/checkin`, Bridge A) | Record with source; asymmetric policy |
| Monthly audit | Coherence audit + stats | Minutes with provenance (T13) |
| SSI / Detox Protocol | INV1 + ethical retraction + Tenderness | γ<1 threshold; **Shield Mode** (own record never blocked, figures hidden from others); protocolized forgiveness |
| Levels 0–4 | Variable resolution of the VFV (Ch. 7 §7.3) | No changes; bridge→canonical mode at Level 2+ |
| Non-indexable emotional work | Free Zone of VFV (15 §15.6) + Dimension E (7 §7.9) | Reinforced: the canonical branch does not colonize the opaque |

## 16.5.10 Retroactive Compatibility

No existing household is invalidated:

1. The historical scalar of DDC is reinterpreted as `VFV^weighted` (it always was); the vector is recorded from now on alongside it.
2. The bridge mode of EHC remains valid indefinitely for those who prefer it — canonicity is a destination, not an entry requirement.
3. The weights p₁/p₂/p₃ keep the typical values 0.6/0.3/0.1 of the original design; only the symbol changes, not the agreement.

## 16.5.11 Implementation Status and Next Action

| Component | Status |
|---|---|
| Domestic hub (`app/micromax_bp.py`: household, cdd, safety-survey, audits, dashboard) | 🟢 live |
| This chapter (theoretical standard) | 🟢 created (Aug 2026) |
| **Domestic Shield Mode** — own record never blocked + figures hidden from others + discreet view with private real data | 🟢 implemented (Aug 2026, Max's field finding) |
| `wants_support` private opt-in stored with the SSI (does not alter the score, never visible to the household) | 🟢 implemented (Aug 2026) |
| **Optional [T,V,R] vector in each task** (`v_ucv`, `r_units`, `r_notes`) — clean fact comparable with the general system, weighted scalar intact | 🟢 implemented (Aug 2026) |
| **Canonical EHC by IVT sold** (`ceh_mode` + `hourly_rate`; homogeneous unit only when the whole household adopts it, fiat fallback with explicit `ceh_unit`) | 🟢 implemented (Aug 2026) |
| Weights p₁/p₂/p₃ exposed in the dashboard output | 🟢 implemented (Aug 2026) |
| **Regenerative credit** — negative `r_units` in DDC (EVV §4.3): care of the Natural Kingdom that returns more than it takes | 🟢 implemented (Aug 2026, §16.5.14) |
| **Domestic γ check-ins** — the heartbeat of the household with INV1-Household; the distress of a protected person never crosses onto another's screen | 🟢 implemented (Aug 2026) |
| Complete canonical UI — VFV vector in DDC (with regenerative credit), EHC mode + vital hourly rate, well-being card with check-in and INV1-Household banner | 🟢 implemented (Aug 2026) |
| Domestic contract templates in the builder | 🔴 pending (Cohort templates already exist) |
| **Support Network Bridge v1** (`/support/offers`): care offers tuned by SSI signal, only with opt-in; the answers never travel | 🟢 implemented (Aug 2026) |
| Support Network Bridge v2 — publication of care offers by the community + complete circuit with human facilitation | 🔴 next wave |
| **VDF-E** — Vital Dignity Floor for Ecosystems + INV2-E (summoned by §16.5.14) | 🔴 next great ramification |

**Next action**: domestic γ check-ins and the first real neighborhood-scale experiment (a shared flat or a residential complex operating §16.5.13).

## 16.5.12 SSI as a Signal of Need: the Bridge toward the Support Network

The six questions of the Safety Scale are not only an entry filter: they are a **map of needs**. Each "yes" describes something concrete that the person needs and probably cannot obtain inside their household:

| SSI signal | Need it describes | Support the community can offer |
|---|---|---|
| Fear of expressing disagreement | Protected voice, accompaniment | Emotional accompaniment, trained listening |
| Money coercively controlled | Economic independence | Financial advice, employment routes, resources |
| Threats when questioning tasks | Legal safety | Legal advice, safe reporting routes |
| Retaliation if documenting one's load | Confidentiality and backing | Community witnesses, protected record |
| Constant disqualification | Recognition | Peer validation, support circles |
| Fear of being honest about how one feels | Safe space of speech | Support groups, subsidized therapy |

### Principles of the bridge (non-negotiable)

1. **Explicit and granular consent** (`wants_support`, voluntary and revocable opt-in): the signal travels outward *only if* the person decides so. Never automatically.
2. **Never toward the household**: the opt-in is invisible to the cohabitant. The system never notifies, suggests or filters anything that reveals who answered what inside the household.
3. **Protected identity**: the match is made without exposing the household or the relationship — the victim claims care offers from their protection profile (`/protection`), not from their domicile.
4. **Offers before searches**: the community publishes *offers of support* (legal advice, accompaniment, resources) on the common wall; the protected person claims without publicly declaring any need. Sensitive need is never published; the abundance of the network is.

### Status

The private flag and **bridge v1** exist (Aug 2026): with opt-in active, `GET /support/offers` returns the community's care offers ordered by affinity with the SSI signals — without the answers ever traveling. Pending for the next wave: that the community publish its first care offers (legal advice, accompaniment, subsidized therapy) and test the complete circuit with human facilitation. Human validation protocol: the *Week of Truth* (`docs/guides/semana_de_la_verdad.md`).

## 16.5.13 Beyond Kinship: Roommates and Residential Complexes

Nothing in the architecture requires a "household" to be a family. The schema (`micromax_households` with invitation codes) defines **cohabitation units**: people who share a roof, expenses and sustaining work. That opens two immediate scales that canonical accounting (§16.5.3–16.5.4) makes possible for the first time:

### Shared flat (roommates)

The simplest case: three people share an apartment. DDC = cleaning, cooking, shopping, rent management. The Three Accounts work unchanged — and with canonical EHC they resolve the classic fight: *"I pay more rent"* vs *"I do more tasks"* stops being a duel of narratives and becomes arithmetic visible in hours of life sold and hours of life cared for. Recurring agreements can rise to lightweight MaxoContracts (§16.5.7) with the Cohort templates (shared cleaning, group meals — Ch. 17 §17.7).

### Residential complex (neighborhood scale)

A building or a complex is a **collective cohabitation unit**: common areas, administration, porter's lodge, gardens. The domestic branch scales to it with a bridge that already exists in the general system: **parties of any scale** (`maxo_parties`, Ch. 10) — a residential complex is literally a `coop-` or `society-` type party.

- **Neighborhood level**: the complex operates its own "household" where DDC records maintenance of common areas, administrative management and care of green areas — with the same `[T,V,R]` vector.
- **Cross-scale contracts**: services between the complex and providers (gardening, cleaning) as MaxoContracts with collective parties and N-of-M delegated quorum (Ch. 17).
- **The condition of possibility**: for a roommate and a complex to speak the language of the system, compatible units are required — exactly what this chapter implements. Without a vector or IVT sold, each scale would invent its own currency; with them, the invisible work of a building and that of a kitchen become legible in the same ledger.

### Principle of scale

> Canonical MicroMaxocracy applies to every cohabitation unit that shares sustenance: family core, shared flat, community house or residential complex. Kinship is not the entry criterion; cohabitation is.

## 16.5.14 The Extended Household: the Natural Kingdom as Cohabitant

Every human cohabitation unit dwells *inside* an ecosystem: the residential complex next to the wetland, the flat beneath the wooded area, the community house on the watershed. If cohabitation is sharing sustenance (§16.5.13), that relationship is bidirectional — and the Three Kingdoms (Ch. 10) cease to be a distant ontology and sit down at the household table:

### Bidirectional cohabitation

- **The human sustains the territory**: reforestation days, care of green areas, cleaning of the urban wetland. It is recorded as neighborhood DDC with vector `[T, V, R]` where **negative R = regenerative credit** (EVV-1.2 §4.3): returning more than is taken. Implemented (Aug 2026).
- **The territory sustains the human**: water, shade, air, climate regulation. Its time is **Absolute Time (AT)** — here the honest limit rules: *we respect the sovereignty of the Natural Kingdom over its own AT, independent of human progress and invulnerable in Maxocracy's axioms*. The UEP (Ch. 5 §5.5) is what translates between AT and IVT; we record the interaction, not the inner life of the ecosystem.

### Representation: ecosystem representatives already have a seat

The infrastructure exists: the `eco-` parties of MaxoContracts have a **Guardian Oracle** for the Natural Kingdom, aggregated consent by N-of-M delegated quorum and cross-scale contracts (Ch. 10/17). At the neighborhood scale this means something concrete: no agreement of the complex that affects its wetland or its wooded area is legitimate without the consensus of its `eco-` party — the guardian consents on behalf of those who do not sign with hands.

### Specific safeguards of the Natural Kingdom

1. **A Free Zone also for it**: part of the wetland's value is ineffable (Ch. 7 §7.9). Sensors measure health (water, coverage, indicator biodiversity); never "miracles". Measuring everything would be the technical form of ceasing to listen to it.
2. **The soil before the balance**: VDF-E — the minimums of the ecosystem's biological design (Ch. 10 §10.4) — is the pending ramification this chapter summons, following the precedent of SDV-S (Ch. 9.5): standard first, accounting afterward. A complex with accumulated regenerative credit but a wetland below its VDF-E is not in coherence: INV2-E will be its judge.
3. **Care ≠ aesthetic extraction**: a garden pruned for the photo is not care; what is recorded is what regenerates, not what adorns.

---

> **📖 Connections:** Ch. 5 §5.5 (UEP, AT↔IVT translation) · Ch. 7 §7.5 (fact/value) · Ch. 7 §7.9
> (Free Zone) · Ch. 8 §8.11 (Right to a Protected Record) · Ch. 10 (Three Kingdoms, eco-parties,
> VDF-E to be developed) · Ch. 13 §13.13 (forgiveness and presence) · Ch. 15 §15.6 (Free Zone of VFV) ·
> Ch. 17 §17.1/§17.7 (blocks, templates, parties of any scale) · Ch. 18 §4.3
> (negative R = regeneration).

# Security & Anti-Abuse Policy — RCDome

**Status:** Phase 0 + Phase 1 implemented (2026-12-11/12); **Phase 2 DEFERRED/PENDING (~mid-February 2027)**
**Date:** 2026-12-11
**Scope:** Authentication architecture, credential management, and anti-abuse controls for the RCDome Shiny app and GitHub repository.

---

## 1. Current architecture (as-is)

- **No user authentication.** Visitors explore the atlas anonymously: no registration, password, OAuth/OIDC, JWT, roles, or visitor-specific keys.
- **Server-side service credentials.** The R server authenticates to external providers using shared credentials:
  - DeepSeek — Digital Molecular RCD Board and Board Q&A
  - SendGrid — Contact form
- **Session model.** Shiny keeps separate reactive state per session. A session identifies an interaction, not a person.

## 2. Access policy by function

| Function | Policy |
|---|---|
| Atlas & downloads | Public |
| Board & Q&A (AI) | Public, with controlled service consumption |
| Contact form | Public, with submission controls |
| Credentials | Restricted to authorized administrators |

## 3. Credentials

### Runtime (Shiny app, read from `.Renviron`)

| Variable | Consumer |
|---|---|
| `DEEPSEEK_API_KEY` | Board, Q&A |
| `SENDGRID_API_KEY` | Contact form (Bearer header) |
| `SMTP_USER` | Contact form (sender address) |

### Pipeline (code-level templates, `.env.example`)

| Variable | Consumer |
|---|---|
| `NCBI_KEY` | NCBI gene channel |
| `DEEPSEEK_KEY` | extraction pipeline (distinct from runtime `DEEPSEEK_API_KEY`) |
| `ELICIT_API_KEY` | Elicit channel |
| `CONSENSUS_API_KEY` | Consensus channel |

### Notes

- **Bearer** = the provider-issued key itself, passed in an HTTPS `Authorization` header. No OAuth/token exchange.
- `.Renviron`, `.env`, and `email_creds.txt` are git-ignored. Templates (`.Renviron.example`, `.env.example`) are committed empty.
- Ownership, rotation, and revocation are the administrator's responsibility via the provider consoles.

## 4. Anti-abuse policy contract

### 4.1 Scope

- **Gated:** the paid `generate/send` action in exactly two modules: Digital Molecular RCD Board and Board Q&A.
- **Never gated:** all other modules, reading/browsing inside the AI modules, and the Contact form.

### 4.2 Bot signals (per session)

| # | Signal | Trigger | Confidence |
|---|---|---|---|
| S1 | Dwell time | submit < 3 s from ready (question > 50 chars) | soft |
| S2 | Burst | > 3 AI requests / 10 s | soft → strong |
| S3 | Concurrency | 2nd active request while one is running | strong |
| S4 | Content | empty or < 10 chars | gentle reject (not a bot block) |
| S5 | Honeypot | hidden field filled (invisible to humans) | definitive |
| S6 | Extreme burst | > 10 AI requests / 10 s | definitive |

### 4.3 Tiers, messages, cooldowns

| Tier | Trigger | Pop-up message | Reason shown | Reset |
|---|---|---|---|---|
| 0 | none | — | — | — |
| 1 | 1st soft signal (S1/S2) | "Please slow down — your AI request was not sent. RCDome's AI features are for normal human exploration." | unusual request rate | 30 s |
| 2 | 2nd soft signal in 10 min, or any strong/definitive signal (S3/S5/S6) | "Automated access detected — AI requests are temporarily disabled for this session. If you believe this is an error, contact quique@uenf.br and quote ref RCD-XXXXXXX. All other RCDome features remain available." | automated access detected | 60 min |
| 3 | Tier 2 fired but user keeps retrying, or uncertain mix | "Please complete this quick check to continue." + self-hosted "I'm not a robot" checkbox + tiny question | verification required | immediate on pass; back to Tier 2 on fail |

- The paid call is blocked **before** it fires — a denied request costs $0.
- The denial message never reveals which signal fired.

### 4.4 Persistent abuse

- 3× Tier 2 within 24 h → block extends to **24 h**.
- An anonymous fingerprint (IP + browser, hashed) is recorded in an abuse log; returning flagged fingerprints start at Tier 2.
- All events are logged anonymously for admin review.

### 4.5 Unblock workflow

1. Blocked person sees the session ref and emails `quique@uenf.br`.
2. Admin runs `unblock.sh <ref>` over SSH.
3. The session is cleared and the anonymous fingerprint is allowlisted (no re-block).

## 5. Budget & anonymous meter

- **Daily ceiling:** **$5/day** (initial), enforced only after the enforcement phase.
- **Meter (passive, deploy now):** logs timestamp, anonymous session ID, module, allowed/denied + tier, input/output tokens, estimated cost. Blocks nothing.
- **Not logged:** identity, email, raw IP, question content (length only).
- **Retention:** detailed logs ~30 days, then daily aggregates.
- **Tuning:** after 4 weeks post-publication (~mid-February), set real thresholds and budget from observed data.

## 6. Benchmark gate

| Scenario | MUST happen | MUST NOT happen |
|---|---|---|
| Bot attack | detected → blocked before any paid call | any DeepSeek call fires after detection |
| Anxious researcher | at most one "slow down" (30 s) | reach a 60-min block |
| Normal researcher | zero interruptions | any trigger |
| Block scope | all non-AI modules keep working | any non-AI module affected |
| Unblock | `unblock.sh <ref>` restores in < 1 min | re-block same fingerprint |
| Governance | Board outputs identical before/after | drift in evidence/rules/classification |

- Simulation: headless browser (Playwright) driving the real UI on a **staging** instance.
- Ground truth: the cost log proves bots spent $0.
- Targets: bot caught rate 100%; false positives 0 / 100 sessions; governance diff 0 bytes on a fixed regression set.

## 7. Backup (Step 0, before any code change)

- Full ZIP of `RCDome_distribution/` **including `.Renviron`** (matches the co-author distribution).
- Name: `RCDome_distribution_PRE_AUTH_FIXES_2026-12-11.zip`.
- GitHub tag: `pre-auth-fixes`.
- `RESTORE_POINT.md` records SHA-256 + commit hash.

## 8. Implementation timeline

| Phase | Content | When |
|---|---|---|
| 0 | docs/config: README credential fix, `.Renviron.example` (3 vars), variable docs, disclosure text, this SECURITY.md | ✅ done |
| 1 | resilience: error sanitization, passive meter | ✅ done |
| 2 | enforcement: signals, tiers, budget gate, unblock | ⏳ DEFERRED/PENDING (~mid-February 2027) |

## 9. Decision log

| # | Decision |
|---|---|
| Q1 | $5/day initial; tune after 4 weeks post-publication (~mid-February) |
| Q2 | 30 Board + 60 Q&A per hour, per session |
| Q3 | 30 s / 60 min / 24 h |
| Q4 | self-hosted "I'm not a robot" checkbox + tiny question |
| Q5 | stay anonymous |
| Q6 | session-ref + `unblock.sh` |
| Q7 | only the paid generate/send action is blocked |
| Q8 | full ZIP including `.Renviron` + GitHub tag |
| Q9 | Phase 0 + 1 + passive meter now; Phase 2 ~mid-February |
| Q10 | this SECURITY.md |

---

## Appendix — Assessment findings and resolution

| ID | Finding | Resolution |
|---|---|---|
| AUTH-01 | README lists `SMTP_PASS`; handler uses `SENDGRID_API_KEY` | Phase 0: fix README |
| AUTH-02 | app `.Renviron.example` missing the 3 runtime vars | Phase 0: add + propagate to GitHub `app/` |
| AUTH-03 | two DeepSeek variable names | Phase 0: document |
| AUTH-04 | monitor shared DeepSeek spend + aggregate limits | Phase 1 meter + Phase 2 enforcement |
| AUTH-05 | usage attribution | Q5: stay anonymous |
| AUTH-06 | credential owners, rotation, revocation | Phase 0: documented here (Section 3) |
| AUTH-07 | raw R exceptions shown to visitors | Phase 1: sanitize errors |
| AUTH-08 | disclose external inference | Phase 0: disclosure text |
| AUTH-09 | 3rd DeepSeek consumer (`mod_chat.R`) | **REMOVED** — unused standalone module deleted |
| AUTH-10 | Board/Chat missing `max_tokens`/`timeout` | **REJECTED** — reverted to original configuration (report completeness preserved) |

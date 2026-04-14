# WalletIQ — Smart Spend & Rewards Agent

## Overview
A hybrid optimization + LLM personal finance agent that combines credit card rewards intelligence with subscription management. The LLM handles language in/out; the math happens in Python. This mirrors how production ML systems are actually built at companies like Google, Meta, Uber, and Microsoft.

Positioned as "Rocket Money + Rewards Intelligence" — Rocket Money shows you data, WalletIQ reasons over it and tells you what to do.

## Background & Motivation
- Built by a Data Scientist at JPMC with production LLM deployment experience
- Products worked on: Wires, Zelle, PayChase, Credit Card Rewards
- Portfolio project targeting roles at Uber, Microsoft, Google, Meta
- Addresses real gap: average American leaves ~$175 in unclaimed card rewards annually

---

## Core Value Proposition

> "WalletIQ analyzes your transactions, cards, memberships, and subscriptions — then delivers a monthly actionable report telling you exactly where you left money on the table and what to change."

No user questions needed. The system is **proactive, not reactive** — it watches your spending and tells you what to do, like a personal finance advisor that runs on autopilot.

The real complexity: combinatorial interplay between ALL financial products over time — not just single-purchase optimization.

### Example of Real Complexity
> "Should I keep my Costco membership ($65/yr)? You spend $400/mo there, your Costco Visa gives 4% on gas ($180/yr), but Chase Freedom Flex has 5% rotating gas quarters. If you dropped Costco and shifted groceries to Walmart with Amex Blue Cash (6% groceries), you'd net +$220/yr. But you'd lose Costco Travel, which saved you $340 on your last trip..."

That's multi-variable optimization with constraints — not just a prompt.

---

## What It Optimizes Across

| Layer | Examples |
|---|---|
| Credit cards | Chase Sapphire, Freedom, Ink — category multipliers |
| Card offers | Chase Offers — merchant-specific cashback, limited time |
| Memberships | Costco, United MileagePlus Explorer |
| Subscriptions | Apple TV, Netflix, Hulu |
| Loyalty programs | United miles, hotel points |
| Spend history | Categorized transactions for personalization |

---

## Modules

### Module 1 — Wallet Optimizer
- Per-purchase: which card maximizes return
- Active offer detection per merchant
- Membership benefit surfacing (e.g., free checked bag on United)
- Shopping portal routing (e.g., Chase Travel portal for +5x points)

### Module 2 — Subscription & Budget Intelligence (Rocket Money layer)
- Per-month: is this subscription worth it given actual usage
- Per-year: should you keep/cancel this membership (ROI calculation)
- Redundancy detection across subscriptions
- LLM-generated plain-English insights

---

## Architecture

### How It Works (Proactive Monthly Report)

```
   Data Layer (auto-ingested, no user questions)
   ├── Cards DB (rewards rates, annual fees, perks)
   ├── Offers DB (time-limited merchant cashback)
   ├── Memberships DB (Costco, United, etc.)
   ├── Subscriptions DB (what you pay monthly)
   └── Spend History (this month's transactions)
        │
        ▼
   Optimization Engine (deterministic Python — NOT the LLM)
   ├── Card Audit: "You used CSP for groceries 8 times — Amex BCP would have earned 5x more"
   ├── Offer Alerts: "You have an unactivated 10% Costco.com offer expiring in 30 days"
   ├── Membership ROI: "Costco membership ROI = +$915/yr — keep it"
   ├── Subscription Audit: "Hulu: 3 hrs/mo usage = $6/hr — consider canceling (saves $216/yr)"
   └── Missed Rewards: "You left $47.30 on the table this month"
        │
        ▼
   LLM: Generate Monthly Report (plain-English, personalized)
        │
        ▼
   Monthly Report (actionable recommendations + dollar impact)
```

### Key Design Decisions
1. **Proactive, not reactive** — no user questions needed. The system analyzes transactions and generates recommendations automatically.
2. **LLM only generates the report** — it doesn't parse queries or make decisions. The optimizer produces structured findings, the LLM turns them into a clear, personalized monthly report.
3. **Deterministic optimization** — the math is Python, not LLM. Testable, reproducible, correct.

### Stack
- Claude API (tool use / function calling)
- Python backend (optimization engine)
- Streamlit frontend (demo UI)
- Mock JSON data (no real bank API needed for portfolio)

---

## vs. Rocket Money

| Feature | Rocket Money | WalletIQ |
|---|---|---|
| Subscription tracking | Yes | Yes |
| Duplicate detection | Yes | Yes |
| Spend categorization | Yes | Partial |
| Auto-discover subscriptions | Yes | Manual input (for now) |
| Bill negotiation | Yes | No |
| **Rewards optimization** | No | **Yes** |
| **Membership ROI analysis** | No | **Yes** |
| **Cross-product optimization** | No | **Yes** |
| **Actionable LLM reasoning** | No | **Yes** |

---

## Technical Depth (What Makes This Impressive)

| Layer | What It Proves |
|---|---|
| Classical optimization (card-purchase matching) | ML fundamentals, not just API calls |
| LLM reasoning (cross-product insights) | Deploy LLMs where they add value |
| Evaluation framework | Production ML engineer thinking |
| Data modeling (schemas) | Systems thinking, not just notebooks |
| Personalization (spend patterns) | Product sense |

Senior signal: being able to explain **why you chose NOT to use the LLM** for certain parts.

---

## Business Impact (for interviews)
- Reduces unredeemed rewards (avg $175/year per user)
- Reduces subscription waste
- Demonstrates: hybrid optimization + LLM, agentic workflows, structured output, production thinking
- Relevant at: Uber (expense optimization), Google (Google Pay), Meta (WhatsApp Pay), Microsoft (Copilot for finance)

---

## JPMC Domain Tie-ins
- **Credit Card Rewards** → Module 1 core
- **Zelle** → Could extend to P2P payment routing
- **Wires** → Compliance/risk reasoning layer inspiration
- **PayChase** → Payment optimization framing

---

## Build Steps (Step-by-Step Learning Plan)

| Step | What You Build | What You Learn |
|---|---|---|
| 1 | Project setup + data schemas | Python project structure, JSON schema design |
| 2 | Optimization engine (pure Python, no LLM) | Constraint optimization, unit testing |
| 3 | Claude API — generate monthly report from optimizer output | Structured prompting, LLM as a writing layer |
| 4 | Monthly report pipeline — end-to-end batch run | Pipeline orchestration, data flow |
| 5 | Subscription intelligence module | ROI calculations, usage-based scoring |
| 6 | Evaluation framework | How to measure recommendation quality |
| 7 | Streamlit demo UI | Full-stack demo skills |
| 8 | Portfolio write-up | Storytelling for interviews |

---

## Status
- **Current step:** Not started — Step 1 next
- **Last updated:** 2026-03-08

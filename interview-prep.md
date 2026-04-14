# WalletIQ — Interview Prep: Technical Deep Dive Q&A

> This document grows with the project. Each step adds new questions.
> Use this to prepare for system design, ML, and behavioral rounds.

---

## Step 1: Project Setup & Data Schemas

### Architecture & Design Decisions

**Q: Walk me through the high-level architecture of WalletIQ.**
> A: WalletIQ is a proactive, batch-driven system — not a chatbot. Every month, it ingests the user's transaction history along with their cards, memberships, and subscriptions. A deterministic Python optimization engine analyzes this data — finding missed rewards, flagging underused subscriptions, calculating membership ROI, and surfacing unactivated offers. The optimizer produces structured findings (Python dicts with dollar amounts). Then, the LLM takes those findings and generates a clear, personalized monthly report in plain English. The user never asks a question — the system tells them what to change and how much they'll save. The key design decision: the LLM is a writing layer, not a decision-making layer.

**Q: Why not just feed all the data to the LLM and let it generate recommendations directly?**
> A: Three reasons:
> 1. **Correctness** — LLMs hallucinate math. "Which card maximizes return on $400 of groceries" requires multiplying rates across 3 cards and comparing — the LLM might get the arithmetic wrong. Deterministic Python gets it right every time.
> 2. **Testability** — I can write unit tests for the optimizer with exact expected outputs. You can't reliably unit test LLM reasoning — the same prompt might give different answers.
> 3. **Cost** — The optimizer runs the full monthly analysis in milliseconds for free. An LLM call to reason over 100+ transactions would cost ~$0.10+ per run and take seconds. Multiply by millions of users, that's the difference between viable and not.
> The LLM's only job is turning structured findings into a readable report — that's what it's genuinely best at.

**Q: Why is the system proactive (monthly reports) instead of reactive (user asks questions)?**
> A: Two reasons:
> 1. **Users don't know what to ask.** Most people don't think "which card should I use at Costco?" — they just swipe whatever's in their hand. A proactive system catches the money they're already leaving on the table without requiring them to change behavior mid-purchase.
> 2. **Batch analysis is more powerful.** When you analyze a full month of transactions together, you can spot patterns: "You used your CSP for groceries 8 times this month — switching to Amex BCP would have earned $47 more." You can't do that analysis on a single purchase.
> This is also how Rocket Money works — it doesn't wait for you to ask "do I have too many subscriptions?" It tells you.

**Q: Why Pydantic for data schemas instead of plain dictionaries?**
> A: Pydantic gives me three things for free:
> 1. **Validation** — If someone adds a card with `annual_fee: "free"` instead of `0.0`, it fails immediately with a clear error, not silently downstream in the optimizer.
> 2. **Type safety** — My IDE and linters catch bugs before runtime. The optimizer can trust that `card.reward_rates` is always a `list[RewardRate]`, never `None` or a string.
> 3. **Serialization** — I can go from JSON → Python objects → JSON cleanly, which matters when passing data to the Claude API as tool results.

**Q: How did you decide on your SpendCategory enum? What if a merchant doesn't fit?**
> A: The categories are based on how credit card issuers actually classify spend — travel, dining, groceries, gas, etc. These map directly to how reward multipliers work. For edge cases (e.g., Costco sells gas AND groceries), the transaction-level categorization handles it — each transaction has one category, even if the merchant spans multiple. In a production system, you'd use MCC codes (Merchant Category Codes) which is what Visa/Mastercard actually use.

### Data Modeling

**Q: Your mock data has 3 cards, 2 offers, 15 transactions. How would this scale to a real user with 10 cards and years of history?**
> A: The schema scales fine — it's just more JSON objects. The real scaling question is in the optimizer (Step 2). For card selection, it's O(cards × categories) per purchase — even with 10 cards, that's trivial. For spend analysis, I'd aggregate transactions by month/category rather than scanning every individual transaction. In production, you'd back this with a database instead of JSON files, but the Pydantic schemas stay the same — they're the contract between the data layer and the optimizer.

**Q: Why separate JSON files per card vs. one big file with all cards?**
> A: Separation of concerns. Each card is independently addable/removable. When a user gets a new card, you add one file — you don't edit a monolithic file and risk breaking other cards. It also makes version control cleaner (one diff per card change). The loader abstracts this away — downstream code just sees `list[CreditCard]`.

**Q: How would you handle real-time data like rotating card offers that expire?**
> A: The `CardOffer` schema has `start_date` and `end_date` fields. The optimizer will filter to only active offers at query time. In production, you'd have a background job that scrapes or ingests offer feeds and updates the data store. The schema already supports this — `activated: bool` tracks whether the user has opted into the offer, which matters because unactivated offers don't earn rewards.

### Product Thinking

**Q: Who is the target user for WalletIQ?**
> A: Someone with 2-5 credit cards, a few memberships, and multiple streaming subscriptions — basically any middle-class American who's leaving money on the table because the optimization across all their financial products is too complex to do manually. The sweet spot is someone who knows they should be optimizing but doesn't have the time or expertise to figure out which card to use at which merchant, whether their Costco membership ROI is positive, or if they're paying for overlapping streaming services.

**Q: How is this different from NerdWallet or MaxRewards?**
> A: NerdWallet recommends which card to GET — it's pre-purchase. MaxRewards auto-activates offers but doesn't reason across your full financial picture. WalletIQ is post-wallet: given what you ALREADY have (cards, memberships, subscriptions), it optimizes your actual spending decisions. The key differentiator is cross-product reasoning — "should you keep Costco membership" depends on your cards, your gas spending, your grocery alternatives, and your travel patterns. No existing tool connects all of those.

**Q: How would you measure success of this product?**
> A: Three metrics:
> 1. **Rewards captured rate** — What % of maximum possible rewards does the user actually earn? (Before vs. after WalletIQ)
> 2. **Subscription waste reduction** — Dollar savings from canceling redundant or underused subscriptions
> 3. **Membership ROI accuracy** — Does the agent correctly identify memberships that aren't worth keeping?
> For the portfolio version, I built an evaluation framework (Step 6) that measures recommendation accuracy against known-correct answers.

### JPMC Domain Connection

**Q: How does your experience with credit card rewards at JPMC inform this project?**
> A: At JPMC I worked on the production systems behind credit card rewards — the infrastructure that calculates and issues points. That gave me insight into how reward categories actually work (MCC codes, category mappings, bonus structures), how offers are structured (activation required, spend thresholds, caps), and the scale challenges (millions of transactions per day need reward calculations). WalletIQ flips the perspective — instead of issuing rewards from the bank side, I'm optimizing them from the consumer side. But the domain knowledge is the same.

**Q: Can you relate a production challenge from Wires or Zelle to something in this project?**
> A: Wire transfers have a similar pattern to WalletIQ's offer matching — you need to validate multiple constraints simultaneously (SWIFT code valid? Beneficiary country supported? Amount within limits? Compliance rules satisfied?). In WalletIQ, the optimizer does the same thing: for a given purchase, it checks card eligibility, category matching, offer availability, offer expiry, spend caps, and membership benefits — all in one pass. The pattern of "evaluate multiple constraints, return the best valid option" is the same.

---

## Step 2: Optimization Engine
> *Questions will be added after this step is built.*

---

## Step 3: Claude API Integration
> *Questions will be added after this step is built.*

---

## Step 4: End-to-End Wiring
> *Questions will be added after this step is built.*

---

## Step 5: Subscription Intelligence Module
> *Questions will be added after this step is built.*

---

## Step 6: Evaluation Framework
> *Questions will be added after this step is built.*

---

## Step 7: Streamlit Demo UI
> *Questions will be added after this step is built.*

---

## Step 8: Portfolio Write-Up & Storytelling
> *Questions will be added after this step is built.*

---

## Behavioral / STAR Format Questions

**Q: Tell me about a project where you had to make a build-vs-buy decision.**
> A: *(Tailor with your real JPMC experience, but the WalletIQ framing is:)* For WalletIQ, I could have used LangChain or a pre-built agent framework. I chose to build the orchestration myself because the core value is in the deterministic optimizer, not the LLM glue. Using a framework would have added complexity without solving the hard problem. I used the Claude API directly with tool calling — simple, debuggable, and I understand every line.

**Q: Describe a time you optimized a system for performance or cost.**
> A: In WalletIQ, I made a deliberate architecture decision to keep the LLM out of the optimization loop. The full monthly analysis — card matching, subscription scoring, membership ROI — runs in pure Python in milliseconds. The LLM is only called once per monthly run to generate the report. This means the system costs ~$0.01 per user per month instead of ~$0.50+ if the LLM did the analysis. At scale with millions of users, that's a 50x cost reduction — the difference between a viable product and an unsustainable one.

**Q: How do you handle ambiguity in requirements?**
> A: *(Use the evolution of WalletIQ as the example — started as a rewards recommender, user pushed it toward Rocket Money-style features, I re-architected to support both as modules without over-engineering.)*

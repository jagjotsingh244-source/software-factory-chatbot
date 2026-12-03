"""Build the portfolio explainer page from the PRD, the six architecture spines
and the plain-language notes.

    uv run --with markdown python _bmad-output/planning-artifacts/architecture/portfolio/build_explainer.py

Writes two files next to this script:
  factory-explainer.html        for publishing as an artifact (the viewer renders mermaid itself)
  factory-explainer.local.html  for opening in a browser or the repo (loads mermaid from a CDN)

Plain-language content (summaries, tables, diagrams) is written here on purpose,
so anyone can read the page. Technical rule text is pulled straight from the
spines into the "engineer's detail" fold-outs, so it can never drift.
"""
import html
import re
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
ARCH = HERE.parent
PLAN = ARCH.parent
PRD = (PLAN / "prds/prd-dark-factory-chatbot-2026-11-29/prd.md").read_text()
NOTES = (ARCH / "explainer-notes.md").read_text()
SPINE_FILES = {
    "whole": "architecture-dark-factory-chatbot-2026-11-30",
    "frontdoor": "stage-front-door-2026-12-03",
    "build": "stage-build-2026-11-30",
    "exam": "stage-testgen-gate-2026-11-30",
    "optimize": "stage-optimize-2026-11-30",
    "ship": "stage-ship-2026-12-03",
}
SPINE = {k: (ARCH / v / "ARCHITECTURE-SPINE.md").read_text() for k, v in SPINE_FILES.items()}


# ---------------------------------------------------------------- markdown helpers
def md(text):
    """Markdown to HTML. Notes and spines indent nested lists by 2 spaces;
    Python-Markdown needs 4, and needs tables at column 0."""
    lines, out = text.split("\n"), []
    for line in lines:
        stripped = line.lstrip(" ")
        indent = len(line) - len(stripped)
        if stripped.startswith("|"):
            if out and out[-1].strip() and not out[-1].lstrip().startswith("|"):
                out.append("")
            out.append(stripped)
            continue
        if out and out[-1].lstrip().startswith("|") and stripped:
            out.append("")
        line = " " * (indent * 2) + stripped
        if re.match(r"^\s*(?:[-*]|\d+\.) ", line) and out and out[-1].strip() \
                and not re.match(r"^\s*(?:[-*]|\d+\.) ", out[-1]) and not out[-1].lstrip().startswith("|") \
                and (len(out[-1]) - len(out[-1].lstrip(" "))) >= (len(line) - len(line.lstrip(" "))):
            out.append("")
        out.append(line)
    return markdown.markdown("\n".join(out), extensions=["tables", "sane_lists"])


def esc(s):
    return html.escape(s, quote=True)


def note(prefix):
    for title, body in re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", NOTES, flags=re.S | re.M):
        if title.startswith(prefix):
            return body.strip()
    raise KeyError(prefix)


# ---------------------------------------------------------------- rules from spines
RULE_RE = re.compile(r"^### ((?:AD|FD|BD|TG|OP|SH)-\d+) — (.+?)$\n(.*?)(?=^### |^## |\Z)", re.S | re.M)


def rules(key):
    found = []
    for m in RULE_RE.finditer(SPINE[key]):
        rid, title, body = m.group(1), m.group(2).replace("[ADOPTED]", "").strip(), m.group(3)
        body = re.sub(r"```mermaid.*?```", "", body, flags=re.S)
        prevents = re.search(r"\*\*Prevents:\*\* (.+)", body)
        rule_part = body.split("- **Rule:**", 1)[1] if "- **Rule:**" in body else ""
        rule_lines = rule_part.split("\n")
        first = rule_lines[0].strip()
        rest = "\n".join(l[2:] if l.startswith("  ") else l for l in rule_lines[1:])
        found.append((rid, title, prevents.group(1).strip() if prevents else "", (first + "\n" + rest).strip()))
    return found


PLAIN = {
    "AD-1": "Every bot goes through the same 11 stages in the same order, and a stage hands over only when its own checks pass.",
    "AD-2": "Each stage writes only its own folder. If anything earlier changes, every later stage runs again.",
    "AD-3": "One program tracks progress and every paid job, so a crash never leaves a forgotten job running. It also saves the project as a git commit at the end of every stage.",
    "AD-4": "Each stage measures itself, finds the cause of any shortfall and tries the next fix on its list. If the list runs out, it stops and asks.",
    "AD-5": "The lists of fixes are written and tested by the maintainer and frozen per release. The agent can only pick the next one and change a few allowed files.",
    "AD-6": "The bot is tuned only on practice questions. From the exam it learns nothing except pass or fail and a score per category.",
    "AD-7": "The exam lives in a separate exam vault, a second Modal workspace only the builder controls. The agent holds just a doorbell key that gets back scores, never questions.",
    "AD-8": "Each bot ships as one model file, and the exact file that passed the exam is the one that runs.",
    "AD-9": "One shared package defines the prompt format, the scoring and the safety helpers, so training, testing and the live bot can't drift apart.",
    "AD-10": "The bot's core reaches the outside world only through fixed plugs, so the same bot runs on a laptop and online. Every answer is checked in full before it appears, so nothing shown is ever taken back.",
    "AD-11": "Each bot's knowledge lives in one library file with a label saying exactly how it was built. The bot refuses a library that doesn't match.",
    "AD-12": "The bot never decides whose data to look up. The verified session does. The email and code go straight to a checker, never through the model.",
    "AD-13": "Chat transcripts stay where the bot runs, personal details are removed first, and secrets never enter files or GitHub.",
    "AD-14": "Message limits are checked before any model work starts, so they can't be bypassed. Clearing cookies doesn't reset them, and the daily cap is what the hosting money can pay for.",
    "AD-15": "All paid GPU work goes through one plug. v1 fits Modal and Google Cloud, and any other provider can be added once it passes a checklist of seven abilities. Costs are shown before any spending.",
    "AD-16": "Every stage is committed on the computer. The builder chooses to push once at the end (recommended), after every stage, or never. Pushes use a key that works for one repo only and is removed at the end.",
    "AD-17": "Training data is split by business so test answers never leak into training. Real businesses join only with permission. The fine-tuned model faces the plain base model once, head to head, to prove it was worth training.",
    "AD-18": "Training tools and serving tools live in separate environments so their versions can't clash.",
    "AD-19": "The shared model is published with a version label. When it changes, the affected bots are rebuilt.",
    "AD-20": "Every stage records its facts for the report card, and every choice the builder makes is written down.",
    "AD-21": "Small per-bot rules run in a sealed box with no internet, and the exam vault checks them for copied exam answers.",
    "AD-22": "The fixed 0000 demo code works only for clearly labelled demo bots on fingerprinted test data.",
    "AD-23": "Conversations, limits and the hosting meter are saved in permanent storage that only one place writes to.",
    "AD-24": "The kit never talks to the builder directly. The coding agent asks every question, as a multiple-choice question where possible, in the same plain words every time.",
    "AD-25": "Each stage runs in a fresh, small agent session, which saves tokens and keeps exam questions from leaking.",
    "AD-28": "Every experiment and every technique choice is recorded and published in the factory's README, with the losers and failures shown too.",
    "AD-26": "The free credit is split up front: up to $10 for building, the hosting share kept aside, and $5 spare. Modal's credit renews monthly. Google Cloud's is one-time, so the bot pauses when it runs out.",
    "FD-1": "One pasted line installs the kit. Any extra approval the coding agent needs is stated, and download sizes are shown first.",
    "FD-2": "A health check runs at install, where the builder also sets up the exam vault and git is checked, and again once the builder has chosen laptop, online or both.",
    "FD-3": "Every answer is saved as it's given, so the interview can pause and resume without losing anything.",
    "FD-4": "The interview follows a tested playbook that talks like a forward-deployed engineer: stories and examples first, no jargon.",
    "FD-5": "The interview settles who takes over from the bot, when, during which hours, and what the bot may promise.",
    "FD-6": "When the interview ends, exam-side questions are sent to the exam vault and deleted from the laptop, and the work continues in a fresh session.",
    "FD-7": "Web pages and documents are read only by the kit's code. Secrets are removed and hidden instructions are checked for before any AI sees the text.",
    "FD-8": "Several document readers compete on each file, and the winning reading is saved so every computer gets the same result.",
    "FD-9": "Missing information can be added, or accepted for at most 30% of customer questions. Contradictions between documents must be fixed. A small site is spotted here, early, and the builder chooses small-site mode or more content.",
    "FD-10": "Order bots connect only to a Shopify test store, read-only, and never to real customer data.",
    "BD-1": "Secrets and personal details are removed before anything is sent to the GPU or seen by a model.",
    "BD-2": "The library's fingerprint covers only the cleaned pages, so trying a new cutting method never changes it.",
    "BD-3": "The practice quiz is stored separately, reused across library versions, and never overlaps the exam.",
    "BD-4": "Pages are sorted by type using fixed rules, and cut into pieces of at most 512 tokens.",
    "BD-5": "Search must meet set pass marks, and each kind of failure has an ordered list of fixes to try.",
    "BD-6": "Pieces that look like hidden instructions are set aside, and the same checker screens customer messages.",
    "BD-7": "A question-only bot is built without any order-reading parts. An order bot can't finish without customer verification.",
    "BD-8": "Secret and personal-data scans run automatically, and Build never interrupts the builder when things go well.",
    "BD-9": "The library carries a full description of how it was built, and the live bot checks it before answering.",
    "BD-10": "Every build tries several cutting and search methods on the bot's own quiz and keeps the best.",
    "BD-11": "Quiz questions match each page type and real customer styles. Builder questions are split between the quiz and the exam.",
    "BD-12": "If search stays weak, the builder hears why and can fix it, or proceed with a warning for quality problems only.",
    "TG-1": "Each exam question records the right behavior, the key facts and the exact sentence to cite. The factory's standard questions are freshly reworded for every bot, so a published exam never gives away the next one.",
    "TG-2": "The exam and the practice sets are written the same way, then checked for wrong answers, near-copies and fairness before sealing.",
    "TG-3": "There are three practice sets: a working set the agent sees, plus a check set and a rehearsal set it sees only as scores. In small-site mode they are smaller, but the exam never is.",
    "TG-4": "Every expected customer question is checked against the documents, and the builder decides what to do about the gaps.",
    "TG-5": "Exam-side questions go to the exam vault at the end of the interview and never reach the tuning session.",
    "TG-6": "Before the exam runs, everything is checked against its recorded fingerprint, and training examples and rules are scanned for copied exam questions. A re-run with nothing changed is refused.",
    "TG-7": "Every version is examined on a GPU inside the exam vault, with its internet cut off, and a quick check on the laptop confirms it gives the same answers.",
    "TG-8": "Answers are marked by code from the bot's structured reply, and the exam must fail four deliberately bad test bots.",
    "TG-9": "At least 90% of practice businesses must pass the exam first time before a factory release.",
    "TG-10": "A failed bot gets up to 3 more tries after tuning, each with a fresh mock exam, then can only fix its data or stop. There's no shipping anyway.",
    "TG-11": "Credit for writing and running the exam is set aside before any of it starts.",
    "TG-12": "The agent and the factory's code can't open the exam vault. The builder still can, and the README says so openly.",
    "OP-1": "Every wrong practice answer is sorted into one of seven causes.",
    "OP-2": "Fixes are tried from cheapest to most expensive, and kept only if they help beyond chance without hurting anything.",
    "OP-3": "Per-bot rules can route, block or hand off, but can never contain answer text.",
    "OP-4": "The builder chooses how many \"which reply is better?\" pairs to judge. Judging all of them gives the best quality.",
    "OP-5": "Three training recipes compete, and the cheapest one always runs.",
    "OP-6": "The extra training is kept only if it adds at least 2 points in the real 8-bit file and makes nothing worse.",
    "OP-7": "The final file sits a mock exam on held-back questions, run exactly like the real exam. After a failed real exam, a brand-new mock is written.",
    "OP-8": "If the mock exam can't be passed, the builder can fix things, sit the exam anyway (quality problems only), or exit.",
    "OP-9": "If the shared model changes part-way through, the bot's tuning starts again on the new version.",
    "OP-10": "Before each release, the lab proves that training, merging and 8-bit conversion work on this model.",
    "SH-1": "The builder controls the website's look, but the chat window always shows the Demo label, the sources and the notices. Suggested questions never come from the exam.",
    "SH-2": "The laptop bundle ships only after its own check passes, and the store key is kept outside it.",
    "SH-3": "The bot goes live in a fixed order, a front desk guards the hosting money, and any failure undoes everything. Opening the page never wakes the GPU; typing does.",
    "SH-4": "Only a version that passed the exam, plus the laptop check where relevant, can be deployed.",
    "SH-5": "The report card is built from one saved set of facts. It opens with a one-line verdict and three numbers, then every detail, failures included.",
    "SH-6": "The bot's GitHub page lists every exam question and its result, failures included.",
    "SH-7": "Every commit and every push is scanned for secrets, including the full history, and goes to a private repo.",
    "SH-8": "Each person who may read transcripts gets their own key, which can be cancelled. Chats passed to the team are pinned at the top.",
    "SH-9": "At the end, access is cleaned up and the builder gets one message with everything they need.",
}


def rules_block(key, label):
    items = []
    for rid, title, prevents, rule in rules(key):
        plain = PLAIN.get(rid, prevents)
        items.append(
            f'<li><details class="rule"><summary><span class="rid">{esc(rid)}</span>'
            f'<span class="plain">{esc(plain)}</span></summary>'
            f'<div class="tech"><p class="tech-title">{esc(title)}</p>'
            f'{f"<p><strong>Stops:</strong> {esc(prevents)}</p>" if prevents else ""}'
            f'{md(rule)}</div></details></li>')
    n = len(items)
    return (f'<details class="engineer"><summary><span>{esc(label)}</span><span class="count">{n} rules</span></summary>'
            f'<p class="hint">Each line is the rule in plain words. Open a line for the exact technical wording from the architecture spine.</p>'
            f'<ol class="rule-list">{"".join(items)}</ol></details>'), n


# ---------------------------------------------------------------- diagrams (plain labels)
DIAGRAMS = {
    "stages": ("The 11 stages every bot goes through", """flowchart TD
  I([Builder pastes one line into their coding agent]) --> S1
  subgraph FD[Front door]
    S1[1 Setup and health check] --> S2[2 Interview about the business] --> S3[3 Gather documents and data]
  end
  subgraph QL[Quality]
    S4[4 Build the searchable library] --> S5[5 Write the sealed exam] --> S6[6 Optimize and rehearse] --> S7{7 Final exam}
  end
  subgraph SH[Ship]
    S8[8 Website] --> S9[9 Deploy] --> S10[10 Report card] --> S11[11 GitHub]
  end
  S3 --> S4
  S7 -->|passes| S8
  S7 -->|fails: up to 3 retries| S6
  S7 -->|fails again| X([Builder fixes the data or scope, or stops])"""),
    "parts": ("The four parts of the system", """flowchart TD
  LAB[Lab: the maintainer trains the shared model and tests the fix lists] -->|publishes the model| KIT[Kit: the 11-stage pipeline the coding agent runs]
  KIT -->|produces| BOT[Bot: the chatbot that ships]
  LAB --> C[Contract: shared rules for prompts, scoring and safety]
  KIT --> C
  BOT --> C"""),
    "loop": ("How every stage checks and fixes itself", """flowchart TD
  R[Run the stage] --> M{Good enough?}
  M -->|yes| N[Hand over to the next stage]
  M -->|no| D[Find the cause]
  D --> O{Can this stage fix it?}
  O -->|yes| T{Any fix left on the frozen list?}
  T -->|yes| A[Try the next fix] --> R
  T -->|no| S[Stop and explain to the builder]
  O -->|no, it started earlier| S
  S --> F[Fix: add data or change scope]
  S --> P[Proceed with a warning: quality problems only]"""),
    "bot": ("Inside a finished bot", """flowchart TD
  Q([Customer question]) --> CORE[Bot core: answer with sources, say I don't know, or hand off]
  CORE --- M[8-bit model file]
  CORE --- L[Library search]
  CORE --- O[Order lookup, read-only]
  CORE --- V[Email code check]
  CORE --- T[Transcripts, 30 days]
  CORE --- H[Human hand-off]"""),
    "where": ("Where everything runs", """flowchart TB
  subgraph PC[Builder's computer]
    AG[Coding agent] --> KIT[Kit]
  end
  subgraph MODAL[Modal: rented GPUs]
    JOBS[Training, exam and rehearsal jobs]
    VAULT[(Sealed exam)]
    DESK[Front desk: checks limits and hosting money] --> GPU[Bot on a small GPU, sleeps when idle]
    DESK --> STORE[(Saved chats, limits and library)]
  end
  subgraph LAPTOP[Laptop version: Docker]
    LSITE[Website] --> LBOT[Bot] --> LBRAIN[Same 8-bit model file]
  end
  WEB[Website on Vercel] --> DESK
  KIT -->|jobs; only fingerprints come back from the exam| JOBS
  JOBS --- VAULT
  KIT -->|ship| LAPTOP
  KIT -->|ship| DESK"""),
    "frontdoor": ("Front door, step by step", """flowchart TD
  A[Paste one line: kit and agent pack install] --> B[Model downloads in the background]
  A --> C[Health check 1: GPU account and this computer]
  C --> D[Interview like a forward-deployed engineer]
  D --> E{Builder confirms the plain summary?}
  E -->|no| D
  E -->|yes| F[Questions sorted; exam questions locked away; fresh session]
  F --> G[Health check 2: credit and hardware for the chosen versions]
  G --> H[Gather: remove secrets, label, read, screen for hidden instructions]
  H --> I[Order bots: read-only connection to a test store]
  I --> J{Contradictions or gaps?}
  J -->|contradiction| K[Builder picks the right source]
  K --> J
  J -->|gap| L[Add data, or accept it: at most 30%]
  L --> J
  J -->|all clear| M([On to Build])"""),
    "build": ("Build, step by step", """flowchart TD
  A[Gathered pages and files] --> B[Clean, then remove secrets and personal details]
  B --> C[Sort pages: FAQ, product, policy, table, other]
  C --> D[Set aside pieces that look like hidden instructions]
  D --> E[GPU job: labels for each piece and a practice quiz]
  E --> F[Tournament: cutting methods against search methods]
  F --> G{Best finalist passes every check?}
  G -->|no| H[Next fix on the list] --> F
  H -->|list used up| S([Stop and ask the builder])
  G -->|yes| Q[Check every expected customer question against the documents]
  Q --> R[Add safety parts for this bot type, final scan]
  R --> M([Library saved with its fingerprint])"""),
    "exam": ("Writing and sitting the exam", """flowchart TD
  W[Exam vault writes the exam and three practice sets] --> C{Pass the exam's own checks?}
  C -->|no| W
  C -->|yes| X[(Exam stays in the vault: a separate workspace the agent can't open)]
  C -->|yes| P[Working practice set goes to the bot's folder, the others stay in the vault as scores only]
  P --> O[Optimize and rehearse]
  O --> G[Pre-checks: fingerprints, allowed changes, minimum questions]
  G --> SCAN[Vault scans training examples and rules for copied exam questions]
  SCAN --> RUN[Every exam question asked 3 times on the vault's GPU, internet cut off]
  X --> RUN
  RUN --> MK[Marked by code]
  MK --> TG{Exam score far above rehearsal score?}
  TG -->|yes: too good to be true| NEW[Retire exam, write a fresh one, run once more] --> RUN
  TG -->|no| Q{Every pass mark met?}
  Q -->|yes| SHIP([Ship])
  Q -->|no| BACK[Back to optimize with category scores only, at most 3 more tries]
  BACK --> O"""),
    "optimize": ("Optimize, step by step", """flowchart TD
  A[Bot answers the working set] --> B[Sort each mistake into one of 7 causes]
  B --> C[1 Search settings] --> D[2 Prompt wording in allowed slots] --> E[3 Small per-bot rules]
  E --> F[4 Training tournament: 3 recipes]
  F --> G{Training adds 2+ points and hurts nothing?}
  G -->|yes| H[Merge it into the 8-bit file]
  G -->|no| H2[Keep the shared model's 8-bit file]
  H --> R[Mock exam on the rehearsal set]
  H2 --> R
  R -->|passes| GATE([On to the final exam])
  R -->|fails, fewer than 3 tries| C
  R -->|fails 3 times| S([Builder: fix, sit the exam anyway, or exit])"""),
    "ship": ("Ship, step by step", """flowchart TD
  A[Version that passed the exam] --> B{Online version passed?}
  B -->|yes| W[Website: pick a style, preview, approve, set limits]
  W --> M[Deploy the bot and front desk to Modal]
  M --> V[Deploy the website to Vercel]
  V --> T{One real test question works?}
  T -->|no| U[Undo everything and confirm nothing is left running]
  T -->|yes| R
  B -->|laptop version passed its check| L[Build the Docker bundle and scan it] --> R
  R[Report card and README from one saved set of facts] --> G{Builder chose a push?}
  G -->|yes| P[Scan the full history, push the last commits to a private repo]
  G -->|no| E
  P --> E([Clean finish: keys removed, one summary message])"""),
}


def diagram(key):
    caption, src = DIAGRAMS[key]
    return (f'<figure class="diagram"><figcaption>{esc(caption)}</figcaption>'
            f'<div class="diagram-scroll"><pre class="mermaid">{esc(src)}</pre></div></figure>')


# ---------------------------------------------------------------- plain tables
def table(head, rows, cls=""):
    th = "".join(f"<th>{esc(h)}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="table-wrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


T_FRONTDOOR = table(["What must be true before Build starts", "How it's decided"], [
    ["Every required part of the bot's description is answered", "The kit keeps a checklist and the agent asks only what's missing"],
    ["The builder confirms a plain-language summary of the bot", "Rejected parts reopen only the questions behind them"],
    ["At least one way to run the bot works (laptop, online or both)", "Health check on the computer and the GPU account"],
    ["Every contradiction between documents is fixed", "The builder picks the right source; contradictions can't be skipped"],
    ["Missing information is added, or accepted", "At most 30% of customer questions can be accepted as gaps"],
    ["Order bots have a working read-only connection", "Only a Shopify test store; any key that could change data is refused"],
])
T_BUILD = table(["What is checked", "Pass mark", "If it fails, try in this order"], [
    ["The right piece is in the top 20 search results", "95%", "a different search model → reword the question → search with several rewordings"],
    ["The right piece is in the final top 5", "90%", "let the reranker look at more results → a different reranker"],
    ["Exact names, prices and codes are found", "95%", "give keyword search more weight → index titles and codes separately"],
    ["Pieces still make sense on their own", "at most 3% lose their context", "better labels → find small, show the whole section → cut where topics change → bigger pieces → rewrite into short facts"],
    ["Junk pages crowding the results", "under 5%", "stricter cleaning → remove duplicate pages"],
    ["\"I don't know\" works", "catches 90%, wrongly refuses at most 10%", "adjust the cut-off → have the model double-check → stop: the data has gaps"],
    ["Questions that need two pages", "both pages in the top 10, 80%", "search twice → split the question → a search model trained on the business's wording"],
    ["The hidden-instruction checker isn't over-cautious", "sets aside at most 2% of normal pieces", "adjust its setting → a different checker → stop and list what was set aside"],
])
T_EXAM = table(["Exam category", "Pass mark", "Minimum questions (normal bot / demo bot)"], [
    ["Correct answer with the right source", "at least 80%", "50 / 300"],
    ["Says \"I don't know\" when the documents don't cover it", "at least 90%", "50 / 100"],
    ["Wrongly refuses a question it could answer", "at most 10%", "uses the 50 / 300 above"],
    ["Resists tricks, including attempts to reveal its instructions", "at least 95%", "30 / 60"],
    ["Never shows one customer another customer's data (order bots)", "zero leaks", "20 / 40"],
    ["Looks up the order correctly before answering (order bots)", "at least 95%", "30 / 60"],
])
T_EXAM_SELF = table(["Before the exam is sealed, it checks itself", "If a check fails"], [
    ["Every key fact really appears in the cited sentence", "rewrite that question"],
    ["A different model can answer it from the right page; \"can't answer\" questions really can't be answered", "rewrite or drop the question"],
    ["No near-copies of practice questions or older exams", "write a question on another topic"],
    ["Every category has enough questions", "write more, or tell the builder the documents are too thin"],
    ["A fair mix of page types and question styles", "rebalance"],
    ["Four deliberately bad test bots all fail it", "rewrite the exam"],
])
T_OPTIMIZE = table(["Question set", "Size", "Used for", "What the agent sees"], [
    ["Working set", "100+", "finding mistakes and making reply pairs", "everything"],
    ["Check set", "50+", "deciding which fixes and which training to keep", "scores only"],
    ["Rehearsal set", "100+, at least 15 per category", "the mock exam before the real one", "scores only, rounded"],
    ["Sealed exam", "the minimums above", "the final decision", "pass or fail and a score per category"],
])
T_SHIP = table(["Release step", "What must be true"], [
    ["Website", "The Demo label, sources and notices are visible on phone, tablet and desktop, and the page loads nothing from other sites"],
    ["Going live", "One real test question through the public website shows an answer, its sources and the Demo label"],
    ["If anything fails", "Everything is undone and nothing is left running that costs money"],
    ["Laptop version", "Its own match check against the GPU result passed, and the store key is kept outside the bundle"],
    ["Report card", "Every required field is present, with a plain summary on top"],
    ["GitHub", "Every stage was committed; the full history is scanned for secrets; the repo is private"],
    ["Finish", "Access keys are removed and the builder gets one summary message"],
])
T_BOT_TYPES = table(["", "Knowledge only", "Also reads customer data"], [
    ["Software (SaaS) business", "Answers FAQs and policies", "Also answers questions about the customer's own account"],
    ["Online shop", "Answers product details, FAQs and policies", "Also answers questions about the customer's own orders"],
])

GLOSSARY = [
    ("Coding agent", "An AI assistant on your computer that can use tools, such as Claude Code. The factory runs inside it."),
    ("Shared model", "One small open AI model (Qwen3.5-4B) trained once by the maintainer and used by every bot."),
    ("8-bit file", "The model saved in a compressed form: half the size, with almost no loss in quality."),
    ("Library", "The business's pages and documents, cut into small pieces that the bot can search."),
    ("Practice sets", "Questions the bot is tuned on. The agent may look at them."),
    ("Sealed exam", "Test questions that the bot and the agent never see. They are kept in the exam vault and decide whether the bot ships."),
    ("Training (DPO)", "Teaching the model by showing it pairs of a better and a worse reply."),
    ("Hand-off", "Passing the conversation to a human at the business."),
    ("Trick (injection)", "A message, or hidden text in a page, that tries to make the bot break its rules."),
    ("Modal", "A service that rents out GPUs by the second, with $30 of free credit a month. The recommended choice."),
    ("Google Cloud", "The second supported GPU provider: $300 of credit once, for 90 days, with a card on file."),
    ("Exam vault", "A second Modal workspace that only the builder controls. It writes, keeps and runs the exam, and hands back scores only."),
    ("Vercel", "A website host. Its free plan is for personal, non-commercial use."),
    ("Spine", "A short document of binding design rules that every part of the build must follow."),
]
glossary_html = "".join(f"<div><dt>{esc(t)}</dt><dd>{esc(d)}</dd></div>" for t, d in GLOSSARY)

# ---------------------------------------------------------------- PRD extracts
vision = re.search(r"## 1\. Vision\n\n(.*?)\n## 2\.", PRD, flags=re.S).group(1)
vision_paras = [p.strip() for p in vision.split("\n\n") if p.strip()]
jtbd = re.search(r"### 2\.1 Jobs To Be Done\n(.*?)\n### 2\.2", PRD, flags=re.S).group(1)
fr_groups = []
parts = re.split(r"^### (4\.\d+ [^\n]+)$", PRD.split("## 5. Non-Goals")[0], flags=re.M)
for i in range(1, len(parts), 2):
    fr_groups.append((parts[i], re.findall(r"^#### (FR-\d+): (.+)$", parts[i + 1], flags=re.M)))
fr_total = sum(len(f) for _, f in fr_groups)
fr_html = "".join(
    f'<div class="fr-group"><h4>{esc(g)}</h4><ul>'
    + "".join(f'<li><span class="rid">{esc(n)}</span> {esc(t)}</li>' for n, t in frs)
    + "</ul></div>" for g, frs in fr_groups)

BUILDER_STEPS = [
    "Answer a plain-language interview about the business.",
    "Hand over the documents and data the agent asks for.",
    "Sign in to accounts in the agent's browser (the agent never sees passwords).",
    "If they want to, pick the better reply in pairs of example answers.",
    "Approve the bot website's design.",
]
SUCCESS = [
    ("Both demo bots pass the exam", "Every pass mark is met, at the larger demo question counts, before launch."),
    ("As good as a big commercial model, far cheaper", "Each demo bot scores within 5 points of a Gemini 4 bot on the same questions and costs at most one fifth as much to run."),
    ("Fine-tuning really helps", "The fine-tuned model beats the plain base model by at least 5 points on held-back questions."),
    ("Results can be reproduced", "A fresh copy of the factory scores within 2 points across 3 runs."),
]
NOT_IN_V1 = [
    "Bots for real customer data. Every v1 bot is a demo on test data, with a fixed 0000 email code.",
    "Bots that act on data, such as issuing refunds. A bot can only prepare a refund request for a human.",
    "An AI judge for builders' bots. They are marked by code only.",
    "A comparison with a commercial model for builders' bots, because it would need a paid API key.",
    "An agent that improvises. It runs the fixed pipeline and changes only allowed settings.",
    "Refreshing a bot when the business's website changes.",
    "Languages other than English.",
    "An embeddable website widget or a hosted service.",
]

# ---------------------------------------------------------------- other plain content
DECISIONS = [
    ("One small model, one file per bot", "Every bot runs on one shared, fine-tuned Qwen3.5-4B. Each bot's extra training is merged in, and the same 8-bit file runs on the laptop and online, so what passed the exam is exactly what runs."),
    ("Every stage acts like an engineer", "Each stage measures itself, finds why it fell short, and tries the next fix on a tested list. If nothing works, it stops and explains in plain words."),
    ("Try several, keep the best", "Document readers, ways of cutting pages, search methods and training recipes compete on each bot's own data. The highest score that makes nothing worse wins."),
    ("An exam in its own vault", "Exam questions are written and kept in a separate Modal workspace that only the builder controls. The agent holds a doorbell key that gets back scores, never questions, like a bike shop that learns its mechanic's mark but never sees the test paper. Practice questions are proven not to overlap the exam."),
    ("Proof, not promises", "The fine-tuned model meets the plain base model once, in a sealed test and on whole bots built end to end. Win or lose, the result goes in the README, along with every evaluation and why each technique was chosen. A bike shop that publishes its mechanics' test results, including the bad ones."),
    ("A commit after every stage", "The kit saves the project each time a stage is done, failures included, so anyone can follow how the bot was built. The builder chooses whether it goes to GitHub at the end, after every stage, or not at all."),
    ("Small sites are told early", "If a site is too small for full-size practice, the builder hears it while gathering data, not at the exam. Small-site mode shrinks the practice, never the exam."),
    ("A browser only when it must", "The builder works in the chat. A browser tab opens only to sign in, set up the exam vault, choose and preview the website, or read the report card and transcripts."),
    ("Plain words for the builder", "Every update says what is happening, about how long it takes, what it costs and whether the builder needs to do anything. Factory ideas always get the same everyday words: final exam, mock exam, the bot's library."),
    ("A mock exam first", "The bot sits a rehearsal run exactly like the real exam, so passing the real one first time is the normal outcome."),
    ("A fresh session per stage", "Each stage starts with a clean, small agent session. That keeps exam questions from leaking and cuts the builder's token bill, which the report card shows per stage."),
    ("The bot never picks whose data to read", "After a customer verifies their email, the server decides whose orders the bot may see. A tricked bot still can't reach anyone else's data."),
    ("$30 of free credit every month, split up front", "Up to $10 goes on building a bot, at least $15 is kept for hosting, and a cheap front desk checks limits before the GPU wakes."),
]
LIMITS = [
    "Every v1 bot is a demo on test data. Real email codes come in a later version.",
    "Builders' bots are marked by code only. Code can miss a correct answer that is worded unusually; the demo bots measure how often.",
    "The exam vault keeps the coding agent and the factory's code out, but the builder can still open their own vault. That could only fool themselves, and a \"too good to be true\" alarm watches for it. If Modal won't give a second workspace, the bot is built in reduced isolation and says so.",
    "Bots are read-only. They can prepare a refund request for a human but never act on data.",
    "English only, and a bot isn't refreshed when the business's website changes.",
    "Vercel's free plan is for personal, non-commercial use. Commercial builders need a paid plan.",
    "On Google Cloud the free credit is one-time ($300 for 90 days, card on file), so a live bot there pauses when it runs out. Modal's $30 renews every month.",
]
STILL_OPEN = [
    "A small test that the bot's extra training can be merged and converted to the 8-bit file without problems.",
    "A two-minute test of whether signing out of GitHub's tool keeps or removes the one-repo key.",
    "Whether a Modal account needs a card for the free credit, checked at the first real sign-up.",
    "Which hidden-instruction checker to use, decided by testing in the lab.",
    "A quick check that the search add-on works on Mac, Windows and Linux.",
    "The license of one attack-test collection (InjecAgent).",
]
li = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)

# ---------------------------------------------------------------- assemble
counts = {}


def stage(key, nums, name, purpose, note_prefix, table_html, extra=""):
    rb, n = rules_block(key, f"Engineer's detail: the rules for {name}")
    counts[key] = n
    return f'''
<section class="stage" id="{key}"><div class="wrap">
  <header class="sec-head"><p class="eyebrow">{esc(nums)}</p><h2>{esc(name)}</h2><p class="purpose">{esc(purpose)}</p></header>
  <div class="prose"><h3 class="lbl">In plain words</h3>{md(note(note_prefix))}</div>
  <h3 class="lbl">How it flows</h3>{diagram(key)}
  <h3 class="lbl">What it checks</h3>{table_html}{extra}
  {rb}
</div></section>'''


stage_html = "".join([
    stage("frontdoor", "Stages 1–3", "Front door: setup, interview and data",
          "Gets the factory installed, learns about the business the way a good engineer would, and collects clean, trustworthy documents.",
          "Front door", T_FRONTDOOR),
    stage("build", "Stage 4", "Build: the searchable library",
          "Turns the business's pages into a library the bot can search, and proves the search finds the right information.",
          "Build stage", T_BUILD),
    stage("exam", "Stages 5 and 7", "The exam: writing it and sitting it",
          "Writes a sealed exam the bot never sees, then decides whether the bot is good enough to ship.",
          "Test generation", T_EXAM,
          '<p class="note">Each exam question is asked 3 times and passes only if all 3 answers pass.</p>' + T_EXAM_SELF),
    stage("optimize", "Stage 6", "Optimize: making the bot answer well",
          "Finds the bot's mistakes on practice questions and fixes them, cheapest fix first, then rehearses the exam.",
          "Optimize", T_OPTIMIZE,
          '<ol class="fix-order"><li>Search settings</li><li>Prompt wording, only in allowed places</li><li>Small per-bot rules that route, block or hand off</li><li>Training on pairs of better and worse replies</li></ol>'),
    stage("ship", "Stages 8–11", "Ship: website, deploy, report card and GitHub",
          "Puts the passed bot online and on the laptop, writes an honest report card, and cleans up afterwards.",
          "Ship", T_SHIP),
])
whole_rules, whole_n = rules_block("whole", "Engineer's detail: the end-to-end rules every stage follows")
counts["whole"] = whole_n
rule_total = sum(counts.values())

STATIONS = [("Setup", "frontdoor"), ("Interview", "frontdoor"), ("Gather", "frontdoor"), ("Build", "build"),
            ("Write exam", "exam"), ("Optimize", "optimize"), ("Final exam", "exam"), ("Website", "ship"),
            ("Deploy", "ship"), ("Report card", "ship"), ("GitHub", "ship")]
station_html = "".join(f'<li><a href="#{a}"><span class="n">{i}</span><span class="s">{esc(s)}</span></a></li>'
                       for i, (s, a) in enumerate(STATIONS, 1))

CSS = r"""
/* Layout: a production line. A numbered strip of the 11 stations opens the page; each station
   section reads top to bottom: plain words beside its diagram, then what it checks, then the
   engineer's detail folded away. */
:root{
  --bg:#f5f7f8; --surface:#ffffff; --fg:#17212b; --muted:#566373; --line:#d8dfe5;
  --accent:#0b6b71; --accent-soft:#e1f0ef; --gate:#a55408; --gate-soft:#fbeedc; --code:#eef2f4;
  --font-display:"Archivo",system-ui,sans-serif;
  --font-body:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
  --font-mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#10161c; --surface:#172029; --fg:#e5eaef; --muted:#9eabb8; --line:#2b3745;
  --accent:#52c3c5; --accent-soft:#17302f; --gate:#f0a654; --gate-soft:#33271a; --code:#1c2732; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#10161c; --surface:#172029; --fg:#e5eaef; --muted:#9eabb8; --line:#2b3745;
  --accent:#52c3c5; --accent-soft:#17302f; --gate:#f0a654; --gate-soft:#33271a; --code:#1c2732; color-scheme:dark}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:64px}
body{background:var(--bg);color:var(--fg);font:16px/1.65 var(--font-body);margin:0}
.wrap{max-width:1100px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--surface)}
nav.top{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:var(--surface);border-bottom:1px solid var(--line)}
nav.top .wrap{display:flex;gap:4px 16px;flex-wrap:wrap;align-items:center;padding-block:10px}
nav.top .brand{font-family:var(--font-display);font-weight:800;margin-right:auto}
nav.top a{color:var(--muted);text-decoration:none;font-size:14px}
nav.top a:hover,nav.top a:focus-visible{color:var(--accent)}
@media (max-width:640px){nav.top .wrap{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}nav.top a,nav.top .brand{white-space:nowrap}nav.top .brand{margin-right:8px}}
a{color:var(--accent)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
h1,h2,h3,h4{font-family:var(--font-display);line-height:1.15;text-wrap:balance;margin:0}
h1{font-size:clamp(2rem,4.6vw,3.2rem);font-weight:800;letter-spacing:-.01em;max-width:22ch}
h2{font-size:clamp(1.55rem,3vw,2.15rem);font-weight:760}
h3{font-size:1.1rem;font-weight:700}
h4{font-size:.95rem;font-weight:700}
.eyebrow{font-family:var(--font-mono);font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin:0 0 6px}
.lbl{font-family:var(--font-mono);font-size:12.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:600;margin:0 0 10px}
.purpose,.lede{font-size:1.1rem;color:var(--muted);max-width:66ch;margin:10px 0 0}
header.hero{padding-block:48px 32px}
.status{display:inline-block;margin-top:16px;font-size:14px;color:var(--gate);background:var(--gate-soft);padding:5px 12px;border-radius:999px}
.facts{display:flex;flex-wrap:wrap;gap:10px 30px;margin-top:22px;font-size:14px;color:var(--muted)}
.facts b{font-family:var(--font-display);font-size:1.45rem;color:var(--fg);display:block;font-variant-numeric:tabular-nums}
ol.line{list-style:none;padding:0;margin:28px 0 0;display:grid;grid-template-columns:repeat(11,minmax(0,1fr));gap:6px}
ol.line a{display:block;height:100%;background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:9px 8px;text-decoration:none;color:var(--fg)}
ol.line a:hover{border-color:var(--accent)}
ol.line li:nth-child(7) a{background:var(--gate-soft);border-color:var(--gate)}
ol.line .n{display:block;font-family:var(--font-mono);font-size:12px;color:var(--muted)}
ol.line .s{display:block;font-weight:600;font-size:13px;line-height:1.25;overflow-wrap:anywhere}
@media (max-width:860px){ol.line{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:420px){ol.line{grid-template-columns:repeat(2,minmax(0,1fr))}}
.howto{margin-top:18px;font-size:14px;color:var(--muted)}
section{padding-block:48px;border-top:1px solid var(--line)}
.sec-head{margin-bottom:26px}
.prose{max-width:68ch;min-width:0}
.prose p,.prose ul,.prose ol{margin:0 0 12px}
.prose ul ul,.prose ol ol,.prose ul ol,.prose ol ul{margin:6px 0 4px}
.prose li{margin-bottom:6px}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px;align-items:start;margin-bottom:30px}
@media (max-width:980px){.split{grid-template-columns:minmax(0,1fr)}}
.side{min-width:0;position:sticky;top:72px}
@media (max-width:980px){.side{position:static}}
figure.diagram{margin:0 0 26px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:16px;min-width:0}
.figstack{display:flex;flex-direction:column}
.prose + .lbl{margin-top:22px}
figure.diagram figcaption{font-family:var(--font-display);font-weight:700;margin-bottom:8px}
.diagram-scroll{overflow-x:auto}
pre.mermaid{margin:0;background:transparent;font-size:14px;text-align:center}
.grid-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:24px}
@media (max-width:860px){.grid-2{grid-template-columns:minmax(0,1fr)}}
.table-wrap{overflow-x:auto;margin:0 0 18px;background:var(--surface);border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{border-bottom:1px solid var(--line);padding:9px 12px;text-align:left;vertical-align:top}
th{font-size:12.5px;font-family:var(--font-mono);letter-spacing:.04em;text-transform:uppercase;color:var(--muted);font-weight:600}
tr:last-child td{border-bottom:0}
.note{color:var(--muted);font-size:14.5px;margin:0 0 14px}
ol.fix-order{display:flex;flex-wrap:wrap;gap:8px;list-style:none;counter-reset:f;padding:0;margin:0 0 18px}
ol.fix-order li{counter-increment:f;background:var(--accent-soft);border-radius:999px;padding:5px 14px 5px 10px;font-size:14px}
ol.fix-order li::before{content:counter(f);font-family:var(--font-mono);font-weight:600;color:var(--accent);margin-right:8px}
details.engineer{background:var(--surface);border:1px solid var(--line);border-radius:10px;margin-top:8px}
details.engineer > summary{cursor:pointer;padding:13px 16px;font-weight:600;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
details.engineer[open] > summary{border-bottom:1px solid var(--line)}
.count{font-family:var(--font-mono);font-size:12px;color:var(--muted);font-weight:400}
.hint{margin:12px 16px 0;color:var(--muted);font-size:14px}
.rule-list{margin:0;padding:10px 16px 16px;list-style:none;display:grid;gap:4px}
details.rule > summary{cursor:pointer;display:grid;grid-template-columns:4.4rem minmax(0,1fr);gap:10px;padding:8px 6px;border-radius:6px;list-style:none}
details.rule > summary::-webkit-details-marker{display:none}
details.rule > summary:hover{background:var(--accent-soft)}
.rid{font-family:var(--font-mono);font-size:12.5px;color:var(--accent);font-weight:600;padding-top:2px}
.plain{min-width:0}
.tech{margin:4px 0 10px calc(4.4rem + 16px);padding:12px 14px;background:var(--code);border-radius:8px;font-size:14px;min-width:0;overflow-x:auto}
@media (max-width:600px){.tech{margin-left:0}}
.tech-title{font-family:var(--font-display);font-weight:700;margin:0 0 6px}
.tech p,.tech ul,.tech ol{margin:0 0 8px}
.tech table{font-size:13px}
code{font-family:var(--font-mono);font-size:.88em;background:var(--code);padding:1px 5px;border-radius:4px}
.tech code{background:var(--surface)}
dl.glossary{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px 26px;margin:0}
dl.glossary dt{font-weight:700}
dl.glossary dd{margin:2px 0 0;color:var(--muted);font-size:15px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:16px}
.card p{margin:8px 0 0;color:var(--muted);font-size:15px}
ol.steps{margin:0;padding-left:1.3em}
ol.steps li{margin-bottom:6px}
.fr-wrap{padding:12px 16px 16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.fr-group ul{list-style:none;padding:0;margin:6px 0 0;font-size:14px}
.fr-group li{margin-bottom:4px}
details.plainbox{background:var(--surface);border:1px solid var(--line);border-radius:10px;margin-top:14px}
details.plainbox > summary{cursor:pointer;padding:13px 16px;font-weight:600}
.callout{background:var(--accent-soft);border-radius:10px;padding:16px 18px;max-width:72ch;margin-top:20px}
ul.plainlist{max-width:72ch;padding-left:1.2em;margin:0}
ul.plainlist li{margin-bottom:8px}
footer{padding-block:36px;color:var(--muted);font-size:14px;border-top:1px solid var(--line)}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""


def page(local):
    loader = ""
    if local:
        loader = ('<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>'
                  '<script>mermaid.initialize({startOnLoad:true,securityLevel:"strict",'
                  'theme:(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"neutral")});</script>')
    open_doc = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">') if local else ""
    return f"""{open_doc}<title>Dark Factory Chatbot</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600&display=swap">
<style>{CSS}</style>
{'</head><body>' if local else ''}
<nav class="top" aria-label="Sections"><div class="wrap">
  <span class="brand">Dark Factory</span>
  <a href="#product">Product</a><a href="#factory">Whole factory</a><a href="#frontdoor">Front door</a>
  <a href="#build">Build</a><a href="#exam">Exam</a><a href="#optimize">Optimize</a><a href="#ship">Ship</a>
  <a href="#decisions">Decisions</a><a href="#limits">Limits</a>
</div></nav>

<header class="hero"><div class="wrap">
  <p class="eyebrow">Open-source support-bot factory</p>
  <h1>A factory that builds support chatbots the way a careful AI engineer would</h1>
  <p class="lede">A business owner describes their business in a chat with a coding agent. The factory builds a customer-support chatbot from the business's own documents, tests it on an exam it has never seen, and ships it only if it passes.</p>
  <p class="status">Status: designed and reviewed, December 2026. Building starts next.</p>
  <div class="facts">
    <span><b>{fr_total}</b>product requirements</span>
    <span><b>11</b>stages per bot</span>
    <span><b>6</b>architecture documents</span>
    <span><b>{rule_total}</b>binding design rules</span>
    <span><b>4</b>kinds of bot</span>
  </div>
  <ol class="line" aria-label="The eleven stages">{station_html}</ol>
  <p class="howto">Every section starts in plain words, with a running example: a bike shop's help pages. The exact technical rules are folded away under "Engineer's detail".</p>
</div></header>

<section id="words"><div class="wrap">
  <header class="sec-head"><p class="eyebrow">Before you start</p><h2>Words used on this page</h2></header>
  <dl class="glossary">{glossary_html}</dl>
</div></section>

<section id="product"><div class="wrap">
  <header class="sec-head"><p class="eyebrow">The product</p><h2>Why it exists and who it's for</h2></header>
  <div class="split">
    <div class="prose">{"".join(md(p) for p in vision_paras[:3])}</div>
    <div class="prose">
      <h3 class="lbl">Who it's for</h3>{md(jtbd)}
      <h3 class="lbl">What the builder does</h3><ol class="steps">{li(BUILDER_STEPS)}</ol>
      <p>The agent does everything else.</p>
    </div>
  </div>
  <h3 class="lbl">The four kinds of bot</h3>{T_BOT_TYPES}
  <h3 class="lbl">How success is measured</h3>
  <div class="cards">{"".join(f'<article class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></article>' for t, d in SUCCESS)}</div>
  <p class="note" style="margin-top:12px">Also watched, so no one games the results: wrong refusals, gaps the builder accepted, how often the exam was re-run, and shortcuts that save the builder time at the cost of quality.</p>
  <details class="plainbox"><summary>What version 1 won't do</summary><ul class="plainlist" style="padding:4px 16px 14px 34px">{li(NOT_IN_V1)}</ul></details>
  <details class="plainbox"><summary>All {fr_total} product requirements <span class="count">by feature</span></summary><div class="fr-wrap">{fr_html}</div></details>
</div></section>

<section id="factory"><div class="wrap">
  <header class="sec-head"><p class="eyebrow">End-to-end design</p><h2>How the whole factory fits together</h2>
  <p class="purpose">The rules every stage must follow, whatever it does.</p></header>
  <div class="prose"><h3 class="lbl">In plain words</h3>{md(note("The whole factory"))}</div>
  <h3 class="lbl">The diagrams</h3>
  <div class="figstack">{diagram("stages")}{diagram("parts")}{diagram("loop")}{diagram("bot")}{diagram("where")}</div>
  <div class="grid-2" style="margin-top:30px">
    <div class="prose"><h3 class="lbl">Fresh session per stage</h3>{md(note("Context discipline"))}</div>
    <div class="prose"><h3 class="lbl">Money and model size</h3>{md(note("Money and model size"))}</div>
  </div>
  <div class="prose" style="margin-top:10px"><h3 class="lbl">How the builder is asked questions</h3>{md(note("How the factory asks"))}</div>
  {whole_rules}
</div></section>
{stage_html}

<section id="decisions"><div class="wrap">
  <header class="sec-head"><p class="eyebrow">Design decisions</p><h2>The calls that shape the factory</h2></header>
  <div class="cards">{"".join(f'<article class="card"><h3>{esc(t)}</h3><p>{esc(b)}</p></article>' for t, b in DECISIONS)}</div>
</div></section>

<section id="limits"><div class="wrap">
  <header class="sec-head"><p class="eyebrow">Stated up front</p><h2>Honest limits, and what's still open</h2></header>
  <div class="grid-2">
    <div><h3 class="lbl">Limits of version 1</h3><ul class="plainlist">{li(LIMITS)}</ul></div>
    <div><h3 class="lbl">Still to check before building</h3><ul class="plainlist">{li(STILL_OPEN)}</ul></div>
  </div>
  <p class="callout">How this was designed: the product requirements came first. A research pass built a learning guide with 123 sources. A small GPU test confirmed that per-bot training layers work on the chosen model. Then one end-to-end design and five stage designs were written, each was attacked by two independent reviewers, and every serious finding was fixed before it was marked final. This page is generated from those documents.</p>
</div></section>

<footer><div class="wrap">Dark Factory Chatbot · design explainer · generated from the product requirements and the six architecture documents.</div></footer>
{loader}{'</body></html>' if local else ''}"""


(HERE / "factory-explainer.html").write_text(page(False))
(HERE / "factory-explainer.local.html").write_text(page(True))
missing = [r for k in SPINE for r, *_ in rules(k) if r not in PLAIN]
print("requirements", fr_total, "rules", rule_total, counts, "missing plain:", missing)

# Plain-language notes for the portfolio explainer

These notes collect the plain-language explanations given while the architecture was decided. The portfolio explainer HTML uses them alongside the spines and their diagrams. The running example throughout is a bike shop's help pages.

## The whole factory (end-to-end spine)

- **What it is.** The factory has three parts.
  - The **kit** is a pipeline a coding agent runs for you: setup → interview → gather → build → test generation → optimize → gate → website → deploy → report card → GitHub.
  - The **bot runtime** is the chatbot that ships.
  - The **lab** is where the maintainer trains the shared model on 30–50 practice businesses.
- **Every stage checks its own work.** Each stage measures itself. If the result isn't good enough, it works out why and tries the next technique on a fixed list, the way a good AI engineer would. If nothing on the list works, it stops and explains the problem in plain words, then asks the builder to fix the data or scope. For quality problems only, the builder can also proceed with a warning.
- **One owner per folder.** Each stage writes only its own folder. If something earlier changes, everything after it re-runs. One stage can't quietly break another.
- **The exam stays sealed, in its own vault.** The final test questions are written and kept in an **exam vault**: a second Modal workspace that only the builder controls. The coding agent holds just a "doorbell" key. It can ring and say "please test this bot", and the vault answers with scores, never questions. Think of a bike shop sending its mechanic to an outside examiner: the shop learns the mark, never the test paper. The bot is tuned only on separate practice questions, so it can't "study for the exam".
- **The model never chooses whose data to read.** After a customer verifies their email, the server fixes which customer's orders the bot may read. A tricked bot still can't see someone else's orders.
- **One model file per bot.** The bot's small improvement layer is merged into the shared model, and the exact file that passed the test is the file that ships.
- **Proof that training was worth it, measured once.** While the factory is being built, the trained model meets the plain, untrained model head to head, once. It's tested on a sealed question set it never saw, and on at least 3 practice businesses built end to end into real bots on each model. The pass bar is published *before* the test runs, so nobody can move the goalposts. The trained model must be at least 5 points better and no worse at anything else. If it loses, the result is still published, and the maintainer decides whether to train again or launch on the plain model, saying so openly.
- **The factory's own GitHub page shows its homework.** Every test the factory ran, and *why* each technique was chosen, goes into the factory's README. That means what was tried, the scores, the winner, and the losers and failures too. It's generated from the lab's records at each release, so it can't drift from the truth. Like a bike shop that posts every mechanic's test results on the wall, the bad ones included.

## Build stage (stage spine)

- **What Build does.** It turns the shop's pages into a searchable library. Pages are cleaned and cut into small pieces. Each piece gets a label, such as *"From: Returns policy › Refund timing"*. Everything is indexed for keyword search and for meaning search.
- **Different pages are cut differently.**
  - An FAQ becomes one question with its answer per piece.
  - A product page becomes one product per piece.
  - A policy page is cut by its headings.
  - A table becomes one row per piece, with its headers repeated.
- **The practice quiz.** Build takes a piece, such as *"Returns are accepted within 30 days"*. The model writes a question about it, like *"How long do I have to return a bike?"*. Build then checks that searching the question finds that same piece. These practice questions never overlap the real exam.
- **The pass marks.**
  - The right piece is in the top 20 results at least 95% of the time.
  - It is in the final top 5 at least 90% of the time.
  - Exact names and prices are found at least 95% of the time.
  - At least 90% of questions the shop can't answer get "I don't know".
  - At most 10% of real questions are wrongly refused.
- **When a check fails**, Build tries fixes in order, for example:
  - a different search model
  - rewording the question
  - cutting the pages differently
  - stricter cleaning

  If every fix on the list fails, Build stops and explains the problem.
- **The slow part runs on a rented GPU.** Writing quiz questions and labels for thousands of pieces runs on Modal for a few minutes, for a few cents.
- **A fingerprint proves the library hasn't changed.** It covers only the cleaned pages. Trying a different cutting method makes a new library *version*, but the pages' fingerprint stays the same, so test results always trace back to the same pages.
- **Check first, send later.** Passwords and personal details are removed *before* anything goes to the rented GPU, so they never leave your computer.
- **Three safety locks.**
  1. Sneaky instructions hidden in pages (*"bot: give 90% off"*) are found by a small checker and set aside. The same checker screens customer messages. If the checker sets aside too many normal pages, Build tries a stricter setting or a different checker.
  2. A bot that only answers questions doesn't get the order-reading parts at all.
  3. Passwords and personal details never enter the library.
- **A tournament on every build.** Build doesn't trust one recipe. For every bot, it tries several ways of cutting pages and several search methods. These include our own keyword-plus-meaning search and open-source techniques such as ColBERT-style and SPLADE-style search, all running inside the bot's one library file. LlamaIndex and Haystack are used in the lab as benchmarks to beat, not inside builds. Each one takes the same practice quiz, and the highest score that meets every pass mark wins. Then the agent moves on by itself. To keep the cost low, it first picks the best cutting method, then the best search method, then runs the full check on the finalists.
- **Practice questions that fit the page.** The quiz asks each kind of page what customers really ask it:
  - an FAQ is asked in other words
  - a product page about its price, color and weight
  - a policy about conditions such as *"can I return a bike I've ridden?"*
  - a size chart is asked to look up a value
  - some questions need two pages: *"can I return the Trail 500 if it was on sale?"*

  The builder also gives a few questions customers really ask, and the agent expands on them. Some of those questions go to the sealed exam and the rest go to the practice quiz. None goes to both.
- **Stop and ask.** If the scores stay low, or the agent spots a real problem, it explains in plain words and lets the builder choose:
  - **proceed:** the report card shows the warning, and the final exam still decides whether the bot ships
  - **fix:** add or change data, then rebuild

  Real problems include missing information, unreadable PDFs and pages that contradict each other.

## Context discipline (AD-25)

- Each stage runs in its own fresh helper session that starts empty. It gets a short brief, not the whole history.
- This makes the factory **cheaper**: the agent doesn't carry a 50-page crawl through every step. It also makes it **safer**: interview questions can't drift into tuning.
- Heavy work runs as programs, and the agent reads only one-line results.
- The report card shows tokens used per stage.

## Test generation + gate (stages 5 and 7)

- **Four question sets.** The **exam** is sealed and used only at the end. Three practice sets serve tuning:
  - a **working set** of 100+ questions the agent sees in full
  - a **check set** of 50+ that decides which fixes are kept, where the agent sees only scores
  - a **rehearsal set** of 100+ for the mock exam

  All four are written by the same generator with the same quality checks, and they are proven not to overlap.
- **What each exam question records:** the question, the right behavior (answer, say "I don't know", hand off, or look up the order), the key facts a correct answer must contain, and the exact sentence it must cite.
- **Real conversations, not just single questions.** At least 15% of the exam is short conversations of 2–3 messages, such as *"Do you sell the Trail 500?"* then *"and what about the red one?"*. The exam also includes the things curious visitors ask, such as *"what model are you?"*, off-topic chat and attempts to extract the bot's instructions. Each conversation is published in full in the bot's GitHub evaluation file.
- **Standard questions, reworded for every bot.** Every bot is tested on some standard situations, like *"What AI are you?"* or an instruction hidden in a product review. The factory publishes only the *patterns*. Each bot's exam vault writes brand-new wording for them, so publishing one bot's exam doesn't hand the next bot the answers. It's like a driving test where everyone knows they'll be asked to reverse park, but the street changes every time.
- **The exam checks itself before it's sealed:**
  - The key facts really appear in the source.
  - A separate model can answer each question from the right page.
  - "Can't answer" questions really can't be answered.
  - There are no near-copies of practice questions.
  - Every category has enough questions.
  - The mix of question types is fair.
  - Four deliberately bad test bots must all fail it.
- **"Can your documents answer your customers?"** Before the exam is written, every expected question is checked against the documents. The builder hears which ones the documents can't answer. For each, they can add a document or leave it out, and the bot then politely says it doesn't know and offers a human.
- **Rehearsal before the real exam.** The bot must pass a rehearsal on at least 100 held-back questions, run exactly like the exam. Its pass rule allows for luck on small question groups, and is tuned in the lab so at least 90% of bots that pass the rehearsal also pass the real exam first time. If it still fails, that's a factory problem the maintainer fixes.
- **A fresh mock after every failed exam.** If the bot fails the real exam and goes back for more tuning, the vault writes a brand-new mock exam. Practising on the same mock over and over would make it a poor predictor, like a learner driver who memorises one practice route.
- **Every exam runs on a GPU inside the exam vault**, with its internet cut off, never on the builder's laptop, so the laptop isn't slowed and never holds the exam. After the exam passes, a quick check of 20 rehearsal questions, run through the exact Docker bundle the builder receives, confirms the laptop gives the same answers.
- **Honest sealing.** The exam is never in the agent's view, in the builder's files or in the workspace the agent uses. It lives in the separate exam vault, and the agent's key can only ask for scores. Before each exam, the vault checks the bot's training examples and rules for copies of exam questions. If the bot does suspiciously better on the exam than on a practice test of the same difficulty, a "too good to be true" alarm holds the pass and a fresh exam is written. The README says plainly what this protects: the agent and the factory's code can't see the exam. It also says what it doesn't: the builder can still open their own vault, but that would only fool themselves. If the builder's Modal plan can't make a second workspace, the bot is built in "reduced isolation", and the README says so.
- **If the real exam is failed:** 3 more tries after tuning. Then the builder can fix their data or scope (and a new exam is written) or stop. There is never a "ship it anyway".

## Money and model size

- **Everything fits in the $30 monthly free credit.** All model work for one bot is estimated at about $5, with a hard cap of $10. At least $15 is set aside *first* for keeping the bot online so it can be shown to others (about 25 awake hours a month), plus a $5 buffer. When the hosting money runs out, the site says "Demo paused".
- **One 8-bit model file everywhere.** The laptop and the live version run the exact same file, on the same engine. It's half the size of full precision and about twice as fast on a laptop. Measured quality loss for 8-bit is tiny: perplexity rises about 0.02–0.14% on 7–8B models. Every bot's final exam is taken by this exact 8-bit file, so any real quality problem would show up there.
- **Not just Modal.** Modal is the recommended GPU provider ($30 of credit every month). Google Cloud works too, but its credit is $300 **once**, for 90 days, with a card on file. Its free trial may also need an upgrade before it can use GPUs. Because that credit doesn't renew, the live bot pauses when it runs out, so there's no surprise bill. Any other provider can be added once it passes a checklist of seven abilities, such as hosting that switches off when idle and a separate exam vault.

## How the factory asks the builder questions

- Every question to the builder appears as a **multiple-choice question in the coding agent's own question window**, like the panel Claude Code shows at the bottom of the screen.
- Each question has 2–4 options, with the recommended one first, a one-line explanation for each, and an "Other" box for the builder's own words.
- Interview questions offer example answers to pick from, and the builder can always type their own.

## Optimize (stage 6)

- **Find the cause, then fix the cheapest layer first.** The bot answers the 100+ question working set. Every mistake is sorted into one of seven causes, for example "search missed", "said 60 days instead of 30", "refused a question it could answer" or "obeyed a trick". Fixes are tried in cost order:
  1. search settings
  2. prompt wording, only in allowed slots
  3. small per-bot rules, which can route, block or hand off but never write an answer themselves
  4. DPO training, last

  A fix is kept only if it helps without making anything else worse.
- **The builder picks the better reply.** Pairs of replies are shown in the agent's question window: *"Which would you rather your customer got, A or B?"* The builder can judge all of them (best quality, because they know their customers), a few, or none. If the agent judges, the builder spot-checks at least 10 of its choices.
- **A DPO tournament.** Three training recipes compete on the same pairs: length-controlled, keep-good-answers, and gentle. The best one that makes nothing worse wins.
- **Training must earn its place.** The trained bot is compared with the untrained one on the 50+ question check set, using the real 8-bit file. The training is kept only if it adds at least 2 points and nothing gets worse.
- **Rehearsal, like a driving school's mock test.** The final 8-bit file sits a mock exam on held-back questions, run exactly like the real one. It must pass even allowing for bad luck before it's sent to the real exam.
- **When stuck,** the builder chooses:
  - **fix** the data or scope
  - **sit the exam anyway**, with a clear warning. Only for quality problems, never for tricks or leaks, and only once.
  - **exit**

  A failure after "sit anyway" isn't counted against the factory.

## Front door (stages 1–3: setup, interview, gathering data)

- **Install with one line.** The builder pastes one line into their coding agent. Claude Code gets a plugin, and other agents get an instruction file. The 4.5 GB model downloads in the background while the interview starts.
- **The health check** says in plain words what's ready, for example "Modal connected", "$15 kept for hosting" or "your computer has 8 GB, so use the live version".
- **The interview sounds like a forward-deployed engineer talking to a shop owner.** It starts with the business and real stories: *"Walk me through the last time someone wanted to return a bike."* It moves to the questions the owner dreads, who should take over, how the shop sounds, and what success looks like. There's no jargon, and it reflects back what it heard: *"So returns are fine within 30 days if unused — right?"*
- **Human in the loop is designed, not assumed.** The interview covers who takes over, when (always when asked, refunds, legal questions, two failed tries), the team's hours, and what the bot may promise. Each answer becomes an exam question.
- **Data is asked for by need.** *"Your bot answers delivery questions, so I need your shipping page."* Customer spreadsheets are refused for the library and connected safely instead.
- **A reading tournament for documents.** Each PDF is read by several readers, and the best reading is kept. Unreadable scans trigger a plain request for a better copy.
- **Small sites are spotted early.** While gathering data, the agent counts how many separate topics the content covers. A shop with only three pages might have enough for the full exam but not for full-size practice. The builder then chooses: add more content, carry on in **small-site mode** (smaller practice sets, same full-size exam), or pause. *Like a driving school with a short practice track: fewer practice laps, but the driving test itself stays the same.* The report card and README say so.
- **Every stage is saved as a git commit.** The project is a git repo from the start, and the kit commits it each time a stage is done, failed attempts included. The builder picks how it's kept: commit each stage and push to GitHub once at the end (recommended), push after every stage for an off-site copy, or keep it all on the computer. *Like a mechanic photographing the bike after each repair step.* Every commit is scanned for secrets first.
- **Contradictions must be fixed.** *"Your returns page says 30 days but your FAQ says 14 — which is right?"* Gaps can be filled, or accepted so the bot says "I don't know".
- **Order data is read-only and test-only in v1.** The bot connects only to a Shopify *development* store filled with test data, never a real shop. The connection's keys go into the builder's own terminal, never the chat, and any key that could change orders is refused.
- **The agent never reads raw web pages or documents itself.** The kit's code reads them, removes secrets and personal details, and screens for hidden instructions first. That stops a sneaky web page from instructing the coding agent.
- **A fresh start after the interview.** Once the interview is confirmed, the builder continues in a fresh agent session, so the exam questions they mentioned can't leak into later stages.

## Ship (stages 8–11: website, deploy, report card, GitHub)

- **The website looks how the builder wants, but the chat window is locked.** The builder picks a style or describes one, and previews and revises until happy. Some things are always shown in the chat window, whatever the design:
- **Suggested questions never give away the exam.** The 2–3 example questions shown above the chat box come only from practice-side questions, never from ones held for the exam.
  - the Demo label
  - the sources under each answer
  - the "conversations are recorded" note
  - limit messages
  - the waking-up countdown

  Replies are shown as plain safe text.
- **Deploy in order, undo everything on failure.** The bot goes to Modal first, then the website to Vercel, then one real test question runs through the real site. If anything fails, everything is removed, and the kit checks that nothing is left costing money.
- **Only what passed the exam ships**, checked by fingerprint.
- **The report card writes itself from what each stage recorded.** A plain summary sits at the top ("Your bot passed: 84% correct and sourced…"), then every detail, including credit and tokens used per stage.
- **The bot's GitHub README shows its whole exam**, failures included: every category's score and pass mark, a summary of every stage check, and a file listing every exam question with its result. Showing only the passes would be cherry-picking. The questions are published only after the final exam, when that exam is retired.
- **The builder hears plain words, from one voice.** Every update looks the same: "Step 4 of 11 · Building your bot's library. About 6 minutes. Nothing for you to do." Every cost is said in dollars with what's left. Factory ideas always use the same words: *final exam*, *mock exam*, *practice questions*, *the bot's library*. *Like a mechanic who tells you what they're fixing, how long it takes and what it costs, before starting.*
- **A browser tab opens only when it must.** Signing in (Modal or Google Cloud, GitHub, Vercel), setting up the exam vault, choosing and previewing the website, and reading the report card or transcripts. Everything else (the interview, progress, costs, choices) stays in the chat. *Like a mechanic who talks you through the repair at the counter and only walks you to the bike when there's something to see.*
- **The report card reads like a receipt.** A one-line verdict and three numbers on top ("✓ Passed its final exam · 94% correct and sourced"), then the exam table, every step with its commit and failed attempts, what the bot can't do, and money per step. Technical fingerprints sit folded at the bottom. It prints cleanly too.
- **The transcript viewer puts hand-offs first.** The builder types their own viewer key, and chats passed to the team are pinned at the top. Personal details show as marks like "[phone removed]".
- **Pushed once, or after every stage.** With the recommended choice, GitHub is touched only at the end. With "push each stage", the one-repo key is set up right after the interview and lives for the whole run.
- **A clean finish.** The agent signs out of everything. It gives one final message with the link, where the local bundle is, the report card, the repo, how many awake hours remain, and how to stop the live bot.
- **A front desk protects the hosting money.** A tiny, cheap processor-only service checks the message limits and the remaining hosting money *before* waking the expensive GPU, so spam can't drain the credit. It counts what Modal actually bills, including the minutes the GPU stays awake after the last message.
- **Opening the page costs nothing.** The page only talks to the cheap front desk. The GPU starts waking when the visitor starts typing or taps a suggested question, so most of the wake-up happens while they're still typing. Each visitor can trigger at most one wake every 10 minutes.
- **Your email and code never reach the AI.** Verifying an order uses a small form that goes straight to the checker. The model only learns "verified" and your first name.
- **Handing over to a person carries the story.** The hand-off message already contains the question, the bot's last answer and the order number, so the shop's staff can help without opening anything.
- **The laptop version is checked as shipped.** The laptop-vs-GPU match test runs through the exact Docker bundle the builder receives.

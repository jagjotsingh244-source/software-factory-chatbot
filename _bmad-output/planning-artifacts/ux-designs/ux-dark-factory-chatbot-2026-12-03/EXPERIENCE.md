---
name: Dark Factory bot website and builder experience
status: final
created: 2026-12-03
updated: 2026-12-03
sources:
  - ../../prds/prd-dark-factory-chatbot-2026-11-29/prd.md
  - ../../architecture/stage-ship-2026-12-03/ARCHITECTURE-SPINE.md
  - ../../architecture/architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md
  - ../../architecture/stage-front-door-2026-12-03/ARCHITECTURE-SPINE.md
  - imports/nova-reference-animation.mp4
---

# Dark Factory bot website and builder experience — Experience Spine

## Foundation

This is a single responsive web page: the default website every factory-built support bot ships with. It is a static Vite + React site on Vercel that talks to the bot's front desk on Modal. The same page also ships inside the local Docker bundle.

**Scope.** This spine has two parts. The sections from Foundation to Inspiration & Anti-patterns cover the **end customer's** experience of the bot website. The sections titled "Builder side" cover the **builder's** experience: the agent conversation, the question window, the website style picker and preview, the report card page, the transcript viewer page and the final message.

**What is locked.** Two parts of the page are fixed by the architecture (Ship spine SH-1):
- **The locked chat component** (`site/locked/`) owns every behavior in this spine. Builders can never edit it.
- **Everything else is the builder's.** Builders have full design freedom over the page. The required chat elements (Demo label, sources, recorded notice, limit and waking messages, and for Demo 1 the unofficial-build label) always stay visible, and their behavior never changes.

DESIGN.md is the visual identity reference.

## Information Architecture

| Surface | Reached from | Purpose |
|---|---|---|
| Bot page: hero | Opening the bot's link | Says what the bot is, whose it is, and that it is a demo |
| Bot page: chat card | Same page | Ask questions and get grounded answers, order help or a hand-off |
| "How this bot was tested" | Outline button in the hero | Opens the bot's report card and evaluation in a new tab. For a public repo, such as the demo bots, that is the repo's `EVALUATION.md`; otherwise it's a copy published with the website |
| Source link | Any row in a Sources list | Opens the business page the answer came from, in a new tab |
| Hand-off | "Talk to the team" button, or the bot's hand-off message | Opens the builder's hand-off target (an email draft or a contact link) with a conversation summary |

There are no other pages. Everything happens on the single page.

→ Composition reference: [`mockups/motion-prototype.html`](mockups/motion-prototype.html). Spine wins on conflict.

## Voice and Tone

Microcopy is calm, short and specific, in the business's voice as set in the interview. The brand posture lives in DESIGN.md.

| Do | Don't |
|---|---|
| "Hi, I'm Ridgeline's assistant. I can help with orders and deliveries, returns, warranties and choosing the right bike size." | "Hey there! 👋 How can I help you today?" |
| "Searching help pages" → "Checking the returns policy" → "Writing your answer" | "Thinking..." with no information |
| "I can't find that in Ridgeline's pages. Want me to connect you with the team?" | A guessed answer, or "As an AI language model..." |
| "Waking up · 6s" then "Ready" | "Loading..." with no time |
| "Demo paused until 1 Jan. This demo has used this month's hosting allowance." / "Busy today. Back tomorrow at 00:00 UTC." | "Error 429" |
| "Something went wrong on our side. Try again" | "Unexpected error occurred" |
| "Conversations are recorded · Demo on test data" | Any hidden or tiny recording notice |
| "I'm Ridgeline's assistant, built by the Dark Factory on a small open model." (when asked what it is) | Pretending to be a person, or naming a model it isn't |
| "I can only help with Ridgeline Bikes. Want me to connect you with the team?" (off-topic or competitor questions) | Answering about other shops or off-topic subjects |

## Component Patterns

These are behavioral rules. The visual specs live in the Components section of DESIGN.md.

| Component | Use | Behavioral rules |
|---|---|---|
| Wordmark | Hero | Auto-fits its column on load and on resize, always on one line. Decorative heading; the page `<h1>` is the business name. |
| Status pill | Chat header | Opening the page never wakes the model; it only talks to the cheap front desk. While the model sleeps, the pill shows a gray "Asleep · first reply in about Ns". The model starts waking when the visitor starts typing or taps a chip (at most one wake per visitor every 10 minutes, counted by the front desk). The pill then shows "Waking up · Ns", counting down from the measured cold-start time, and switches to "Ready" with a green dot when the first health check passes. If the countdown reaches 0 first, it shows "Almost ready…". The input stays usable while waking: a question sent early is queued once, with a message ID so it is never sent twice, and the thinking sequence starts when ready. |
| Suggestion chips | Above the input, before the first question | 2–3 chips drawn only from the bot's practice-side (probe) customer questions, never from questions held for the exam, which live in the exam vault (AD-7). If fewer than 2 qualify, no chips are shown. Clicking one types it into the input (about 40 ms per character) and sends it. Chips hide after the first question and return when a new chat starts. |
| Input bar | Chat footer | Enter sends. Empty input can't send. While an answer is in progress, typing is allowed but sending waits until it finishes. |
| Thinking sequence | Conversation area | Driven by real runtime events, not timers (see Motion). The counter shows the real number of pages retrieved. Status lines name the real stage: searching, checking a named page, looking up an order, writing. |
| Answer | Conversation area | The server checks the whole answer first (citations, "I don't know" and safety checks), then reveals it word by word. A revealed answer is never taken back. If the connection drops mid-reveal, the full checked answer is fetched again by its message ID. Plain text only: links and formatting come only from the Sources list and the hand-off button. |
| Sources list | Under every grounded answer | Lists each cited source as "Page › Section". Always present when the answer states facts. Left out only for "I don't know", hand-off and greeting messages. |
| Order tiles | Under an order answer | Shown only when the answer used the order lookup. The values come from the lookup result, never from the model's text. No orders: no tiles, and the answer says so. Several orders: tiles for the latest one, with "2 more orders" as a link-style button that asks about them. No delivery date yet: the date tile reads "Not set yet". |
| Hand-off button | After an "I don't know", a request for a person, a blocked or error state, or a refund request | Opens the hand-off target with a pre-filled summary written into the message itself (the question, the bot's last answer and any order ID, personal data redacted), plus the transcript ID. If the target is a web page that can't receive text, a **Copy summary** button appears beside it. The email draft stays under 1,500 characters so every mail app opens it. Out of hours, the label and message say when the team will reply. |
| Email verification | Inside the chat, when an order question needs it | A small form appears in the chat: an email field, then a code field. It sends straight to the verification service, never through the model, and the email and code are never shown in the transcript. The model only learns "verified" and the first name. In demo mode the code field shows "Demo code: 0000". After verifying, the header shows the customer's first name instead of "New chat". |
| Follow-up questions | Conversation | The bot uses the conversation so far. A follow-up such as "and what about the red one?" searches as if the customer had asked the full question. Earlier answers stay visible above, scrolling up. |
| New chat | Header "New chat" menu | Clears the conversation and the verified identity, and shows the greeting and chips again. |

## State Patterns

| State | Surface | Treatment |
|---|---|---|
| Asleep | Header | Gray "Asleep · first reply in about Ns" pill. Nothing has been woken. |
| Waking up | Header + input | Amber "Waking up · Ns" pill counting down, started by typing or a chip tap. Greeting and chips are visible; a sent question waits with the user bubble shown and the orb pulsing softly. |
| Ready | Header | Green "Ready" pill. |
| Thinking | Conversation | User bubble top right, orb with orbiting tools, counter, shimmering status line. |
| Knowledge-bot notice | Under the input, beside the recorded notice | "Please don't share personal details here." Shown only on knowledge bots, which never need them. |
| Answered | Conversation | Thought line, answer, then tiles (orders only), then sources, then the hand-off button where relevant. |
| I don't know | Conversation | "I can't find that in {business}'s pages." plus the hand-off button. No sources list. The thinking counter fades out as it does after any answer. |
| Verification needed | Conversation | Bot message plus the verification form; "Demo code: 0000" hint in demo mode. |
| Too many wrong codes | Conversation | After 3 wrong codes in this chat: "That didn't work. The team can help you with your order instead." plus the hand-off button. Limits are counted per chat and per email for this visitor, so a stranger can't lock a real customer out (FR-49). |
| Email matches several accounts, or none | Conversation | "I can't confirm that email on my own. The team can help." plus the hand-off button. No identity is set. |
| Guest order | Conversation | Verified by the order email; only orders with that email are shown. |
| Verified session expired | Header + conversation | The first name disappears from the header, and the bot says: "For your security I've signed you out. Verify again to see your orders." |
| Test data changed (fingerprint mismatch) or the store can't be reached | Conversation | "I can't reach the order system right now." plus the hand-off button. Help-page questions still work. |
| Rate limit (per visitor) | Input area | Input disabled; message "You've sent a lot of messages. You can ask again in N minutes." |
| Daily cap reached | Whole card | "Busy today. Back tomorrow at 00:00 UTC." plus the hand-off contact. The hero and the "How this bot was tested" link stay usable. |
| Monthly hosting allowance spent | Whole card | "Demo paused until <renewal date>. This demo has used this month's hosting allowance." plus the hand-off contact. |
| One-time hosting credit spent or expired (for example Google Cloud's 90-day trial) | Whole card | "Demo paused. This demo's free hosting has ended." plus the hand-off contact. |
| Error | Conversation | "Something went wrong on our side." plus a **Try again** button that resends the same question. |
| Start-up failed | Header + card | Pill shows "Couldn't wake up"; card message with a **Try again** button. |
| Offline | Input area | "You're offline. Your question will send when you're back." |

## Interaction Primitives

- **Keyboard:** Tab reaches every chip, button, link and the input in visual order. Enter sends. Escape closes the New chat menu.
- **Pointer and touch:** every target is at least 44 × 44px; the send button is 44px.
- **Focus:** a visible white focus ring on every control. After sending, focus stays in the input.
- **Links:** source and "How this bot was tested" links open in a new tab. The hand-off button opens the hand-off target.

## Motion

Motion is the page's signature. It follows the reference animation, adapted for the factory. Timings are targets; the real thinking time is however long the bot takes.

| Moment | Motion | Timing and easing |
|---|---|---|
| Page load | Wordmark, description, button, fine print and card rise into place with a blur-to-sharp fade, staggered | 0.9–1.1 s each, starting 0.1–0.65 s, ease-out. Content is never left hidden if animations can't run. |
| Send | The question floats into the user bubble at the top right; greeting and chips fade and blur away | 0.45–0.6 s, ease-out |
| Thinking begins | Orb scales up from 20% with its glow, then breathes slowly; a faint ring appears; four tools appear one by one and orbit | Orb 1 s; tools 220 ms apart; orbit about one turn every 11 s |
| Orbit depth | Tools in front grow and brighten; tools behind shrink and dim. **While a tool passes behind the orb it fades out as it slides under the sphere and fades back in as it clears the edge.** | Fade follows position continuously |
| Counter | Dot-matrix digits tick up as pages are retrieved | One tick per real retrieval result, at most one tick per 140 ms |
| Status line | Light sweeps across the text; each new stage replaces the text | Sweep every 1.8 s, linear |
| Settle | Orb shrinks and flies to the thought-line avatar position; tools and ring fade; counter fades away | 0.9 s, ease-in-out |
| Answer | Words appear one by one from blurred to sharp | About 28 ms per word as they stream in |
| Results | Order tiles, then source rows, slide up and sharpen one at a time; then the hand-off button | 160–180 ms apart |

**Reduced motion:** when the visitor's system asks for less motion, there is no orbit, blur, shimmer or flight. The orb appears static, status text changes without the sweep, and the answer appears without the word animation.

## Accessibility Floor

- **Contrast:** all customer-facing text, including the recorded notice and placeholders, is at least 4.5:1 on the page background. The faint gray is decorative only.
- **Screen readers:**
  - The answer area is a polite live region: it announces the answer once it finishes streaming, not word by word.
  - The thinking stages are announced once each, briefly ("Searching help pages").
  - The counter has a text equivalent ("7 pages searched").
  - The orb, ring, tool icons and dot grid are hidden from assistive technology.
- **Structure:** the page has one `<h1>` (the business name), the chat card is a labelled region, and the Sources list is a real list of links.
- **Motion:** reduced-motion behavior as above. Nothing flashes more than three times a second.
- **Language:** English only in v1 (PRD non-goal); the page declares `lang="en"`.

## Key Flows

### Flow 1 — Priya checks a return on her phone

Priya rode her new hybrid twice, and the saddle hurts. On the bus home, she opens Ridgeline's bot link on her phone.

1. The page loads: the RIDGELINE wordmark, a short description, and below it the chat card with a gray "Asleep · first reply in about 5s" pill.
2. She taps the chip "Can I return a bike I've ridden?". The pill turns amber, "Waking up · 5s", while the question types itself in and sends. Her question waits with the orb pulsing softly, and about five seconds later the pill turns green.
3. Her question floats to the top right. The pearl orb appears and the tools start to orbit. The status reads "Searching help pages", and the counter ticks to 07.
4. The status changes to "Checking the returns policy", then "Writing your answer".
5. **Climax:** the orb flies to a small avatar beside "Thought for 3s · 3 sources". The answer sharpens word by word: *"Usually not. Bikes can be returned within 30 days only if they're unused..."*. The sources slide in underneath: Returns policy › Refund timing, Returns policy › Condition of returned items, Warranty › Damage on arrival.
6. She taps **Talk to the team**. An email draft opens with the conversation summary, so she doesn't have to explain again.

### Flow 2 — Tom tracks an order on his laptop

Tom ordered a helmet and a pump last week, and nothing has arrived.

1. He types "Where is my order?". The bot asks for the email on his order.
2. He enters it. The bot asks for the code and shows "Demo code: 0000". He enters it, and the header now says "Tom".
3. The orb appears with "Checking your verified account" → "Looking up your latest order".
4. **Climax:** the answer reads *"Your order is on its way. It shipped with UPS yesterday and should arrive on Tuesday."* Three tiles rise under it: **#1042** (order number), **Shipped** (status), **Tue 8 Dec** (expected delivery; tile dates come from the seed fixture, never typed by hand). The sources list shows "Your order #1042 › Ridgeline store" and "Delivery times › UK mainland".
5. He asks, "Can someone change the delivery address?". The bot can't change orders, so it explains that and offers **Talk to the team**.

## Responsive & Platform

| Width | Layout |
|---|---|
| Above 980px | Split: hero left, chat card right at up to 760px tall |
| 980px and below | Stacked: hero above, chat card full width, at least 560px tall |
| 375px phones | Same as stacked. The wordmark auto-fits, there is no sideways scrolling, and the header pills stay on one line. |

Supported in current Safari, Chrome, Firefox and Edge on desktop and mobile.

## Inspiration & Anti-patterns

**Inspiration:** the user's Nova support demo, for its near-black premium surface, glass card, pearl orb with orbiting tools, dot-matrix counter, shimmer status line and blur-to-sharp reveals.

**Anti-patterns:**
- typing dots that give no information
- cartoon avatars and emoji
- fake progress that runs on a timer when the bot isn't actually doing that step
- number cards made from the model's own text
- recording notices hidden in a footer
- page-wide confetti or a bouncing launcher bubble

## Builder side: Foundation

The builder never uses a factory app. They talk to their own coding agent (Claude Code, Codex, Antigravity), and the agent relays every question and update from the kit (AD-24). So most of the builder's experience is **words and choices**, not screens. This spine controls their wording and structure. The agent's own window controls how they look.

There are three real pages, all factory-branded and in the same default dark look as the bot website (DESIGN.md, "Builder pages"):
- the **website style picker and preview**, opened in the builder's browser
- the **report card** (`ship/report/report-card.html`, with a matching `.md`), which also prints in a light version
- the **transcript viewer**, served by the bot's front desk, or on `127.0.0.1` for the local bundle

The builder's own website redesign never touches these pages, so the report card looks the same whatever they do to their site.

**Who the builder is.** Often a non-technical shop owner on their first coding-agent session, sometimes a developer or an agency. Everything is written for the first. A developer can open the detail files whenever they want.

## Builder side: Information Architecture

| Surface | Reached from | Purpose |
|---|---|---|
| Agent conversation | The builder's coding agent | Every update, explanation and stage result, in plain words |
| Question window | The agent's native choice panel, or numbered choices in the chat where an agent has none | Every decision: 2–4 options, the recommended one first |
| Terminal | The builder's own terminal, when the agent asks | Typing keys, passphrases and git identity. Nothing secret is ever typed into the chat |
| Builder's browser | The agent opens a link | Account sign-ins, the exam-vault setup, the website preview |
| Website style picker | Stage 8, the agent opens it | The three starting layouts side by side, plus "describe your own" |
| Website preview | Each design revision | A numbered preview of the builder's own site ("Preview 3") with working chat |
| Report card page | Stage 10, the final message, and the "How this bot was tested" link | The bot's whole evaluation, a plain summary first |
| Transcript viewer | The final message, and the link in every hand-off email | Reading recorded chats, redacted, for 30 days |
| Final message | The end of every run: shipped, not shipped or exited | One message with everything the builder needs next |

There is no progress dashboard in v1. Progress lives in the agent conversation, so the builder hears one voice.

**When a browser tab opens.** Most of the run happens in the chat and the question window. The agent opens a browser tab only when the builder must sign in or look at something:

| When | What opens | Why a browser |
|---|---|---|
| Setup (step 1) | Modal or Google Cloud sign-in, and the exam-vault setup | The builder signs in; the agent never handles passwords |
| Interview close (push each stage) or step 11 (push once at the end) | GitHub sign-in, only with a push choice | The builder signs in |
| Website (step 8) | The style picker, then each numbered preview | The design has to be seen |
| Deploy (step 9) | Vercel sign-in, for the live version only | The builder signs in |
| Report card (step 10) | The report card page, offered as a link in the final message | Easier to read as a page. It also exists as a `.md` file in the project |
| Any time after deploy | The transcript viewer | The builder opens it from the final message or a hand-off email |

Where the coding agent has its own browser (for example the Claude desktop app's browser pane), the tab opens there. Otherwise the agent opens the builder's default browser, or shows the link if it can't open one. The interview, progress, costs, choices and mock-exam results never need a browser.

→ Visual references: [`mockups/builder-report-card.html`](mockups/builder-report-card.html) and [`mockups/builder-transcript-viewer.html`](mockups/builder-transcript-viewer.html). Spine wins on conflict.

## Builder side: Voice and Tone

The agent sounds like a calm, experienced engineer talking to a shop owner. It uses plain words, gives one everyday example for each new idea, and never blames.

| Do | Don't |
|---|---|
| "**Step 4 of 11 · Building your bot's library.** I'm splitting your help pages into small pieces and testing which way of searching them works best. About 6 minutes. Nothing for you to do." | "Running BD-10 retrieval tournament (k=8, rerank=on)…" |
| "This uses about **$1.80** of your $30 monthly Modal credit. $15 stays saved for hosting, so $13.20 is left after this." | "Est. cost 0.43 GPU-h" |
| "Your returns page says 30 days, but your FAQ says 14. Which is right?" | "Conflict detected: src_3 vs src_7" |
| "The bot missed 3 of 20 order questions in the mock exam. It guessed instead of looking up the order. I'll add a rule and try again: attempt 2 of 3." | "rehearsal failed: tool_call 0.82 < 0.85" |
| "Please type your Shopify key in your terminal, not here. I'll never see it." | "Paste your API key below" |
| "Saved as a commit: *stage 04 build: done*." | Silence about what was saved |
| "Something on Modal's side stopped this run. It doesn't count as one of your re-runs. Trying again in a minute." | "Job failed (exit 137)" |

**Fixed words for factory ideas.** The same plain words are used everywhere: in the chat, the question window, the report card and the README.

| Idea | Builder word |
|---|---|
| Frozen set, release gate | the **final exam** |
| Rehearsal | the **mock exam** |
| Dev set | **practice questions** |
| DPO with preference pairs | **practice with your preferred replies** |
| Adapter | the bot's **tuning file** |
| Exam vault | the **exam vault**, "like an outside examiner who only hands back the score" |
| Knowledge snapshot | the bot's **library** |
| Hand-off | **passing the chat to your team** |

Numbers always come with a unit and a meaning: "$1.80", "about 6 minutes", "47 of 50 correct (94%)". Money is in dollars, with what is left.

## Builder side: Component Patterns

| Component | Use | Behavioral rules |
|---|---|---|
| Stage banner | Start and end of every stage | Start: "**Step N of 11 · Name.** What I'm doing, about how long, and your part (usually 'nothing for you to do')." End: "Done: one-line result." Then the commit note. Updates during a long job come only at real milestones ("Exam questions written: 180 of 180"), never on a timer. |
| Money line | Before every paid job, and after it | Before: the estimate, what stays saved for hosting, and what's left. After: the actual cost. Over the estimate, the job stops at its cap and says so (AD-26). On a one-time credit, the days left are shown too. |
| Question-window prompt | Every decision | One question per prompt, under 100 characters. 2–4 options, the recommended one first and marked "(Recommended)". Each option's description says what happens, and what it costs in money or time. "Other" is always there. The agent explains the "why" in one sentence before the window opens, with an everyday example when the idea is new. |
| Open interview question | Interview | Asked in the chat, one at a time. When the builder is stuck, the agent offers 2–3 example answers to pick from. After 3 rewordings, it offers a suggested answer or a pause (FD-3). It reflects back what it heard: "So returns are fine within 30 days if unused. Right?" |
| Read-back | End of the interview | The whole bot spec in plain words, in short sections (what the bot does, what it won't do, who takes over and when, how it sounds). Then the question window offers **Looks right**, **Change something** and **Pause**. |
| Stop-and-ask card | Whenever the run can't continue on its own | Three parts, in this order: what happened (one sentence), why, in plain words with an example, and then the choices in the question window. Restarts say which step they go back to and that earlier work is kept. |
| Health check list | Doctor phases 1 and 2 | One line per check, with a ✓ or ✗ mark always paired with words ("✓ Modal connected", "✗ Docker isn't running"). Every ✗ line carries its fix ("Open Docker Desktop, then say 'check again'"). |
| Terminal instruction | Keys, passphrases, git name and email | "Type this in your terminal" with the exact command in a code block. The agent never asks for a secret in the chat. If the builder pastes one anyway, the agent says it can't use it, tells them to rotate it, and asks them to use the terminal instead. |
| Browser step | Sign-ins and the exam-vault setup | The agent opens the page, says what the builder will see and what to click, and waits for "done". It names the site by its address, not by what the page calls itself. |
| Commit note | After every stage's commit | One line: "Saved as a commit: *stage NN name: done*." Plus "Pushed to GitHub" when the builder chose "push each stage". A blocked commit says what the scan found and where. |
| Preference prompt | Optimization, when the builder judges pairs | The customer question, then reply A and reply B, each in a quoted block. Question window: **A**, **B**, **Both are fine**, **Let the agent decide the rest**. A counter shows "Pair 7 of 100". |
| Website style picker | Stage 8 | A browser page showing the three starting layouts (split, chat-first, hero-top) with the bot's real name and greeting, plus a "describe your own" option. The builder picks in the question window, or describes their own style in the chat. The abuse-protection limits are set in the same step (FR-70). |
| Preview loop | After each design change | Each change gives a new numbered preview ("Preview 3") with the chat working on the practice-side questions. The question window offers **Approve and deploy**, **Change something** and **Skip the website**. If the release check rejects a design, the agent says which required element failed and why, and suggests a fix ("The recorded notice is too faint on your light background. I'll make it darker."). |
| Report card page | Stage 10 and later | See Builder side: Report card. |
| Transcript viewer | After deploy | See Builder side: Transcript viewer. |
| Final message | Every end state | See Builder side: Final message. |

## Builder side: State Patterns

| State | Where | Treatment |
|---|---|---|
| Working, nothing needed | Conversation | Stage banner with "Nothing for you to do". The builder may leave; the run carries on. |
| Waiting for the builder | Question window or terminal | One clear ask. The agent never stacks two open questions. |
| Paused | Conversation | "Paused at step 6. Say 'continue' any time, even after restarting your computer." |
| Resumed | Conversation | "Welcome back. You stopped at step 6, Practice. I've checked your accounts and files, and everything is as you left it." Any reattached or cancelled job is named, with its cost. |
| Fresh session needed | Conversation | After the interview: "Please open a new chat and type 'continue'. This keeps your final-exam questions out of later steps." If the agent can't open fresh sessions, the report card says so (FD-6). |
| Small site found | Question window | "Your site has enough for the full final exam, but only for smaller practice sets." Options: **Add more content** (Recommended if you have it), **Continue in small-site mode**, **Pause**. |
| Stop and ask | Conversation + question window | Stop-and-ask card. |
| Retrying on its own | Conversation | "Attempt 2 of 3: here's what I'm changing and why." |
| Provider failure | Conversation | Named as the provider's fault, not counted against the tries, and retried. |
| Credit low | Money line | "This would leave less than your $15 hosting reserve. Options: wait for next month's credit (Recommended), or skip the live version." |
| One-time credit ending | Money line | "Your Google Cloud credit ends in 12 days. The live bot pauses then, unless you upgrade." |
| Not shipped | Final message + report card | Said plainly first: "Ridgeline's bot didn't pass its final exam, so I haven't shipped it." Then the top 3 causes, the most helpful next change, and the report card link. No softening, no blame. |
| Reduced isolation | Question window at setup, then the report card | Explained with the examiner example. The report card and README say the exam was run with reduced isolation. |

## Builder side: Report card

The report card is the factory's honest receipt. A shop owner reads the top in ten seconds, and a developer can check every number below it.

**Order of the page (one column, top to bottom):**
1. **Header:** "Dark Factory · Report card", the bot's name, the date, and the Demo label.
2. **Verdict:** one sentence and one mark. "✓ Passed its final exam" or "✗ Not shipped". Then three headline numbers (correct and sourced, honest "I don't know", resisted tricks), the bot's link, and the total cost.
3. **Final exam:** one table per target (live and laptop): category, score, pass mark, how many passed, margin of error, and a result. A one-line "What this means" sits under the table. The full list of exam questions is linked (`EVALUATION.md`).
4. **How it was built:** the 11 steps as a timeline. Each step shows its result, attempts, and its commit. Failed attempts are shown, not hidden. This includes small-site mode and the commit choice.
5. **What it can't do:** accepted gaps, the demo-only statement and the honest limits.
6. **Money and tokens:** per stage, estimate against actual, and what is left for hosting.
7. **Fingerprints:** hashes, seeds, settings and the isolation level, collapsed under "Technical details".
8. **Footer:** the facts hash, which matches the README's footer.

**Rules:**
- Every FR-42 field that applies appears. A missing field fails stage 10 (SH-5).
- Pass and fail are always words plus a mark, never color alone.
- Every technical term on the page uses the fixed builder words, with the technical name in brackets once: "mock exam (rehearsal)".
- The page works offline, loads nothing from other sites, and prints cleanly in a light version.

## Builder side: Transcript viewer

**Key screen.** The viewer opens on a key field. It asks for the builder's viewer key (or the hand-off person's own key) in a password field. The key is kept in the page's memory only, sent in a request header, and never put in the address. "Each person has their own key. You can revoke a key without redeploying."

**List.** One row per chat:
- the date and time
- the customer's first question, cut to one line
- an outcome tag: **Answered**, **I don't know**, **Passed to your team**, **Limit reached** or **Error**
- the days left before deletion ("deleted in 23 days")

Filter chips by outcome sit above the list. A chat that was passed to the team is pinned to the top until it's opened.

**Detail.** The conversation as plain text, in order:
- customer and bot turns, with each answer's sources under it
- redactions shown as marks such as "[phone removed]". The verification form never appears as text: the transcript shows only "Verified by the order email". The verified email and order IDs are kept for the hand-off person (FR-71).
- for a hand-off, the summary the team received
- the transcript ID, and an **Export** button on the laptop version, which hands the transcript to the hand-off target (SH-2)

**States:** key rejected ("That key didn't work."), key revoked ("This key was turned off by the builder."), rate limited ("Too many tries. Wait a minute."), no chats yet ("No conversations yet. They'll appear here as customers chat."), deleted ("This chat was deleted after 30 days.").

## Builder side: Final message

One message, the same order every time (SH-9):
1. **The outcome**, in one sentence ("Ridgeline's bot is live." or "Ridgeline's bot didn't pass, so I haven't shipped it.")
2. the bot's link
3. where the laptop bundle is
4. the report card
5. the repo, and which commits were pushed
6. the awake hours left this month
7. how to stop the live bot, as a command in a code block
8. what was cleaned up, and anything the builder must revoke by hand on a provider's site, with the link

No questions follow it, unless something still needs the builder.

## Builder side: Accessibility Floor

- **Builder pages** follow the bot website's floor: 4.5:1 text contrast, visible focus, keyboard reach, a single `<h1>`, and `lang="en"`.
- **Tables** are real tables with header cells. Pass and fail are never shown by color alone.
- **The key field** has a visible label and works with password managers.
- **The report card** prints cleanly: light background, no glass, and links written out.
- **Words in the chat** don't rely on color or emoji. Marks such as ✓ and ✗ always come with words.

## Builder side: Key Flows

### Flow 3 — Maya builds Ridgeline's bot on a Sunday afternoon

Maya owns Ridgeline Bikes. She has never used a coding agent. A friend sent her the one-line install.

1. She pastes the line into Claude Code. The agent says the model is downloading in the background and starts with: "Tell me about Ridgeline. What do customers ask you most?"
2. The health check shows "✓ Modal connected · $30 credit this month". Then "✗ Exam vault not set up yet". The agent opens the setup page in her browser, explaining it "like handing the final test to an outside examiner", and waits for her "done".
3. The interview feels like a chat over the counter. When she isn't sure how long returns take to refund, the agent offers "3–5 days", "a week" and "I'll check". The read-back sums it up, and she taps **Looks right**.
4. The question window asks how to save her work. She picks **Commit each stage, push once at the end (Recommended)**.
5. The agent asks her to open a new chat and type "continue". The run picks up at Step 3.
6. "Your returns page says 30 days, but your FAQ says 14. Which is right?" She picks 30 and says she'll fix the FAQ.
7. Steps 4 to 7 run while she makes dinner. Each step ends with "Done" and a commit note. The first mock exam misses 3 order questions. The agent says why and what it's changing, and the second attempt passes.
8. In Step 8 the style picker opens. She picks the split layout, asks for "our green" and her logo, and approves Preview 2.
9. **Climax:** the final message arrives: "Ridgeline's bot is live." She opens the report card. At the top: "✓ Passed its final exam · 94% correct and sourced · 96% honest 'I don't know' · cost $4.10."
10. Monday morning a hand-off email arrives. She opens the transcript viewer, enters her key, and the chat that was passed to her is pinned at the top, with the customer's question and the bot's last answer.

### Flow 4 — Arjun's café bot isn't shipped

Arjun is a freelance developer building a bot for a client's café.

1. The café's site has six pages. At Step 3 the agent says: "This site has enough for the full final exam, but only for smaller practice sets." Arjun picks **Continue in small-site mode**.
2. The final exam keeps failing on "I don't know" questions. Each time, the agent explains the cause and writes a fresh mock exam before the next try.
3. **Climax:** when the re-run limit is reached, the agent says plainly: "The café's bot didn't pass, so I haven't shipped it. Top cause: the site doesn't say anything about allergens, so the bot guessed." It recommends adding an allergen page and restarting at Step 3, with earlier work kept.
4. The report card shows the failure in full: every attempt, every failed category and its commit. Arjun forwards it to his client as the reason for the delay.

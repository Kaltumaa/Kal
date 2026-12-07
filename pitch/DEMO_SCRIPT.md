# TALO live demo script: built to answer the judges' questions

**Where it goes:** right after **slide 3 (The solution)**, before **slide 4 (How it works)**.
Slide 3 introduces the farmer and the officer, the demo shows them for real, and slide 4 becomes "what you just saw".

Every step answers a question from the judging sheet, shown on screen, not just said.

## The whole 5 minutes (8 slides + demo)

| Time | What | Who |
|---|---|---|
| 0:00–0:15 | Mama Wanjiru opener (no slide yet) | Speaker |
| 0:15–0:35 | Slide 1 · The problem | Speaker |
| 0:35–0:50 | Slide 2 · Why now | Speaker |
| 0:50–1:10 | Slide 3 · The solution → "Let me show you." | Speaker |
| **1:10–3:10** | **LIVE DEMO (2 minutes)** | Clicker + speaker |
| 3:10–3:25 | Slide 4 · How it works: "What you just saw…" | Speaker |
| 3:25–3:45 | Slide 5 · Phones and lead farmers | Speaker |
| 3:45–4:15 | Slide 6 · Business model | Speaker |
| 4:15–4:40 | Slide 7 · The ask | Speaker |
| 4:40–5:00 | Slide 8 · Mama Wanjiru's next morning. Asante. | Speaker |

**Two people:** one person clicks, one person talks. The talker never touches the laptop.

---

## 15 minutes before you go on (not on stage)

An AI draft takes **about 6 minutes** on our server, so prepare it first.

1. Open **https://talo.52-45-15-139.sslip.io** in Chrome, signed in as the **officer** (`data/my_logins.md`). Zoom to 125%. Collapse the sidebar (the « arrow).
2. **Review queue → One farm → Grace Wanjiku (HH-DS-003) → Draft advice.** Wait ~6 minutes. A pop-up shows its tokens when it is ready. **Don't sign it.**
3. Open **Live demo** (second item in the menu). Under *Setup*, check the farmer is **Grace Wanjiku**. Click through steps 1–7 once, then press **Back** to step 1.
4. Optional second tab: **simulator.africastalking.com** with a phone on **+254700000003**, to show the SMS landing.
5. Turn off notifications, close everything else, plug in the charger.

---

## On stage: the Live demo page (2 minutes)

Everything happens on **one page**. The clicker presses **Next**; the speaker reads the yellow **Say** box, which is on screen. Each step's headline is the judges' own question.

| Step | On screen (live) | Judge question it answers | Time |
|---|---|---|---|
| 1 · Meet the farmer | Grace's farm: crop, ward, basic phone, no internet | Named user | 10 s |
| 2 · AI gathers facts | The numbered list of tools the agent chose, in order; the token line; "Decision: HOLD, made by the farming rule" | Agent chains several tools; why an agent; tokens per answer | 25 s |
| 3 · Officer signs | The message, the citation and the officer's name → **Sign and send to Grace** (pressed live) | Human approval of consequential actions | 15 s |
| 4 · Farmer's phone | A phone with Grace's SMS, sent through Africa's Talking (test mode) | Live end-to-end, two or more tools; basic phones | 10 s |
| 5 · What it cost | Tokens, AI calls, time, KES for that exact advice, with the working | Tokens per answer; cost per outcome | 20 s |
| 6 · What's real | Every system called live: Live / test mode / simulated / planned | Integration map | 15 s |
| 7 · Your turn | **Turn the laptop round.** Judges tap a message (or type one, or try to trick it); the reply appears at once, with the WhatsApp phone | Unscripted input; safety | 25 s |

Then back to the slides: **slide 4**, "What you just saw…"

**Running out of time?** Do 2, 3, 5 and 6.

**M-Pesa (if asked "who pays?")**: switch to the institution's private window → *Farmers & payment* → M-Pesa with **254708374149** (see the cheat sheet).

---

## In Q&A: "Show me…" cheat sheet

| Judge asks | Click | Say |
|---|---|---|
| "What's live and what's simulated?" | **AI assurance → What is connected right now → Check again** | "We just called every system. Here's the answer, live." |
| "Tool-call log for that run?" | **Activity log** → Grace's run → *Technical details* | "Inputs, outputs, tokens and time for every call." |
| "How many tokens, what did it cost?" | **AI assurance → What one advice cost** | Read the four numbers and the table. |
| "Average and worst case?" | **AI assurance → Tokens per answer** (average and max across all runs) | "Average and worst, from every run on this server." |
| "Where else does it use AI, and how much?" | **AI assurance → Every place TALO calls an AI** | "Advice agent, photo check, voice-call script, Kiswahili translation: each with its calls, failures and tokens, counted by the model itself. Each screen with AI output shows its own count: Review queue, Verify photos, Activity log." |
| "What if a tool times out?" | **AI assurance → Recovered from failures**; **Sent messages → Manual backup form** | "Weather fails over to the second source, then the last good forecast. If the database fails, officers get a paper-form backup. Each recovery is logged. We test this in our evaluation, task 8." |
| "Which actions need approval?" | **AI assurance → Human in charge** | "Sending advice, confirming a pest report, verifying a photo, closing an escalation. The database refuses anything unsigned." |
| "Where are the keys?" | No click | "Only on our server, never in the browser. Payment callbacks must carry a secret token, or they're refused." |
| "Is this a wrapper around ChatGPT?" | **AI assurance → Checks itself** (model vs rules) | "No. It's our own open model on our own server, it calls tools step by step, the rules can overrule it, and it says when it's unsure." |
| "Can it check a photo?" | **Verify photos** → photo #1 (corn rust) | "The small local AI said insects. Our own trained classifiers said rust, 88% and 91%. The officer sees both and decides." |
| "Try it on my farm" | **Farms → Draft new advice** | "This takes about 6 minutes on our server, so we'll come back to it." Show its receipt at the end. |
| "What happens over SMS only?" | **Phone calls**, **Sent messages** | "Signed advice goes by SMS, or a Kiswahili voice call (simulated today). The farmer presses 1 or 2." |

---

## Do

- Say **"test mode"** for SMS and M-Pesa, and **"simulated"** for WhatsApp and voice, out loud, every time.
- Read numbers **off the screen**, never from memory.
- Keep talking while the clicker clicks; never leave the room in silence.

## Don't

- **Don't start a new draft and wait for it on stage.** It takes about 6 minutes.
- Don't sign the prepared draft before the demo.
- Don't use a real phone number for M-Pesa. Only **254708374149**.
- Don't say the AI "diagnoses" or "decides". Say: it gathers the facts, the rules decide, the officer signs.
- Don't quote PlantVillage's 99.5% as field accuracy (it's from lab photos). For field photos, the honest figure is PlantDoc's 65.7%.
- Don't play a recording. The rules count that as a red flag.
- Don't restart anything (`make stop`, `make run`) during the pitch.

## Backup plan: if something breaks

| Problem | What to do and say |
|---|---|
| The website won't load | Switch to the laptop copy (`make run` beforehand, signed in, on `http://127.0.0.1:8501`): "Let me switch to our local copy." |
| The draft isn't ready | **AI assurance → What one advice cost**, pick the earlier run (rehearsal), and walk its receipt and Activity log: "It's still working. Here's a full run from earlier, every step recorded." |
| The SMS doesn't show | **Sent messages**: "It's recorded and retried. A failed send never undoes the officer's signature." |
| The live check shows something **Failed now** | Say it: "That's the honest live answer: that service is down right now, and the app falls back." Judges reward honesty. |
| M-Pesa fails | "It's a test system; the failure is recorded." Move on. |
| The AI is down | The app writes a template message instead. Show it: "If the AI fails, it falls back safely and says so." |

---

## Rehearsal result (16 Nov, on the server)

Weather ✓ · AI draft ✓ (5 min 43 s) · officer signs ✓ · SMS sent through Africa's Talking ✓ · farmer's WhatsApp reply answered instantly ✓ · M-Pesa request ✓, with Safaricom's reply received ✓ ("no response from user", expected for the test number).
Receipt for that run: **29,361 tokens, 10 AI calls, 11 tool calls, 5.7 min, $0.041 (KES 5.30)** = server time $0.029 + SMS KES 1.60. At pilot volume: about **$0.12 (KES 16)** per advisory.

## Small fixes to your 8-slide deck before the pitch

1. **Slide 4** still says **"Live demo →"**, but the demo now comes before it. Change it to "What you just saw", or delete it.
2. **Slide 6:** "KES 22.34 cost to serve · 55% margin" and the revenue chart can't be traced to our records. The receipt on screen says **about KES 16 per advice at pilot volume**. If asked, use that number.
3. **Slide 7:** "600k farmers in months 7–12" and "1.8M farmers, ~KES 492M profit" are targets, not results. Call them that.
4. **Slide 2:** the typos "framers" and "Farmring", "each years", and the source "Kamwoyka Times".
5. **Slide 5:** "Famer", "intergrated". **Slide 7:** "A access".

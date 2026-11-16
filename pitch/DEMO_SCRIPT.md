# TALO live demo script

**Where it goes:** right after **slide 3 (The solution)**, before **slide 4 (How it works)**.
Slide 3 introduces the farmer and the officer, the demo shows them for real, and slide 4 becomes "what you just saw".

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

Getting an AI draft ready takes **about 6 minutes** (rehearsed on the server on 16 Nov: 5 min 43 s for Grace), so start it before the pitch.

**Rehearsal result (16 Nov, on the server):** weather ✓ · AI draft ✓ (5 min 43 s) · officer signs ✓ · SMS sent through Africa's Talking ✓ · farmer's WhatsApp reply answered instantly ✓ · M-Pesa request ✓, with Safaricom's reply received ✓ ("no response from user", expected for the test number). Report: `evals/results/e2e-20261116T233207.md` on the server.

1. Open **https://talo.52-45-15-139.sslip.io** in Chrome. Zoom to 125%.
2. **Tab 1, officer:** sign in with the **officer** account from `data/my_logins.md` on the laptop.
3. Go to **Farms** → choose **Grace Wanjiku (HH-DS-003, Mutuini)** → click **Draft new advice for this farm**. Leave it running.
4. **Tab 2, institution:** sign in with the **institution** account from `data/my_logins.md` (use a second browser profile or a private window, so the two sign-ins don't clash). Open the payments section on **My officers**.
5. **Tab 3:** open **simulator.africastalking.com** and launch a phone with **+254700000003** (Grace's number) so her SMS appears there.
6. After ~8 minutes, check **Review queue**: Grace's draft should be waiting to be signed. **Don't sign it yet.**
7. Turn off notifications. Close every other tab. Plug in the charger.
8. Put tab 1 on the **Dashboard**. Hide the slides, ready to switch with one key.

If the draft is not in the Review queue by the time you go on, use the backup plan at the bottom.

---

## On stage: click, then say (2 minutes)

| # | Clicker does | Speaker says (plain words) | Time |
|---|---|---|---|
| 1 | Show **Dashboard** | "This is the officer's Monday morning. Every ward on one screen, and the farms in most danger are at the top." | 15 s |
| 2 | **Review queue** → open **Grace Wanjiku** | "This is Grace. She has a basic phone, no internet. She reported holes in her young maize leaves. While we were talking, our assistant prepared advice for her." | 15 s |
| 3 | Scroll through the evidence: weather, farm history, pests nearby, the rule | "Here's everything it checked: the rain forecast from two weather services, her farm's history, pests reported nearby. And here's the farming rule that decided. The AI gathered the facts; the rule made the call." | 20 s |
| 4 | **Activity log** → filter to this run | "And here is every single step it took, recorded. If a weather service goes down, it switches to a backup and writes it here. Nothing is hidden." | 15 s |
| 5 | Back to the draft → type the officer's **full name, exactly as on their account** + the suggested citation → **Sign** | "Now the officer reads it, and signs with her own name. Until this moment, nothing could be sent." | 15 s |
| 6 | **Sent messages**, then the **Africa's Talking simulator** tab | "And Grace's SMS just went out, through the real SMS system, in test mode. On a basic phone. No internet needed." | 15 s |
| 7 | **Institution tab** → pay by M-Pesa, phone **254708374149** | "And this is how the county pays us: M-Pesa. The real system, in test mode, so no real money moves. This is Safaricom's test number, with no phone behind it to type a PIN. In about 30 seconds Safaricom's server answers ours: 'no response from user'. That answer coming back is the real connection working." | 15 s |
| 8 | **Sent messages** → WhatsApp → **Try it as a farmer** (phone +254700000003) → turn the laptop to the judges | "Would you like to try? Type what a farmer would send, like 'LOG WEEDING', or try to trick it. It answers straight away. This one is WhatsApp in test mode." | 10 s |

Then switch back to the slides: **slide 4**, "What you just saw…"

---

## Do

- Say **"test mode"** for SMS and M-Pesa, out loud, every time. Judges reward honesty.
- Let the screen show the numbers (steps, tokens, time); read them off the screen.
- Keep talking while the clicker clicks; never let the room sit in silence.
- If a judge asks for a new farm: start a draft, say "this takes about 8 minutes on our current server, we'll show you after", and come back to it in Q&A.

## Don't

- **Don't start a new draft and wait for it on stage.** It takes about 8 minutes.
- Don't sign the prepared draft before the demo.
- Don't use a real phone number for M-Pesa. Only **254708374149**.
- Don't say the AI "diagnoses" or "decides". Say: "it gathers the facts, the rules decide, the officer signs".
- Don't quote PlantVillage's 99.5% as field accuracy: that is on lab photos. On real field photos, PlantDoc's test score is 65.7%.
- Don't play a recording. The rules count that as a red flag.
- Don't restart anything (`make stop`, `make run`) during the pitch.

## Backup plan: if something breaks

| Problem | What to do and say |
|---|---|
| The website won't load | Switch to the laptop copy (`make run` beforehand, signed in, on `http://127.0.0.1:8501`). Say: "Let me switch to our local copy." |
| The draft isn't ready | Open the **Activity log** of the earlier run and walk through its steps instead. Say: "It's still working. Here's a run from earlier today, every step recorded." |
| The SMS doesn't show | Open **Sent messages**: "It's recorded and retried. A failed send never undoes the officer's signature." |
| M-Pesa fails | "It's a test system; the failure is recorded." Move on. |
| The AI is down | The app writes a template message instead. Show it: "If the AI fails, it falls back safely and says so." |
| Running out of time | Skip steps 7 and 8. Steps 1, 3, 5 and 6 matter most: the evidence, the signature, the SMS. |

---

## Small fixes to your 8-slide deck before the pitch

The judges could catch these. Your call:

1. **Slide 4** still says **"Live demo →"** at the bottom right, but the demo now comes *before* it. Change it to "What you just saw", or delete it.
2. **Slide 6:** "KES 22.34 cost to serve · 55% margin" and the revenue chart (KES 900M in Year 3) can't be traced to our records. Our measured cost is **about KES 16 per advice**, with a loss at pilot size on the current server. If asked, say the measured number.
3. **Slide 7:** "600k farmers in months 7–12" and "1.8M farmers, ~KES 492M profit in Year 3" are bold claims with no evidence yet. Be ready to call them targets, not results.
4. **Slide 2:** the typos "framers" and "Farmring", "each years", and the source "Kamwoyka Times", which judges may not be able to check.
5. **Slide 3:** "Scan built on open PlantVillage data" is now true: our own PlantVillage and PlantDoc models are connected to the photo check, as a second opinion for the officer (it never decides). Optional demo moment: open **Verify photos** → photo #1 (corn rust). The small local AI said "insects"; our classifier said Common rust 88% / 91%. The officer sees both and decides.
6. **Slide 5:** typos "Famer" and "intergrated". **Slide 7:** "A access".

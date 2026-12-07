"""AI assurance: how the agent is kept safe, honest and supervised, with live numbers from the audit trail."""
from __future__ import annotations

import streamlit as st

import api_client as api
import auth
import ui

auth.require("extension_officer", "institution")
ui.header("AI assurance", "How TALO's AI is kept safe, honest and supervised, counted from what actually happened.")
try:
    a = api.assurance()
except api.ApiError as exc:
    st.error(str(exc.detail))
    st.stop()

STATE = {"LIVE": ("Live", "green"), "SANDBOX": ("Live · test mode", "orange"),
         "SIMULATED": ("Simulated", "gray"), "FAILED": ("Failed now", "red"), "PLANNED": ("Planned", "violet")}

with ui.section():
    top = st.columns([3, 1], vertical_alignment="bottom")
    top[0].subheader("What is connected right now")
    refresh = top[1].button("Check again", icon=":material/refresh:", width="stretch",
                            help="Makes one harmless real call to every system (about 10 seconds)")
    try:
        im = api.integration_map(refresh)
        for r in im["systems"]:
            label, colour = STATE.get(r["state"], (r["state"], "gray"))
            c1, c2, c3 = st.columns([1.3, 1.6, 3.4], vertical_alignment="center")
            c1.markdown(f"**{r['name']}**")
            c2.markdown(f":{colour}-badge[{label}]")
            c3.caption(f"{r['purpose']} · {r['detail']}")
        st.caption(f"Checked {im['checked_at'][11:16]} by calling each system once. Live = real service; "
                   "test mode = the real service on a test account (no real money or messages); simulated = our code "
                   "is written but no keys yet; planned = not built.")
    except api.ApiError as exc:
        st.warning(f"Live check unavailable: {exc.detail}")

try:
    rc = api.run_receipt(st.session_state.get("receipt_run"))
except api.ApiError as exc:
    rc = {"runs": [], "receipt": None, "recoveries": []}
    st.warning(f"Run receipt unavailable: {exc.detail}")
with ui.section():
    st.subheader("What one advice cost: the run you just watched")
    runs = rc["runs"]
    if runs:
        opts = {r["run_id"]: f"{ui.farm_label(r['household_id'])} · {r['status'].replace('_', ' ').lower()} · "
                             f"{r['created_at'][11:16]}" for r in runs}
        cur = st.session_state.get("receipt_run") or runs[0]["run_id"]
        pick = st.selectbox("Run", list(opts), index=list(opts).index(cur) if cur in opts else 0,
                            format_func=opts.get, label_visibility="collapsed")
        if pick != cur:
            st.session_state["receipt_run"] = pick
            st.rerun()
    r = rc["receipt"]
    if not r:
        st.info("No AI run yet. Draft advice from Farms and its receipt appears here.", icon=":material/receipt:")
    else:
        m = st.columns(4)
        m[0].metric("Tokens", f"{r['tokens']:,}", help="Prompt + answer tokens counted by the model for this run")
        m[1].metric("AI model calls", r["model_calls"], delta=f"{r['tool_calls']} tool calls", delta_color="off",
                    help="Calls the model answered. "
                         + (f"{r['failed_model_calls']} failed and used the fallback (0 tokens)."
                            if r.get("failed_model_calls") else "None failed."))
        m[2].metric("Time", f"{r['seconds'] / 60:.1f} min", delta=f"model {r['model_seconds'] / 60:.1f} min",
                    delta_color="off")
        m[3].metric("Cost of this run", f"${r['total_usd']:.3f}", delta=f"KES {r['total_kes']:.2f}", delta_color="off")
        st.dataframe([{"Item": x["item"], "How it is worked out": x["how"], "USD": f"${x['usd']:.4f}"}
                      for x in r["lines"]], hide_index=True, width="stretch")
        st.caption(r["pilot_note"].replace("$", r"\$") + f" Run {r['run_id']}: every step is in the Activity log.")

with ui.section():
    st.subheader("Every place TALO calls an AI")
    try:
        feats = api.ai_usage()["features"]
    except api.ApiError:
        feats = []
    if feats:
        st.dataframe([{"Where the AI is used": f["feature"], "Times used": f["runs"], "AI calls": f["calls"],
                       "Failed (fallback)": f["failed"], "Tokens, total": f"{f['tokens']:,}",
                       "Tokens per use": f"{f['avg_tokens']:,}", "Most in one use": f"{f['max_tokens']:,}",
                       "Model": ", ".join(f["models"]) or "—"} for f in feats], hide_index=True, width="stretch")
        total = sum(f["tokens"] for f in feats)
        st.caption(f"{total:,} tokens in all, each counted by the model itself. A call the AI never answered counts "
                   "as failed with 0 tokens. Every screen that shows AI output shows its own count (Review queue, "
                   "Verify photos, Activity log).")

hg, hon, mv = a["human_gate"], a["honesty"], a["model_vs_rules"]
c = st.columns(4)
c[0].metric("Advice drafts", a["drafts"], help="Every draft the agent has written")
c[1].metric("Sent after an officer signed", f"{hg['sent_with_named_officer']} / {hg['sent']}",
            help="Nothing reaches a farmer without a named officer; the database refuses it")
c[2].metric("Said it was unsure", hon["admitted_uncertainty"] + hon["missing_data_halts"],
            help="Escalated to an officer or halted for missing data instead of guessing")
c[3].metric("Recovered from failures", a["recoveries"]["total"], help="Retries, failovers and fallbacks logged")
if not a["drafts"]:
    st.info("No advice has been drafted on this database yet. Draft advice from the Review queue and these numbers "
            "fill in.", icon=":material/info:")

tk = a["tokens"]
with ui.section():
    st.subheader("Tokens per answer (from the logs)")
    if tk["runs"] and not tk["runs_with_model"]:
        st.warning(f"None of the {tk['runs']} drafts on this computer got an answer from the AI model "
                   f"({tk['model']}), so they were written from the fixed rules and used 0 tokens. Check that Ollama "
                   f"is running and has the model (`ollama pull {tk['model']}`), then draft again.",
                   icon=":material/cloud_off:")
    t = st.columns(4)
    t[0].metric("Model", tk["model"], help="Runs locally in Ollama: no per-token bill")
    t[1].metric("Tokens per answer", f"{tk['avg_tokens']:,}", delta=f"max {tk['max_tokens']:,}", delta_color="off",
                help="Prompt + completion tokens reported by Ollama, summed per agent run")
    t[2].metric("Model calls per answer", tk["avg_model_calls"], delta=f"max {tk['max_model_calls']}",
                delta_color="off")
    t[3].metric("Tool calls per answer", tk["avg_tool_calls"], help="MCP calls: ours and the filesystem server")
    st.caption(f"{tk['runs_with_model']} of {tk['runs']} runs used the model (the rest ran on the fixed rules). "
               "Every call is in the Activity log" + (f"; latest run {tk['latest']}." if tk["latest"] else "."))

left, right = st.columns(2)
with left:
    with ui.section():
        st.subheader("Human in charge")
        st.markdown(f"""
- **{hg['sent_with_named_officer']}** sent, each signed by a named officer citing the draft's own records
- **{hg['rejected_by_officer']}** rejected by an officer; **{hg['waiting_for_officer']}** waiting
- The agent has **no tool that can send**; only an officer's signature releases a message
""")
    with ui.section():
        st.subheader("Honest about what it does not know")
        st.markdown(f"""
- **{hon['admitted_uncertainty']}** drafts where it said *"I may be wrong"* and asked an officer
  (blurry photo, unsure leaf scan, forecasts disagreeing, a past officer correction)
- **{hon['missing_data_halts']}** farms where it stopped because data was missing
- **{hon['learned_from_officer_feedback']}** drafts that took an officer's earlier rejection into account
- Escalations: **{hon['escalations_open']}** open, **{hon['escalations_resolved']}** resolved by an officer
""")
with right:
    with ui.section():
        st.subheader("Checks itself")
        sc = a["self_check"]
        st.markdown(f"""
- Self-check outcomes: **{sc.get('pass', 0)}** passed, **{sc.get('retry', 0)}** retried with fresh evidence,
  **{sc.get('escalate', 0)}** escalated, **{sc.get('downgrade', 0)}** withheld
- AI model vs safety rules: the model agreed **{mv['agreed']}** of **{mv['model_gave_verdict']}** times; the rules
  overruled it **{mv['overruled_by_rules']}** times, and each draft says so
- Every draft cites its sources (**{a['citations']['avg_sources']}** on average); the database rejects a draft with none
""")
    with ui.section():
        st.subheader("Secure by design")
        sec = a["security"]
        st.markdown(f"""
- **{sec['prompt_injection_caught']}** prompt-injection attempts caught; **{sec['locked_records']}** records locked
- The AI model runs **on this computer** (Ollama): farmer data is not sent to a cloud AI
- Photos sent for a second opinion are stripped of GPS, with a hashed farmer id
""")
if rc.get("recoveries"):
    with ui.section():
        st.subheader("When something broke, what it did")
        for x in rc["recoveries"]:
            used = f" → used {x['degraded_source']}" if x.get("degraded_source") else ""
            st.markdown(f"<span class='cp-muted'>{x['ts'][:16].replace('T', ' ')} · {x['component']}</span>  \n"
                        f"{x['failure'][:140]} → **{x['recovery_action']}**{used}"
                        + (f" ({x['attempts']} tries)" if (x.get('attempts') or 1) > 1 else ""),
                        unsafe_allow_html=True)
if a["recent_uncertain"]:
    with ui.section():
        st.subheader("Latest times it asked for help")
        for d in a["recent_uncertain"]:
            st.markdown(f"<span class='cp-muted'>#{d['id']} · {ui.farm_label(d['household_id'])} · "
                        f"{d['created_at'][:16].replace('T', ' ')}</span>  \n{d['why']}…", unsafe_allow_html=True)
st.caption("Counted live from the audit tables (pending_advisories, escalations, recovery_log, tool_calls). "
           "Offline evaluation: EVALS.md.")
ui.partners()

# Addendum 02 — learnings are part of the job (Ken, 2026-12-02 15:43 PT)

Ken: "All orchestrators need to account for learnings. We need to understand what works."

1. **Every orchestrator keeps a learnings ledger** in the entry format at the top of `_salvo/LEARNINGS.md`
   (tried · result with numbers · evidence on disk · verdict WORKS / DOES NOT WORK / UNCLEAR with n= · rule).
   Opus writes `lanes/lane-opus/LEARNINGS_opus.md`. No evidence on disk = label it a belief.
2. **Every round ends with learnings.** After verifying a round, the orchestrator appends at least:
   - per directive item: did this KIND of instruction produce the intended change (fixed / partial /
     not / worsened), and what about its wording or acceptance check made it executable or not;
   - which measurement actually predicted visible likeness and which did not;
   - one thing to do differently next round.
3. **Workers feed it.** Each `responses/RNN.md` ends with "Technique notes": which edit operations moved
   the surface as intended, which fought each other, what the tools could not do.
4. **Carry learnings forward.** Each new directive file starts with a 2–3 line "Applied from learnings"
   note naming the entry ids it acts on. A learning nobody acts on has not been accounted for.
5. **Negative results stay.** Do not delete or soften an entry that turned out wrong; add a dated correction.
6. **Returns to the top session** include one line: the single most useful learning of the round.

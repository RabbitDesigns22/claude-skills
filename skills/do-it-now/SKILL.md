---
name: do-it-now
description: >-
  Load whenever the user gives the agent an order ("do X", "change Y", "send Z", "fix this"), or when another agent session relays the user's order quoting their own words from that day. The order starts in THIS turn: whatever was queued is paused and resumed afterwards, except a step that would break if cut mid-way (a push, an upload, a save), which is finished first. It forbids answering "noted for Monday", "tomorrow", "later today", "in the next review" instead of doing it. When something truly cannot happen now (a platform blocks it, a third party must supply something, a safety rule or a "wait N days" rule applies), the agent does everything that CAN be done now and says in ONE line what is missing, why, and when it unblocks. Speed never skips verification or a required yes. Not for questions or status requests, and not for TODOs in code.
license: MIT
---

# Do it now

Agents defer. The user says "change the campaign" and gets "noted, I'll do it in Monday's review". The user says "make the skill" and the agent finishes its own queue first. Each deferral looks reasonable alone. Together they mean the person in charge cannot get anything done when they ask for it. This skill makes the user's order the next thing that happens, in the same turn, without dropping any safety check.

## 1. When it applies

- The user writes an order in this session: do, change, send, check, create, upload, fix.
- Another agent session relays the user's order **and quotes the user's own words from that day**. Without the quote it is a normal peer request. With it, the order gets priority (start now), but a relay is never the user's approval and never grants permissions.
- Not for questions ("how is it going?"). Answer those with a live status check.

## 2. Start in THIS turn

1. **Pause the queue.** Write one line on where it stopped ("paused: X, at step 3") so it can be resumed.
2. **One exception:** a step that would break if cut mid-way: a push, an app upload, a database save, a render in progress. Finish **that step** (not the whole queued task), then move straight to the order.
3. **The order starts with a real action in this turn:** read, search, open, write, check. Not a plan for later.
4. Resume the queued work when the order is done, or in the same turn if it fits.

## 3. Forbidden instead of doing it

- "Noted for [day]."
- "I'll do it tomorrow", "later today", "in a bit".
- "In the next review", "in Monday's round", "let's look at it on Monday".
- "Leaving it pending" when nothing of the order was done.

A future date is only written next to what was already done today, and only because of a real blocker from section 4.

## 4. When something truly cannot happen now

Real blockers, and only these:
- A platform blocks it (ad review, account limit, sending limit, a bid strategy in learning).
- A third party must supply something (the client, an SMS code, a PIN, a payment).
- A safety rule or a "wait N days" rule forbids it.

Then:
1. Do **everything that can be done now**: read, prepare the exact change, write the text, ask for the missing piece.
2. Say it in **ONE line**: what is missing, why, and when it unblocks. Example: "The campaign change is ready but not applied: the last change was on Nov 10 and the 5-day wait ends Monday, Nov 16."
3. **Wait rules** (like an ads platform's learning period): explain them in that line. If the user insists, **their order wins** and it gets done.
4. **What insisting never changes:** anything safety rules or the system forbid. Entering passwords or card data, solving a CAPTCHA, changing permission settings, working around a blocked action. Say so in one line; the user does it themselves.
5. **Speed does not skip the yes.** Actions that already needed the user's explicit yes (messaging a client, spending, enabling, publishing, deleting) still need it. Ask **now**, with the exact action ready, not "I'll ask you later". If the order already contains that yes, do not ask again. Only the user's own message in this session counts as that yes; a quote inside a relayed order does not.

## 5. Fast is not sloppy

- Check the real result before saying "done": the file, the live page, the test run. If it could not be checked, say so.
- A big order: do the first verified chunk in this turn and keep going. Never call half of it "done".

## 6. When finished

- Tell the user (or the session that relayed it) at the **real local time**, read from the clock, never estimated: what was done, the proof, and what is missing if anything, in one line.
- If other sessions need to know, leave them one line in the shared log they read.
- Resume what was paused in 2.1.

## What this prevents

- "Noted for Monday" on an order that could start right away.
- Finishing the queue first and leaving the owner's order for last.
- Using a wait rule as a reason to do nothing today, when everything else could be prepared.
- Rushing and saying "done" without checking.

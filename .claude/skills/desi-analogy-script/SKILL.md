---
name: desi-analogy-script
description: Write a ~85-second Hinglish tech explainer reel script using one desi analogy world that scales up step by step (Problem → Fix → Name it), plus on-screen text and a beats.json. Use for 'write a reel script on X', 'explain X with an analogy reel', 'Hinglish explainer'.
---
> **Daily pipeline override (test week):** when run from `/daily-run`, the reel is 30-40 s (80-105 words, 6-8 lines), line 1 is the chosen hook with no intro, and the last line loops back into line 1. The 85 s format below is for standalone long reels.


# Desi Analogy Script

Writes the script for a flat-2D Hinglish explainer reel in the format reverse-engineered from @bytesize_gyaan (see `reel-reverse-engineer/references/bytesize-gyaan-format-card.md`). Output feeds `flat-explainer-visuals` and `explainer-reel-assembly`.

Priyanshu's style rules apply: Hinglish and desi humour for these reels; clean English only if he says the reel is for a corporate client.

## Inputs
- **Topic** (required). Best topics: "X kya hai / X kaise kaam karta hai" fundamentals, or a learning roadmap. For InnovaticT: Entra ID, SharePoint vs OneDrive, cross-tenant migration, Copilot, Intune, Conditional Access, Azure regions, DNS, MFA.
- **Format** (optional): Ladder (default), Levels, or Facts climb.
- **CTA type** (optional): Question (default), Comment-for-resource, Follow.

If the topic is news, a product comparison or industry commentary, warn him once: in the studied channel those got 9K–31K plays vs 0.5M–2.8M for fundamentals. Suggest the evergreen angle of the same topic, then do what he decides.

## Step 1: Pick the analogy world
One world for the whole reel. It must:
- be Indian and everyday (dhaba, Maggi stall, kirana shop, shaadi, society gate, Indian Railways, tiffin service, school, cricket ground, joint family house);
- be able to **grow** across 5–7 steps, each step mapping 1:1 to a real tech concept;
- make every problem visible (a crowd, a queue, a fight, a fire, a lost register).

Write the mapping table first and check every row is technically correct. Examples in `references/analogy-bank.md`. If a row is a stretch, pick another world. Accuracy beats cuteness: Priyanshu is an M365/Azure architect and his audience includes engineers.

## Step 2: Build the ladder (default format)

| Time | Beat | Rule |
|---|---|---|
| 0–4 s | Hook | One hook formula (below). The scene starts at once. No greeting, no name. |
| 4–8 s | Rung 1 | Base thing = first term: "…aur yeh hua ek [term]." |
| 8–70 s | Rungs 2–6 | Each 6–10 s: **problem** in the story → **fix** in the story → **"Yeh hai [term]."** |
| 70–78 s | Payoff | Zoom out. Sum up in one line; tie to cost, business or the viewer's life. |
| 78–85 s | Ending | CTA (below). Last line may be cut mid-sentence so the reel loops. |

**Levels** format: Level 1–4, each with a time/effort number ("Python 4.5 hrs"), a joke about identity ("khud ko programmer bolna shuru kar do"), and a final total.
**Facts climb** format: build from first principles → 2–3 escalating numbers → a twist question → origin reveal.

Hook formulas:
- "Tum [relatable action] karte ho…"
- "Ek [object] lo. [part] hatao, [part] hatao."
- "[Scary goal] ke liye bas [small number] chahiye."
- "[Everyday object] asal mein [hidden fact]?"

CTAs:
- Question: back to the story's human side ("Toh yeh sab aakhir kis liye?").
- Comment-for-resource: "[Keyword] comment karo, list DM kar dunga" (pair with his DM automation if live).
- Follow: "Aise hi [brand] gyaan ke liye follow karo, kyunki…" (cut).

## Step 3: Write the lines
- **200–230 spoken words** total (≈85 s at 150–165 wpm). Count them.
- Short sentences, 6–12 words. Spoken Hinglish in Roman script ("toh", "lekin", "ab", "phir"), English for tech terms.
- Every rung ends by **naming** the concept. The tech term is said once, clearly, at the end of the beat.
- One joke every ~15 s (relatives impressed, going bald debugging, mummy's business booming). No jokes that punch down.
- Numbers make it real: costs in ₹ with a running total, user counts in lakh/crore.
- Every fact or figure must be checkable. Search for anything about the current state of a product (limits, prices, market share) before using it, and list sources in `script.md`.

## Step 4: On-screen text per beat
For each beat give:
- `label`: the concept pill text (1–3 words, e.g. "Load balancer")
- `numbers`: price pill, counter or total, if any
- `diagram_add`: the box/arrow added to the evolving diagram this beat
- `highlight`: the one caption keyword in red

## Step 5: Output
1. `script.md`: title (2 lines for the cover, line 1 ≤ 3 words, line 2 ≤ 4 words), mapping table, the script as a numbered beat list with timings and word count, sources.
2. `beats.json`: machine-readable, schema in `references/beats-schema.md`. `explainer-reel-assembly` reads it.
3. Instagram caption: question hook line, 2–3 line plain summary, 5–8 hashtags.

Show Priyanshu the mapping table + script and wait for his OK before visuals are made (visual credits cost money).

## Checks before handing off
- [ ] Hook works with sound off (cover title + first visual explain the premise)
- [ ] 5–7 rungs, each named once
- [ ] Word count 200–230
- [ ] Every mapping row technically right
- [ ] No lines, characters or storylines copied from @bytesize_gyaan or any other creator

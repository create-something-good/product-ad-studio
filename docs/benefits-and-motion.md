# From product facts to a 15-second ad

Before pitching either concept, give the shopper **two or three independent reasons to choose this SKU**. Lead with the one that changes the decision most. Use one story to connect them. The director extracts and ranks the benefits. The CLI checks the record for omissions and obvious duplication.

## 1. Find what changes for the shopper

1. Identify the exact model, region, pack and prerequisites. Read the product page, manual and relevant variant differences. If available, use reviews or support questions to identify objections. Verify each claim independently of review sentiment.
2. For each candidate, finish “When ___ happens, I can ___ because ___.” Name the alternative the shopper would otherwise use. Keep the exact source and its qualifier. Drop claims that require an unverified setting, accessory, performance comparison or test.
3. Group candidates by outcome. Ask whether removing a claim would leave a different shopper question unanswered. Two probe locations support one detection benefit. Two distinct ways a person receives a warning can solve different problems. A compatibility requirement belongs alongside the claim it limits.
4. Rank the remaining candidates by relevance to this audience, difference from the baseline and strength of proof. Prefer a clearly visible change over a second specification. Choose the lead and one or two complements. Save the strongest rejected candidate and the reason. If only one survives, investigate a different use, installation or ownership question. Report a gap if the evidence still falls short.
5. Present the [benefit choice](approvals.md#benefit-choice) and stop for the user’s selection. After approval, pitch both concepts against the same selected priorities. Wait for concept approval before writing the script. For each benefit write the shopper question, the shot, what changes, what the picture cannot reveal, when a graphic would help, and the factual limit. A director must still catch paraphrases.

## 2. Decide what the viewer needs to see next

| Question | Seedance take and framing | What code adds | When to move on |
| --- | --- | --- | --- |
| Where should I look? | Start with the product in use and the source of the change in frame. | A location label only when two places could be confused. | The viewer can locate the product and anticipate the action. |
| What changed? | Keep the cause, contact and settled result intact. | One brief outline after contact. Leave it out if the action already reads. | The result remains visible after the outline clears. |
| What is hidden? | Keep the real mounting, surface and shadows visible. Save empty space for a diagram. | A verified detail image connected to the relevant edge. | Clear the diagram before explaining another feature. |
| How will I know? | Hold on the device for a local alert. Show a believable reaction for a remote one. | Sound arcs for the local alarm. One notice and chime for the remote alert. | Give the person time to react without a second headline. |
| Which product? | Frame the product opposite a quiet area. | Official logo, full model, description and conditions. | Allow a complete read at phone size. |

These roles can share a shot. For a story opening, put the product in the first meaningful action. For a product demonstration, open directly on a visible change. Let measured action length and reading time determine the cuts.

**Before image generation**, sketch the text box and the area the action must keep clear. Write the start, contact, settled result and camera direction into the shot description. Ask for clean footage with no UI, lettering, callout rings or simulated LEDs. Preserve the product in the scene throughout. Plan a lead-in and a stable tail. Keep the scene, hands, contact shadows and water in the take.

**After take review**, mark the actual event in the trimmed 30 fps edit. Let an impact play before naming it. Start with a delay of 6–15 frames for a label, adjust by eye and allow a settled read. A card and its chime share one cue. Use one visual focus at a time. Track a moving part or shorten the cue if a fixed overlay slips. Never use a highlight to disguise a miss.

## 3. Two worked shortlists

**[Tapo T300, US](https://www.tapo.com/us/product/tapo-t300-smart-sensor/v1/1-pack)**

| Core benefit | Question | Visual proof and limit |
| --- | --- | --- |
| Detect drips and pooling water | What if the leak starts above the sensor or on the floor? | Drop on two upper probes, then a low view of water at the base. A photo explains the four hidden probes. |
| Hear a local warning | What if my phone is elsewhere? | Clear the diagram. Introduce the alarm with one arc sequence and “Up to 90 dB.” The sound illustrates the feature. |
| Get a phone alert | What if I’m away from the leak? | A phone lights, the owner checks the alert and turns. Use a simulated notification and disclose the hub requirement. |

Leave IP67 for another version. It answers a durability question that needs its own evidence and would interrupt this warning sequence.

**[Tapo T150, global English example](https://www.tapo.com/en/product/tapo-t150-smart-sensor)**

| Core benefit | What to show | Graphic decision |
| --- | --- | --- |
| Keep a reading light on during quiet activity | Let a reader settle. Hold the lamp, page and sensor in view. | A small presence label can clarify the quiet moment. Avoid inventing a timeout. |
| Turn lights on when the room is dark | Show the same entry in daylight and at dusk with a configured light automation. | Pair a low-light condition with the dusk shot only. No simulated lux values. |
| Check temperature and humidity together | Establish the room and the mounted device. Show verified readings if available. | Group both readings under one comfort question. With no actual data, use feature labels only. |

The five sensing functions support three reasons to buy. Check the local version, compatible devices and hub before publication. For a reading-focused spot, the first two suffice.

## 4. Author and test

A new storyboard sign-off checks for two or three core entries in `claims`. Extra evidence may carry `"supporting": true` and still needs benefit, source, proof and shot. The first core entry is the lead. Keep one overall `benefit` for the story.

```json
{
  "benefit": "Detect drips and pooling water",
  "question": "Will it catch water coming from either direction?",
  "source": "https://www.tapo.com/us/product/tapo-t300-smart-sensor/v1/1-pack",
  "shot": "top",
  "proof": "A drop reaches the upper probes. The next shot shows water against the base.",
  "motion": "Outline the wet area once, then show the underside photo in the second shot.",
  "limits": "The lower probes are hidden in the floor view."
}
```

Use post-production `cues` at the project root. Count from zero within the trimmed shot. Layer and sound times follow the shot when earlier shots change length. Re-mark a cue after a take, trim, speed or crop change. This fragment shows one event.

```json
{
  "cues": {"impact": {"shot": "top", "frame": 29}},
  "layers": [
    {"file": "art/ring.png", "cue": "impact", "delay": 9, "duration": 33, "motion": {"fadeIn": 6, "fadeOut": 12}},
    {"file": "art/copy.png", "cue": "impact", "delay": 14, "duration": 63, "motion": {"fadeIn": 7, "fadeOut": 6, "rise": 20}}
  ],
  "audio": [{"file": "audio/drop.wav", "role": "sfx", "cue": "impact", "gain": 1}]
}
```

Delay, duration and fades use frames. Rise uses pixels and eases to zero over fadeIn. A layer without duration ends at the shot boundary. Absolute start/end windows still work independently. Anchor one cue per event and keep static layers where a transition adds nothing. Use `python -m studio plan work/item` to inspect resolved times and the existing render, audit and approval workflow for review.

Compare the clean and composited cut muted at phone size. For each benefit, record the first visible change, the added information, the frame when the graphic clears and any remaining uncertainty. Remove a layer if hiding it changes nothing. Restore audio and check each cause has one intentional sound. No edit establishes real response time, alarm loudness or observed customer recall.

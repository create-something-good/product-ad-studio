# Product videos

At first use, follow the [access check](docs/approvals.md#first-use) before pitching or calling a service. Recommend the API for the work needed, ask directly about missing access and keep planning offline. Skip generation setup for local edits and exports.

Use this workflow for every product line and every recut in this repository.

Use the [eight hooks](docs/shot-review.md) in order. Present evidence and wait for a separate explicit user decision at each hook. Resume a recut at the earliest affected hook. Never prefill or batch approvals.

1. [Product Ad Director](.agents/skills/product-ad-director/SKILL.md) owns hooks 1–3. Verify the market and SKU. Confirm the [benefit choice](docs/approvals.md#benefit-choice), then the concept, then the close-up storyboard. Link each claim to an action, evidence and conditions using the [benefit guide](docs/benefits-and-motion.md).
2. [Video Maker](.agents/skills/video-maker/SKILL.md) owns hooks 4–5. Show photo-based keyframes, the proposed model, usage and estimated cost before paid generation. Use only the approved configuration. Obtain take approval before editing. Keep the master and reuse approved footage where possible.
3. Plan graphic space before generation. Mark the action in the trimmed footage. Explain hidden details with separate graphics. Clear each cue before introducing the next idea.
4. Follow the [music guide](docs/music.md). Source existing music available free for commercial advertising, verify the intended use and keep dated evidence locally. Never generate BGM with code. Edit the recording to the action and mix effects separately.
5. [Product Reviewer](.agents/skills/review-product-ad/SKILL.md) owns hooks 6–8. Follow the [three reviews](docs/inspection.md#three-pass-review) on the same export. Check facts and prerequisites, then Taste with sound and muted at phone size, then physical continuity and contact in every segment. Confirm facts, taste and physics separately. Keep required disclosures and omit generic sample labels. Run `python -m studio audit work/item --check` before final sign-off. Delivery requires all eight approvals and does not authorize publication.

Keep private project files, recordings, credentials and client media out of commits.

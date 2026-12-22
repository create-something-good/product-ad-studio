# Product videos

At first use, follow the [access check](docs/approvals.md#first-use) before pitching or calling a service. Recommend the API for the work needed, ask directly about missing access and keep planning offline. Skip generation setup for local edits and exports.

Use this workflow for every product line and every recut in this repository.

Apply the [six review hooks](docs/shot-review.md) to the actual footage. Start with real-world detail shots. Verify the mechanism, physical scale, action timing and background before adding effects. Run `python -m studio audit work/item --check` before presenting a new cut. This checks the record and never records consent.

1. Read the [director skill](.agents/skills/product-ad-director/SKILL.md) and [benefit guide](docs/benefits-and-motion.md). Verify the SKU and market. Use an interactive [benefit choice](docs/approvals.md#benefit-choice) to confirm the lead and supporting benefits. Wait for the user before pitching. Check the concept approval before scripting. Map each reason to a visible action, source and limit. Never invent a second claim to meet the count.
2. Follow the existing staged approvals for new production. Work from real scene references and keep the physical product in the Seedance take. For an existing ad, preserve the original master and reuse clean, authorized footage. Use generated footage only where needed and approved.
3. Plan graphic space before generation. Mark the action in the trimmed footage. Explain hidden details with separate graphics. Clear each cue before introducing the next idea.
4. Follow the [music guide](docs/music.md). Source existing music available free for commercial advertising, verify the intended use and keep dated evidence locally. Never generate BGM with code. Edit the recording to the action and mix effects separately.
5. Every product video and recut must complete [both Hook 6 reviews](docs/inspection.md#two-pass-review) on the exported file. First verify product facts, sources, setup and UI against the exact SKU and market. Run `python -m studio audit work/item --check-facts`. Then independently assess Taste, including composition, pacing, type, motion, sound and muted mobile readability. Run `python -m studio audit work/item --check` before showing the cut. Report each verdict and the fixes separately. Keep generic sample labels such as “Screen simulated” out of the video. Keep the provenance in the review and retain required product conditions. Use the [review skill](.agents/skills/review-product-ad/SKILL.md) on the export. Check the cut muted and with sound, the phone-sized image, product stability, full name, logo, prerequisites and music rights. Distinguish technical checks, creative review, user sign-off and publication.

Keep private project files, recordings, credentials and client media out of commits.

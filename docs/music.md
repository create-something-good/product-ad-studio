# Music for product ads

Use an existing, professionally produced recording available for free commercial use. This applies to every product line, including revisions. Code may trim, fade, synchronize and adjust levels. Do not generate a melody, beat, accompaniment or backing loop in code. Keep sound effects separate from music.

## Source a track

1. Check the placement, media, territory, client use and term. Find tracks on the creator’s site or a licensed library. For web advertising, the [Mixkit stock music catalog](https://mixkit.co/free-stock-music/) and [music license](https://mixkit.co/license/modal/musicFree/) are a starting point. Check the actual item, current terms and allowed edits every time. A preview, a “royalty free” search result or an editor subscription alone cannot establish free commercial rights.
2. Prefer tracks that require no on-screen credit. If attribution is required, preserve the approved wording and placement. Where a license cannot cover the ad or planned edits, choose another recording. Respect restrictions on broadcast, remixing, rights registration and standalone distribution.
3. Audition contrasting tracks against the footage. Check the first beat, the space around the key action, any conflict with speech and the musical ending. Pick an excerpt that resolves on the product name. Protect the action even when a beat falls early.
4. Keep the source recording under the private project’s audio folder. Save the dated license evidence under rights, including the listing, track ID, terms and any credit instructions. Keep downloads, recordings, keys and private project media out of Git. Share only the permitted deliverables.

## Put the recording on the timeline

Add a music cue to the project's audio array. The following fields illustrate the format. Replace all sample values with verified facts. Set each permission to true only after checking the track for the actual use.

```json
{
  "role": "music",
  "file": "audio/recording.mp3",
  "start": 0,
  "gain": 0.5,
  "inSeconds": 12.25,
  "fadeInSeconds": 0.04,
  "fadeOutSeconds": 0.45,
  "duckSfx": true,
  "rights": {
    "kind": "stock",
    "title": "<track>",
    "artist": "<artist>",
    "source": "<public track or listing URL>",
    "license": "<license name>",
    "licenseUrl": "<public license URL>",
    "checkedOn": "YYYY-MM-DD",
    "placement": "<market and ad channel>",
    "credit": "<credit text and location, or why none is needed>",
    "edits": "<edits permitted and applied>",
    "evidence": "rights/terms.html",
    "recordingSha256": "<SHA-256 of the source file>",
    "evidenceSha256": "<SHA-256 of the terms snapshot>",
    "freeCommercial": false,
    "adsAllowed": false,
    "editingAllowed": false
  }
}
```

From the project folder, run the following to obtain the two digests.

```sh
python -c "import hashlib,pathlib; print(*[hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest() for f in ('audio/recording.mp3','rights/terms.html')],sep='\n')"
```

The start field counts output frames. The other three time fields use seconds. The renderer takes one continuous excerpt, preserves the original tempo and applies fades to the part that fits. Optional ducking lowers music briefly around each effect. Dialogue receives separate automatic space. Review cue positions again after any trim. Never classify a music bed as ambience. When rebuilding an older cut with music baked in, replace that whole bed with clean effects and an independently licensed recording.

## Review the mix

Listen to the full ad, then check the key cue on a phone or small speaker if available. Verify the sound works with and without graphics. Keep one notification sound and give the end card a musical release. Measure integrated loudness and true peak against the placement’s requirements. Record the excerpt, mix decisions and any unverified playback conditions in the review.

Render and cut approval verify the declared music permissions and hashes. The checks detect missing records and changed files. A person must evaluate the license and confirm the recording belongs to it. A silent technical draft may omit music. If no suitable track is available, label that draft clearly and keep searching for a licensed recording.

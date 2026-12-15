# ARC-01 notes: chapter markers for five full meetup recordings

## Sources
Timestamps come from the videos themselves, not guesses:

- **Kr3axtuRHrk** (Meetup #30 full show) and **sK3kNVBrYjA** (Meetup #33): the YouTube
  descriptions already carry a full chapter list; those timestamps are used verbatim.
- **jPoBdeOwM4Q** (Meetup #32, July 2026): description "Video Highlights" gives five
  boundaries (0:00, 14:29, 38:57, 62:30, ~1:29). The ~1:29 entry is written as 1:29:00.
- **TrFhKXyJJ7M** (Meetup #32 alternate cut, Taleeb Noormohamed + Data for Good) and
  **1fEp7XSTx6M** (November 2026): no chapter list in the description, so boundaries were
  read off the auto-caption track (yt-dlp VTT). Handoff points below.

## Speaker spellings
All names are spelled as the video title or description spells them:
Taleeb Noormohamed, Kris Krug / Kris Krüg, Vanessa (Squamish Nation), Gord Hamilton
(caption spelling; description of the sister cut says "Gourd"), Fraser, Zoë Zaslow,
Carl Faia, Ashley Smith, Anthony Joseph, Jonny Williams, Anthonia Ogundele, Rick Glumac,
Mayumi Rollings, Peter Van Garderen, Sara Taherzadeh, Ben Shneiderman.

## Doubts / gaps
- **TrFhKXyJJ7M**: captions render the MP's name variously ("talor Muhammad", "talib").
  The video title spells him **Taleeb Noormohamed**, so that spelling is used. "Gord
  Hamilton" is the caption spelling; the sibling cut (jPoBdeOwM4Q) description does not
  name him, so his surname rests on captions alone. If a human knows the canonical
  spelling, correct it here.
- **TrFhKXyJJ7M** 44:21 vs 1:16:36: Taleeb appears to speak twice (a mid-show exchange
  and the headline keynote at 1:16:36). Both are kept as separate chapters; if that feels
  redundant, drop the 44:21 one.
- **1fEp7XSTx6M**: Zoë Zaslow's talk begins around 45:08 (she introduces herself);
  43:52 is where Kris starts introducing her. The earlier boundary was kept so the chapter
  starts at the handoff. Carl Faia and Ashley Smith boundaries are the introduction points
  (1:16:52, 1:54:30).
- **jPoBdeOwM4Q**: description says detailed timestamps live in a pinned comment, but the
  fetched comments contained none; the five highlight timestamps were used as-is.
- No video needed local Whisper transcription; YouTube auto-captions plus the description
  chapter lists covered everything. The whisper small.en model is cached at
  ~/.cache/whisper/small.en.pt if a re-cut ever needs it.

## Verification
`npm run eval -- ARC-01` passes (eval passed, next step is a human read).
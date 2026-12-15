# ART-03 notes: BC + AI sting family

## What this is
Five audio pieces that belong together as one family for the BC + AI podcast
and videos: two intros (8s and 7s), two outros (12s and 9s) and one 60s bed
that loops seamlessly.

## The family sound
All five share one musical DNA so they read as one thing:

- **Harmony:** D major pentatonic throughout (D E F# A B). Curious and open,
  never a corporate cadence.
- **Timbre:** kalimba/marimba-style plucks built from additive sine partials
  with a fast attack and soft decay. Warm, woody, a bit playful.
- **Bed:** a warm detuned pad drone plus a slow filtered-noise ocean wash for
  the West Coast feel. Surf, not stock synth swells.
- **Structure:** the intros state the motif, the outros resolve it, the bed is
  the same material slowed into a drift. The head of the bed is crossfaded
  into its tail so it loops cleanly.

## Tool and licensing plan
No hosted music-generation service was available offline for this task, so the
audio was composed procedurally with **Python numpy** (the synthesis script is
in `src/make_stings.py`) and encoded to MP3 with **ffmpeg libmp3lame**.

Because the output is our own original composition rather than a hosted
service's output, there is no paid plan to buy: we license it ourselves under
**CC BY 4.0**, which is what every entry in `media.json` declares. BC + AI (the
nonprofit) can use these freely with credit. If this ever moves to a hosted
generator (for example Suno or Udio), the plan to record here would be their
paid commercial tier, since free tiers do not grant nonprofit commercial-use
licensing.

## Files
- `intro-a.mp3` (8s), `intro-b.mp3` (7s): intros
- `outro-a.mp3` (12s), `outro-b.mp3` (9s): outros
- `bed-loop.mp3` (60s): seamless background bed
- `src/make_stings.py`: the synthesis script, so anyone can regenerate or remix

## Verification
`npm run eval -- ART-03` passes. Durations confirmed with ffprobe: 8, 7, 12, 9
and 60 seconds, matching the task's ranges (intros 5-10s, outros 5-15s, bed
30-90s).
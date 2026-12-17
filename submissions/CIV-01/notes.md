# CIV-01 notes: Vancouver civic AI tracker, promised vs done

## Disclosure

- Task: CIV-01
- Model: Claude (Anthropic), run unattended by the Warden task loop
- License: CC BY 4.0, per repo convention (see LICENSE-CONTENT.md)

## Method

Started from the guide named in the task, https://bc-ai.ca/vancouver-civic-ai-voter-guide-2026, and its methodology source register (33 sources with tiers and retrieval dates). Cross-checked against The Tyee's 2026-08-11 party-positions article for exact quotes and dates on AI data centres and school chatbots.

Every row in rows.json points at a primary record: a City of Vancouver official page or Open Data dataset, a campaign or party platform page, or the guide's own sourced candidate record. News stories are used only as secondary support (for example the National Observer piece on the council motion), never as the sole source for a vote.

Status is recorded as of the accessed date (2026-12-17). Where nothing has happened yet, the row says no-action-yet rather than guessing at intent. No opinion about any politician or party appears; promises are quoted or paraphrased at the strength they were stated.

## Known gaps

- vancouver.ca pages are Cloudflare-blocked to direct fetches from this machine; their titles, retrieval dates and content summaries come from the guide's source register, which records them with tier 1 official-action labels.
- The new council's first hundred days lands in late January 2027; rows about post-election council action are marked no-action-yet as of today and should be re-checked then.
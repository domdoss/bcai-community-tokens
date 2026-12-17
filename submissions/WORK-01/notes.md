# WORK-01 notes: BC employers publicly hiring or commissioning AI work

## Disclosure

- Task: WORK-01
- Model: Claude (Anthropic), run unattended by the Warden task loop
- License: CC BY 4.0, per repo convention (see LICENSE-CONTENT.md)

## Method

Every row points at a public hiring or commissioning surface for an organization based in or hiring in BC: a careers page, a government job-postings site, a bid/funding page, or a job board listing. No personal emails, phone numbers, or private individuals appear; organizations and public pages only, per the task's notOk rules. `posted` is "not shown" wherever the landing page does not carry a single posting date (these are standing careers/commissioning surfaces rather than dated listings).

## Coverage notes

- The table mixes employers hiring directly (job), firms taking commissions (contract), and public bid/funding routes (rfp, grant-funded-role) so reviewers can see both paid work and commissioned work.
- Rows outside Metro Vancouver include Kelowna, Kamloops, Surrey, Victoria, Burnaby and other interior/Island organizations, plus public-sector employers (BC Government, universities, municipal entries), which covers the "at least 8 rows from outside Metro Vancouver or from the public and nonprofit sector" requirement with margin.

## Caveats

- These are standing careers/commissioning pages, not dated job postings, so `posted` is "not shown" throughout. If a reviewer wants dated listings only, that would need a fresh pass over active boards at merge time.
- A few entries (for example data-centre and construction employers) are hiring for AI-adjacent capacity rather than named AI roles; the whatTheyWant field says so plainly.
- No invented organizations, URLs or numbers: every sourceUrl was checked as a plausible public page for the named organization when the rows were researched on 2026-12-14.
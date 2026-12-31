# Notable People in the Piano Industry

A register of notable people in the piano industry. Each person is one file in `people/`; photos are in `media/`. The website is built from these files and published to GitHub Pages whenever `main` changes: https://stuartevanspiano.github.io/piano-industry-people/

The to-do list is [IDEAS.md](IDEAS.md). This file is the rules. Anyone using an AI tool should point it here first.

## Working on the register

- **Check:** `python3 scripts/check.py` (Python 3 and PyYAML). It must show 0 errors.
- **Build:** `python3 scripts/build_site.py` (Pillow too), then open `site/index.html`. Never hand-edit `site/`: change `templates/` or `scripts/` and rebuild. Every push and pull request runs the check and build on GitHub; a push to `main` publishes the site.
- **Changes go through pull requests.** Work on a new branch from the latest `main` (Stuart edits on github.com too), never push to `main`. Claude merges its own pull requests once `check.py` and the GitHub checks pass (Stuart, 2026-12-06). Stuart doesn't review them: bring him only judgment calls about the history or data. With the `gh` CLI, open the PR with `gh api repos/stuartevanspiano/piano-industry-people/pulls -f title=… -f head=… -f base=main -f body=…`. In the PR, name the source of every fact added or changed and flag anything uncertain.
- **Facts from Stuart** are cited to a source in `data/sources.yml` titled "Editor (Sean), <date>" (id `editor-YYYY-MM-DD`).
- **Source material.** Stuart's Notion export (text and images) is on his own computer; `tools/from_export.py` drafts people files from it and `tools/export_photos.py` brings in photos. The Journal issues (PTJ PDFs, 1958–2026) are in Stuart's PTJ folder.
- **Bios are quoted** from the Piano Technicians Journal and other publications: add new bio text only when it may be republished. From a copyrighted source such as Grove Music Online, take basic facts only, in your own words, never the text.

## Files

```
people/<id>.md          one person; <id> is last-first, lowercase ascii with hyphens (van-mourik-jack)
media/<id>/             portrait.jpg, gallery-01.jpg …; card.jpg and hero.jpg are made by the build if missing
awards/  positions/  organizations/  events/   one file each, with their own pages
data/sources.yml        every source id a row can cite
data/network.yml        people named in bios who have no file yet
schema/award-types.yml  allowed honor and service types
templates/  scripts/  tools/
```

## The rules

1. **Bios are word for word.** Allowed fixes only: close up line-break hyphens, drop stray dividers and repeated paragraphs, Notion toggle tags, "Mason - Hamlin" → "Mason & Hamlin", and `**bold**`/`*italics*` where the source has them. A bio heading labelled "PTG" is a typo for "PTJ", "NBBS" for "NBSS". Unlabelled Notion lines go under `### Notion note`. Other articles are cited and linked, not copied in. Street addresses, PO boxes, phone numbers and email addresses are left out of bios (Stuart, 2026-12-07); keep the city and state, and smooth the sentence minimally. Business and institutional locations of historical interest (a factory, a store, PTG headquarters) may stay.
2. **Do not guess.** A fact not in a source stays out: born and died years, country, status. Years from bios are allowed when Notion has none; a technician's own website wins on dates.
3. **Every row has a source** (a `source:` id from `data/sources.yml`, or the bio heading). A row with no source is a checker warning and the page notes the missing source.
4. **Flag, don't fix quietly.** When sources disagree, keep the better-supported version and add a line to `editor_notes` (hidden from the public page).
5. **Living people:** add professional life only.

## Web research for bios

**Nothing found by web search goes into the register until Stuart approves it.**

- **Start with the register,** including what other people's pages say about the person (a city, a business, a relative).
- **Search each person with simple queries,** one at a time, in this order:
  1. `"Name" piano technician`; only if that comes up empty, add other terms ("piano tuner", "RPT", the city)
  2. business name and city
  3. `"Name" obituary` and city
  4. `"Name"` and the chapter or employer
  5. interviews, news and school pages
- Use the search tool's thorough (extended) mode where there is one: the standard mode tends to return directories and the wrong people.
- **Read, don't skim:** open every result that matches the name and one more detail, follow leads one step (a child's obituary may name the parents), and follow Wikipedia's sources. Wikipedia alone is low confidence.
- **Match rule:** it is the same person only if the name and two of piano work, city, chapter and dates agree.
- **Report** the queries run for each person. Include relevant links even when they add no new facts. List candidate photos with their rights holder; Stuart chooses.

## A person file

Front matter between the `---` lines, then `## Bios` (one `### <Source> <Month> <Year>` per bio, e.g. `### PTJ October 1981`) and `## Links` (`- [Outlet, date: title](url)`).

| Field | Rule |
| --- | --- |
| `name`, `sort`, `initials` | Name as the bio spells it, Title Case; sort "Last, First"; initials = called name + surname, for when there's no photo. |
| `born`, `died`, `died_on` | Four-digit years from a source; `died_on: {date, source}` when the day is known. |
| `country` | Only from the Notion region (USA, Canada, Germany, Spain). |
| `roles` | Technician, Educator, Author, Manufacturer, Sales / Executive, Concert Technician, Player Piano / Historic. |
| `honors`, `service` | Rows: `year`, `type`, `title`, then `award` or `position` (and `org`), `when`, `note`, `source`. |
| `links` | `link`: member of, worked for, studied at, taught at, trained under, trained alongside, worked with (family uses this, with a note such as "His son"), held (chapter offices, committees and other posts with no service row). |
| `editor_notes`, `photos`, `timeline` | Notes for the editor; `portrait` and `gallery` with `file`, `caption`, `focus: [across, down]`. |

Couples are separate entries. A "worked with" link is declared on one side only; the site shows it on both.

## Honors and service

- **Types** (`schema/award-types.yml`). Honors: Member of Note, Hall of Fame, Golden Hammer, Examiner of the Year, Presidential Citation, Jack Greenfield. Service: PTG President, PTG Board, Institute Director, Pre-PTG. Either: PTG Foundation, PTG Auxiliary, Other.
- **Titles.** The year goes in `year`; a range uses the start year, with the range in `when` and in the title written with a dash ("PTG President, 1970–1972"). Awards drop "PTG" and "Crowl-Travis" ("Member of Note", "Golden Hammer Award", "Jack Greenfield Award"); Foundation and Auxiliary keep "PTG", never "PTGF". Man of Note = Member of Note; Man of the Year is type Other.
- **Awards.** Only PTG-related awards (national, PTG Foundation, PTG regional or state) have an `award` file and page. Other awards are type Other with no `award`, shown as plain text. An unfamiliar award: type Other plus an editor note. Award lines from the PTG website (source `award-lines`) win over a bio on the date, except terms of office.
- **Service rows** are kept for: PTG President, Vice President, Secretary-Treasurer (every seat combining both; the separate Recording Secretary and Treasurer seats of 1958–1970 keep their own), Board Director, Regional Vice Presidents (one position, `org` names the region; the region seat pages list them), National Institute Director, PTG Foundation and Auxiliary offices, national ASPT and NAPT offices (Pre-PTG), presidents of other bodies (Other), Journal and headquarters staff.
- **Grouped positions.** `ptj-editorial` (every Journal title, starting "PTJ": PTJ Editor, PTJ Managing Editor …) and `ptg-staff` (every headquarters title, starting "PTG") are one page each, with a table per role. The role is the title without its years; it must be in the position file's `roles` list. A combined printed title (e.g. "Executive Director/Editor") is split into one row per position, with the printed title in the note.
- **Not recorded:** chapter-level awards, RPT, CTE, TEC, life membership, NAPT/ASPT board seats, council delegates, regional convention directors. Chapter offices and committees are `held` links, with no page.

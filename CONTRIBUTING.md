# How to edit this register

Each person is one file in `people/`. The top of the file (between the `---` lines) holds the facts. Below it are the bios and links. Run `python3 scripts/check.py` before you submit a change; it catches most mistakes. Anyone using an AI tool should point it at this file first.

## The golden rules

1. **Bios are word for word.** Copy bio text exactly as printed. Only these changes are allowed:
   - Close up words split by a line-break hyphen ("Sym-phony" becomes "Symphony"). Real hyphenated words stay.
   - Drop `---` dividers.
   - Use `**bold**` and `*italics*` where the source has bold or italics.
2. **Do not guess.** If a fact is not in the source, leave it out. This applies to birth and death years, region and status. Set `status: Deceased` only when the source clearly shows a death (death year, obituary). Set `status: Living` only when the source clearly shows it. Otherwise leave `status` out.
3. **Every claim needs a source.** Put the source in the bio heading (for example `### PTJ October 1981`) or in a connection's `source`. If a change has no source, say so in the pull request.
4. **Flag, do not fix quietly.** When the sources disagree or something is unclear, keep the better-supported version and add a line to `editor_notes` explaining it.

## File layout

```
people/<id>.md        one person; <id> is lowercase letters, digits and hyphens (e.g. van-mourik-jack)
media/<id>/           that person's photos
data/network.yml      people named in bios who have no file yet, and map positions
schema/award-types.yml  the allowed award and service types
templates/            the page design (CSS and JavaScript) the site is built from
scripts/              check.py (rules checker), build_site.py (builds the site into site/)
```

## Front matter

| Field | Rule |
| --- | --- |
| `name` | Display name. If the heading and bio spell it differently, use the bio's spelling. Starts with a capital letter. |
| `sort` | "Last, First". Drop dates like "(1929-2003)". |
| `initials` | Two letters, used when there is no photo. |
| `born`, `died` | Four-digit years. Leave out if unknown. |
| `status` | `Living`, `Deceased`, or leave out. |
| `roles` | From: Technician, Manufacturer, Educator, Author, PTG Leader, Sales / Executive, Concert Technician, Player Piano / Historic. |
| `affiliation` | Chapters, schools, companies, as the bio gives them. |
| `active` | `[first year, last year]`; use `null` for "still active". |
| `honors` | Awards received (see below). |
| `service` | Offices and roles held (see below). |
| `facts` | Short statements taken from the bios. |
| `quote` | One pull quote with its `source` and `by`. |
| `editor_notes` | Things for an editor to check. Hidden from any public version. |
| `photos` | `portrait` and `gallery`, each with `file`, optional `caption`, optional `focus` (`[x, y]` percentages). |
| `connections` | Links to other people: `with` (their file name, or an id in `data/network.yml`), `text`, and a source in the text. |

## Honors and service

Each row has a `year` (leave it out if the source gives none; the checker will flag it), a `type` and a `title`. Allowed types are in `schema/award-types.yml`.

**Honors** (things received): Member of Note, Hall of Fame, Golden Hammer, Examiner of the Year, Presidential Citation, Jack Greenfield.

**Service** (offices held): PTG President, PTG Board, Institute Director, Pre-PTG.

**Either list, decided by the title:** PTG Foundation, PTG Auxiliary, Other. A Foundation *award* goes under honors; a Foundation *President* goes under service. The same applies to the Auxiliary and to Other (an award goes under honors, an office under service).

### Titles

- Format: the award name, with the year in `year`. Ranges use the start year, and the range goes in the title ("PTG President, 1970 to 1972").
- Drop "Crowl-Travis" and "PTG" prefixes: "Member of Note", "Hall of Fame", "Presidential Citation". Jack Greenfield awards read "Jack Greenfield Award". Golden Hammer reads "Golden Hammer Award".
- Spell out "PTG Foundation" and "PTG Auxiliary"; never "PTGF".
- Regional awards named in bios are kept with the region in brackets: "Outstanding Leadership Award (Pacific Northwest Region)", type Other.
- Chapter-level awards are **not** recorded. Neither are RPT, CTE, TEC, Life Membership, Guild Sustaining Member, or Lifetime Achievement unless the maintainer asks.
- An unfamiliar award gets type `Other` and a line in `editor_notes`.
- Only PTG-related awards (national, PTG Foundation, and PTG regional or state awards) have a file in `awards/` and their own page. Other awards (government honors, company, school and other-association awards) are type `Other` with no `award` field: they show as plain text in the person's honors (Sean 11/30).

### What counts as service

- National PTG President and Vice President, with dates when known. Type PTG Board for Vice President.
- Regional Vice President: type PTG Board, title "<Region> RVP" (or "RVP" if the region is unknown).
- National Secretary-Treasurer: type PTG Board. Other national or international secretary offices: type Other. No secretary or treasurer rows for state or regional bodies.
- ASPT and NAPT national offices: type Pre-PTG. Directors of those bodies do not count.
- Institute Director rows only for the national convention institute, not regional seminars. Assistant Institute Directors do not count.
- National Convention Director: type Other. Regional convention director: no row. Council delegate: no row. Chapter and division offices: no row.
- Other organizations' offices (for example NPMA or IAPBT president): type Other.

## Bios and links

- One `### ` heading per bio, written `SOURCE YEAR`: `PTJ October 1981`, `WESTPAC 2014`, `SCRC 2010`, `NAMM Oral History Interview 2015`. "PTG" as a source label is a typo for "PTJ".
- Paragraphs are separated by a blank line. A byline stays as its own paragraph.
- NAMM interviews: the date comes from the NAMM page's own "Interview Date" field, not from a web search. If the page lists several interviews, use the latest.
- Links go under `## Links` as `- [NAMM Oral History Interview, July 17, 2015](https://...)`.
- If an entry has only a bare link and no labeled bio, put the link under Links and leave the bio section empty.

## Photos

- Save images in `media/<id>/` as `portrait.jpg` and `gallery-01.jpg`, `gallery-02.jpg`, and so on.
- `card.jpg` (640 x 480) and `hero.jpg` (440 x 550) are the crops shown on the cards and the person page. They are optional: if they are missing, the build makes them from the portrait, centred on its `focus` point.
- The caption is only the first line printed under a photo. Further lines under it are not captions.
- Do not add photos that were not in the original source.

## Sending a change

1. Edit the file (or add a new one).
2. Run `python3 scripts/check.py`. It must show 0 errors. To see the result, run `python3 scripts/build_site.py` and open `site/index.html`.
3. Open a pull request. In the description, name the source for each fact you added or changed.

## Copyright

The bios are quoted from the Piano Technicians Journal and other publications. Do not add new bio text unless you are sure it may be republished.

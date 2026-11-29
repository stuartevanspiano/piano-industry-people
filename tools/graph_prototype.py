"""One-off: adds graph fields (award/position ids, sources, links, disputes) to the six sample people.
Bios, photos, facts and quotes are left untouched."""
import re, yaml, pathlib
R = pathlib.Path(__file__).resolve().parent.parent

class Flow(dict): pass
class FL(list): pass
yaml.SafeDumper.add_representer(Flow, lambda d, x: d.represent_mapping('tag:yaml.org,2002:map', x, flow_style=True))
yaml.SafeDumper.add_representer(FL, lambda d, x: d.represent_sequence('tag:yaml.org,2002:seq', x, flow_style=True))
yaml.SafeDumper.ignore_aliases = lambda *a: True

def H(**k): return Flow(k)

DATA = {
'cunningham': dict(
  honors=[H(year=1975, type='Member of Note', title='Member of Note', award='member-of-note', source='ptj-1998-02'),
          H(year=1977, type='Hall of Fame', title='Hall of Fame', award='hall-of-fame', source='ptj-1998-02'),
          H(year=1997, type='Golden Hammer', title='Golden Hammer Award', award='golden-hammer', source='ptj-1998-02')],
  service=[H(year=1966, type='PTG Board', title='Southwest Regional Vice President', position='ptg-regional-vice-president', org='southwest-region', when='1966 to 1969', approx=True, source='ptj-1998-02', note='Worked out from "two years later" (after joining in 1964) and "SWRVP ... for three years" (to November 1969).'),
           H(year=1969, type='PTG Board', title='Vice President', position='ptg-vice-president', when='November 1969', source='ptj-1998-02'),
           H(year=1970, type='PTG President', title='PTG President, 1970 to 1972', position='ptg-president', when='1970 to 1972', source='ptj-1998-02')],
  links=[H(link='member of', to='ptg', when='1964-07-04', source='ptj-1998-02', note='Joined at the Annual Convention in Chicago.'),
         H(link='held', to='chapter-president', at='louisiana-chapter', source='ptj-1998-02'),
         H(link='worked with', to='willis-aubrey', what='traveled the Southwest region and formed 14 new chapters', source='ptj-1998-02')],
  flags=['Membership Chairman (1967) is a committee post: not recorded until Committee is decided.']),
'stone': dict(
  honors=[H(year=2002, type='Hall of Fame', title='Hall of Fame', award='hall-of-fame', source='ptj-2014-11'),
          H(year=2003, type='Golden Hammer', title='Golden Hammer Award', award='golden-hammer', source='ptj-2014-11')],
  service=[H(year=1978, type='PTG Board', title='Western Region Vice President', position='ptg-regional-vice-president', org='western-region', when='from June 1978', source='ptj-1981-10'),
           H(year=1981, type='PTG President', title='PTG President, 1981 to 1982', position='ptg-president', when='1981 to 1982', source='ptj-2014-11', note='The bio gives 1981; the end year comes from the existing award line.')],
  links=[H(link='member of', to='ptg', when='1964', source='ptj-2014-11', disputed=True),
         H(link='member of', to='golden-gate-chapter', source='ptj-2014-11'),
         H(link='studied at', to='colorado-state-teachers-college', note='Two years', source='ptj-1981-10'),
         H(link='studied at', to='ottawa-university', note='Graduated', source='ptj-1981-10'),
         H(link='studied at', to='berkeley-baptist-divinity-school', when='to 1951', note='Graduated 1951', source='ptj-1981-10'),
         H(link='worked for', to='first-baptist-church-livermore', as_='Minister', source='ptj-2014-11')],
  disputes=[H(fact='Joined PTG', versions=FL([H(value='April 1965', source='ptj-1981-10'), H(value='1964', source='ptj-2014-11')]), shown='1964', status='to confirm')],
  flags=['Chapter president or vice president of the Golden Gate Chapter for 25 years: the bio does not say which office or when, so not recorded.', 'Bronze Star (World War II) is not an industry honor: not recorded.']),
'crabb': dict(
  honors=[H(year=1990, type='Member of Note', title='Member of Note', award='member-of-note', source='ptj-2017-10'),
          H(year=2006, type='Hall of Fame', title='Hall of Fame', award='hall-of-fame', source='ptj-2017-10'),
          H(year=2017, type='Golden Hammer', title='Golden Hammer Award', award='golden-hammer', source='ptj-2017-10')],
  service=[H(type='PTG Board', title='Southeast Regional Vice President', position='ptg-regional-vice-president', org='southeast-region', source='ptj-2017-10'),
           H(type='Other', title='IAPBT Secretary-Treasurer', position='iapbt-secretary-treasurer', org='iapbt', source='ptj-2017-10')],
  links=[H(link='member of', to='ptg', when='1975', source='ptj-2017-10'),
         H(link='member of', to='iapbt', note='Charter member', source='ptj-2017-10'),
         H(link='taught at', to='crabb-school', when='from 1974', source='ptj-2017-10')],
  flags=['Lifetime Achievement Award from the Atlanta chapter is chapter-level: not recorded.', 'Chapter president, vice president and secretary: the bio does not name the chapter, so not recorded.', 'The school\'s real name is not in the bio.']),
'snyder': dict(
  honors=[H(type='Golden Hammer', title='Golden Hammer', award='golden-hammer', source='ptj-2009-06'),
          H(type='Hall of Fame', title='Hall of Fame', award='hall-of-fame', source='ptj-2009-06'),
          H(type='Other', title='Outstanding National Instructor', award='outstanding-national-instructor', source='ptj-2009-06')],
  service=[H(type='PTG Board', title='PTG Vice President', position='ptg-vice-president', source='ptj-2009-06')],
  links=[H(link='member of', to='reading-lancaster-chapter', note='Charter member', source='ptj-2009-06'),
         H(link='held', to='chapter-secretary', at='reading-lancaster-chapter', source='ptj-2009-06'),
         H(link='held', to='chapter-vice-president', at='reading-lancaster-chapter', source='ptj-2009-06'),
         H(link='held', to='chapter-president', at='reading-lancaster-chapter', source='ptj-2009-06')],
  flags=['No years for any honor or office.']),
'stebbins': dict(
  honors=[H(year=2001, type='Examiner of the Year', title='Examiner of the Year', award='examiner-of-the-year', source='award-lines'),
          H(year=2002, type='Examiner of the Year', title='Examiner of the Year', award='examiner-of-the-year', source='award-lines'),
          H(year=2009, type='Examiner of the Year', title='Examiner of the Year', award='examiner-of-the-year', source='award-lines'),
          H(year=2012, type='Member of Note', title='Member of Note', award='member-of-note', source='ptj-2024-10'),
          H(year=2014, type='Other', title='Lifetime Achievement Award (NEECSO)', award='lifetime-achievement-neecso', at='neecso-2014', source='ptj-2024-10'),
          H(year=2017, type='Hall of Fame', title='Hall of Fame', award='hall-of-fame', source='award-lines', disputed=True),
          H(year=2018, type='Examiner of the Year', title='Examiner of the Year (first "Jack Stebbins Examiner of the Year")', award='examiner-of-the-year', source='scrc-2019'),
          H(year=2024, type='Golden Hammer', title='Golden Hammer Award', award='golden-hammer', source='ptj-2024-10')],
  service=[],
  links=[H(link='member of', to='ptg', when='1984', source='ptj-2024-10'),
         H(link='studied at', to='north-bennet-street-school', when='from fall 1981', source='scrc-2019'),
         H(link='trained under', to='garlick-bill', at='north-bennet-street-school', when='from 1981', source='scrc-2019'),
         H(link='trained under', to='betts-david', at='north-bennet-street-school', when='from 1981', source='scrc-2019'),
         H(link='trained alongside', to='baldassin-rick', at='steinway', when='1986', note='At the Steinway factory, under Bill Garlick', source='ptj-2024-10'),
         H(link='taught at', to='north-bennet-street-school', when='1986 to 2015', as_='Tuning, repairs and regulation', source='serc-2027')],
  disputes=[H(fact='Hall of Fame year', versions=FL([H(value='2016', source='scrc-2019'), H(value='2016', source='ptj-2024-10'), H(value='2017', source='award-lines')]), shown='2017', status='award line rule')],
  flags=['Bio says Examiner of the Year "approximately 6 times"; four years are documented.', 'Chapter President, Nominating, Members\' Rights, Awards and Examinations committees: chapter not named and committees undecided, so not recorded.', 'Jim Coleman Sr. and Michael Travis are named as exam-room colleagues: no link type fits.']),
'gravagne': dict(
  honors=[H(year=1994, type='Member of Note', title='Member of Note', award='member-of-note', source='ptj-2026-06'),
          H(year=2012, type='Hall of Fame', title='Hall of Fame', award='hall-of-fame', source='ptj-2026-06'),
          H(year=2016, type='Other', title='Sid Stone Service Award', award='sid-stone-service-award', source='ptj-2019-10'),
          H(year=2019, type='Golden Hammer', title='Golden Hammer Award', award='golden-hammer', source='ptj-2026-06')],
  service=[],
  links=[H(link='member of', to='ptg', when='1975', source='ptj-2019-10'),
         H(link='held', to='chapter-president', at='new-jersey-chapter', when='1970s', approx=True, source='ptj-2026-06'),
         H(link='held', to='chapter-president', at='new-mexico-chapter', when='late 1980s', approx=True, source='ptj-2026-06'),
         H(link='worked for', to='kawai-america', as_='Technical Service Manager', source='ptj-2026-06'),
         H(link='worked for', to='ptg', as_='Technical Editor of the Piano Technicians Journal; assistant editor for four years', source='ptj-2026-06'),
         H(link='taught at', to='renner-academy', as_='Instructor', source='ptj-2026-06'),
         H(link='studied at', to='william-paterson-university', when='to 1972', note='BA in speech and communication', source='ptj-2019'),
         H(link='studied at', to='penn-state', when='to 1999', note='Mechanical engineering, continuing education', source='ptj-2019')],
  disputes=[H(fact='1989 regional event where he was Institute Director', versions=FL([H(value='South Central Regional Convention', source='ptj-2026-06'), H(value='Southwest Regional Conference', source='ptj-2019-10')]), shown='not recorded', status='to confirm')],
  flags=['Institute Director roles (1989, WestPac III 2013) were regional: not recorded until that question is decided.', 'Married to Peg Gravagne, RPT: no link type for family.']),
}

def fix(d):
    if isinstance(d, dict):
        out = type(d)()
        for k, v in d.items(): out['as' if k == 'as_' else k] = fix(v)
        return out
    if isinstance(d, list): return type(d)(fix(x) for x in d)
    return d

for pid, upd in DATA.items():
    f = R / 'people' / f'{pid}.md'
    t = f.read_text()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', t, re.S)
    fm = yaml.safe_load(m.group(1)); body = m.group(2)
    new = {}
    for k, v in fm.items():
        if k in ('honors', 'service'):
            new[k] = fix(upd[k]); continue
        if k == 'connections': continue
        if k == 'affiliation': continue
        new[k] = v
        if k == 'service':
            pass
    new['links'] = fix(upd['links'])
    if upd.get('disputes'): new['disputes'] = fix(upd['disputes'])
    notes = list(fm.get('editor_notes') or []) + upd.get('flags', [])
    if notes: new['editor_notes'] = notes
    # keep compact flow style for lists that were flow before
    for k in ('roles', 'active'):
        if k in new: new[k] = FL(new[k])
    ph = new.get('photos')
    if ph:
        ph['portrait'] = Flow(ph['portrait']);
        if ph['portrait'].get('focus'): ph['portrait']['focus'] = FL(ph['portrait']['focus'])
        ph['gallery'] = [Flow({**g, **({'focus': FL(g['focus'])} if g.get('focus') else {})}) for g in ph.get('gallery', [])]
    out = '---\n' + yaml.dump(new, Dumper=yaml.SafeDumper, allow_unicode=True, sort_keys=False, width=1000) + '---\n' + body
    f.write_text(out)
print('ok')

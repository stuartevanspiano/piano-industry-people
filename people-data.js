/* People data. Edit names, honors, roles and facts here. */
var PEOPLE = [
 { id:'cunningham', sort:'Cunningham, J. C. “Jess”', name:'J. C. “Jess” Cunningham', init:'JC', born:1918, died:1997, status:'Deceased',
   roles:['PTG Leader','Technician'], affil:'Louisiana Chapter, founder', active:[1964,1997],
   honors:[
     {y:1969,t:'office',l:'Vice President'},
     {y:1970,t:'office',l:'PTG President, 1970 to 1972'},
     {y:1975,t:'mon',l:'Member of Note'},
     {y:1977,t:'hof',l:'Hall of Fame'},
     {y:1997,t:'gh',l:'Golden Hammer Award'} ],
   undated:[],
   facts:[
     'Joined PTG on July 4, 1964, and formed the first Louisiana chapter 22 days later with 17 recruits.',
     'Traveled with Aubrey Willis and formed 14 new chapters across the Southwest region.',
     'PTG membership grew from 900 to over 1,800 in 1968, the year after he became first membership chairman.',
     'Helped shape the Golden Hammer, Member of Note and Hall of Fame awards, then received all three.' ],
   quote:{ text:'Jess joined PTG July 4, 1964, in Chicago at the Annual Convention. He got excited about recruiting new members for PTG, and by July 26th, 1964, he had recruited 17 new members and formed the first Louisiana PTG chapter.', src:'PTJ February 1998', by:'Gary A. Neie, RPT' },
   notes:[] },

 { id:'stone', sort:'Stone, Sidney O.', name:'Sidney O. Stone', init:'SS', born:1919, died:2014, status:'Deceased',
   roles:['Technician','Educator','Author','PTG Leader'], affil:'Golden Gate Chapter', active:[1964,2014],
   honors:[
     {y:1978,t:'office',l:'Western Region Vice President'},
     {y:1981,t:'office',l:'PTG President, 1981 to 1982'},
     {y:2002,t:'hof',l:'Hall of Fame'},
     {y:2003,t:'gh',l:'Golden Hammer Award'} ],
   undated:[],
   facts:[
     'Earned a Bronze Star in World War II, later graduated from Berkeley Baptist Divinity School (1951) and became a minister.',
     'Elected Western Region vice president in June 1978, and PTG president in 1981.',
     'The Sid Stone Service Award has been given since 2001 by the California State Conference.',
     'Kept a display of "The World\'s Largest Collection of Business Cards for Piano Tuner-Technicians" at conventions.' ],
   quote:{ text:'When people ask "How poor were you?" he says, "We were so poor that, whenever mother made raisin bread, the kids fought over who got the slice with the raisin in it."', src:'PTJ October 1981', by:'Know Your Officers' },
   notes:[ 'The 1981 profile says he joined PTG in April 1965. The 2014 obituary says 1964. Timeline uses 1964.' ] },

 { id:'gravagne', sort:'Gravagne, Nicholas “Nick” Vincent', name:'Nicholas “Nick” Vincent Gravagne', init:'NG', born:1949, died:2026, status:'Deceased',
   roles:['Technician','Educator','Author'], affil:'Kawai America; Renner Academy', active:[1973,2026],
   honors:[
     {y:1994,t:'mon',l:'Member of Note'},
     {y:2012,t:'hof',l:'Hall of Fame'},
     {y:2016,t:'other',l:'Sid Stone Award'},
     {y:2019,t:'gh',l:'Golden Hammer Award'} ],
   undated:[],
   facts:[
     'Wrote the "Good Vibrations" series for the Journal (1987 to 1993) and started "Action Geometry" in 2018.',
     'Waited 25 years between Member of Note (1994) and the Golden Hammer (2019).',
     'Built action geometry, key-weigh-off and rib analysis programs, and made hundreds of custom soundboards.',
     'Played drums and sang professionally, including with the A440 Band.' ],
   quote:{ text:'Colleagues and students remember him as a brilliant instructor who could condense even the most complicated subjects and present them in a way that even a six-year-old could understand.', src:'PTJ June 2026', by:'Michael Spreeman, RPT' },
   notes:[] },

 { id:'crabb', sort:'Crabb, Larry', name:'Larry Crabb', init:'LC', born:null, died:null, status:'Living',
   roles:['Technician','Educator','PTG Leader'], affil:'Larry Crabb piano technology school (founder, 1974); Atlanta Chapter', active:[1972,null],
   honors:[
     {y:1990,t:'mon',l:'Member of Note'},
     {y:2006,t:'hof',l:'Hall of Fame'},
     {y:2017,t:'gh',l:'Golden Hammer Award'} ],
   undated:['Southeast Regional Vice President','IAPBT Secretary/Treasurer (founding member)'],
   facts:[
     'Has lectured in 12 countries, from Australia to Switzerland.',
     'Started his own piano technology school in 1974 and joined PTG in 1975.',
     'Too ill to attend in 2017, so his Golden Hammer was presented early and shown as a video at the opening ceremony.',
     'Conducted a barbershop chorus at conventions for more than 30 years; the chorus now carries his name.' ],
   quote:{ text:'For more than 30 years, as a volunteer and in addition to the service to our organization already mentioned, he faithfully conducted a barbershop chorus that performed each year for our membership, and that has now been named in his honor.', src:'PTJ October 2017', by:'Remarks by Rick Baldassin, RPT' },
   notes:[ 'Two offices (Southeast Regional Vice President, IAPBT Secretary/Treasurer) have no year in the bio.' ] },

 { id:'snyder', sort:'Snyder, Willis', name:'Willis Snyder', init:'WS', born:null, died:2009, status:'Deceased',
   roles:['Technician','Educator'], affil:'Reading-Lancaster Chapter', active:[1956,2009],
   honors:[],
   undated:['Golden Hammer','Hall of Fame','Outstanding National Instructor','National PTG Vice President'],
   facts:[
     'Entered piano service in 1956 and ran his tuning and repair business in Robesonia, Pennsylvania, for 50 years.',
     'Taught classes at every level of PTG for 30 years.',
     'Served in Patton\'s army and earned two Bronze Stars.',
     'Bowled a perfect game in 1995.' ],
   quote:{ text:'Willis Snyder will be missed whenever piano technicians meet.', src:'PTJ June 2009', by:'Chris Solliday, RPT' },
   notes:[ 'The obituary names four honors but gives no years, so none can be placed on the timeline yet.' ] },

 { id:'stebbins', sort:'Stebbins, Jack', name:'Jack Stebbins', init:'JS', born:null, died:null, status:'',
   roles:['Technician','Educator'], affil:'North Bennet Street School', active:[1981,null],
   honors:[
     {y:2001,t:'exam',l:'Examiner of the Year'},
     {y:2002,t:'exam',l:'Examiner of the Year'},
     {y:2009,t:'exam',l:'Examiner of the Year'},
     {y:2012,t:'mon',l:'Member of Note'},
     {y:2017,t:'hof',l:'Hall of Fame'},
     {y:2018,t:'exam',l:'Examiner of the Year (first "Jack Stebbins Examiner of the Year")'},
     {y:2024,t:'gh',l:'Golden Hammer Award'} ],
   undated:[],
   facts:[
     'Taught at North Bennet Street School for 29 years; over 400 students.',
     'Won Examiner of the Year four times in the photo captions, and in 2018 the award was renamed for him.',
     'Trained alongside Rick Baldassin at the Steinway factory in 1986.',
     'Legend says he has administered more tuning exams than anyone living.' ],
   quote:{ text:'He loves to tune pianos and loves to teach others how to tune.', src:'PTJ October 2024', by:'Golden Hammer speech by Rick Baldassin, RPT' },
   notes:[ 'Hall of Fame: the 2019 bio says 2016, the award line says 2017. The award line is used here.',
           'Bio says Examiner of the Year "approximately 6 times"; four years are documented.',
           'Living or deceased is not recorded.' ] }
];

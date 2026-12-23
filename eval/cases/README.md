# Published cases: how they were chosen

Collected on 2026-12-23, during planning, before any code was written. **None of the new cases had been run
through any ranking, search or AI model when this list was committed.**

| File | Cases | Counted in the claim? |
|---|---|---|
| `new.json` | 18 | yes, only these |
| `tuning.json` | 6 | no; used to choose settings, reported separately |
| `lion.json` | 1 | no; run last and reported on its own |

## Rules

1. A case goes in if a published report gives **a place clue** and **a confirmed home**. Hard cases go in too.
2. A place clue is a place name, a district or state, a named landmark or a travel time that the person gave
   before being reunited. Food, language, buildings and trades are recorded as `other` and are not scored.
3. Clue kinds: `name` is what they called their own village, town or area. `near` is any other place they
   named, including a town given because they could not name their village. `region` is a district or state.
4. If a report prints only the confirmed spelling, we use it and note "spelling as reported". That makes the
   case easier than it was in real life.
5. If the exact home is on none of our maps, its position is the centre of its sub-district or district, and
   the case says so.
6. No case is dropped, swapped or edited after a result has been seen.
7. No person is named here, except Saroo Brierley, who has published his own story.

**What counts as a hit:** the suggested place is within 30 km of the confirmed place, or inside its reported
sub-district.

**Known weakness:** clues are taken from news reports, which may have tidied up what was said. Seven of the
18 use the spelling as reported. `new-02` was coded from search excerpts, because the page would not open.

## Searches

All were run on 2026-12-23. Names of private people and individual officers are replaced with a role in
square brackets.

**First round**
1. missing child reunited with family after years remembered only village name Google Maps police India
2. boy reunited with parents after years mispronounced village name anti human trafficking unit traced home India
3. woman reunited with family after decades remembered name of village shelter home traced district India
4. ham radio West Bengal Radio Club traced family missing person could only say village name
5. lost as child boarded wrong train reunited family years later remembered railway station name village India
6. [officer] Panchkula anti human trafficking unit reunited child vague memory village temple river clue
7. man returns home after 20 years lost in childhood recalled village name school landmark found family India
8. speech impaired OR mentally ill person reunited family rehabilitation foundation "name of his village" clue traced Shraddha Karjat

**Second round**
1. [woman] Moradabad fair 1975 reunited 49 years remembered uncle village Chutidar Azamgarh Mau police Rampur school
2. Khurja village girl Kirti Nagar e-rickshaw Google Maps Siddharthnagar Sonbarsa nearby village names police found father
3. Agra siblings [children] lost 13 years reunited mother [activist] Bilaspur school name Jagdishpura
4. [boy] Chaibasa Kerala 13 years reunited village name block West Singhbhum
5. Noida police 11-year-old girl Salarpur Jarcha Google Maps reunited June 2021
6. child reunited family years later children's home counsellor remembered village name similar sounding found on Google district traced sarpanch 2024 2025 2026
7. सालों बाद परिवार से मिला बचपन में बिछड़ा गांव का नाम याद था गूगल मैप से मिला घर
8. adopted abroad from India found birth village remembered name of village or railway station childhood memory search family reunited

**Filling gaps in cases already found**
1. [woman] Chorabasti Bokaro woman 37 years ham radio Bakkhali Chandankiyari village husband [husband]
2. [man] 22 years missing "Bala Chowk" oil mill village Muzaffarnagar maternal grandfather [officer] village name
3. Google Maps UP cops help lost Kanpur woman mental health issue reunite with kin December 2022 village name
4. elderly Karnataka woman reunited with kin after use of Google search ChatGPT village name Maharashtra ashram

The search stopped there because time ran out, not because the cases did.

## Left out, and why

Every other reunion report that we opened is listed here.

**The report does not say what place the person remembered**
- Woman from Minakhan, West Bengal: [The Tribune, 2023-09-10](https://www.tribuneindia.com/news/trending/amateur-radio-club-traces-bengal-woman-presumed-dead-for-over-a-decade-in-rajasthan-543031)
- Man from Ukharda, Chandrapur: [Deccan Chronicle, 2026-11-25](https://www.deccanchronicle.com/nation/son-lost-for-25-years-reunited-with-his-family-2007929)
- Woman from Vajare: [Telangana Today, 2026-07-03](https://telanganatoday.com/google-search-helps-trace-family-of-missing-maharashtra-woman)
- Woman from Ranebennur: [Deccan Chronicle, 2026-10-26](https://www.deccanchronicle.com/southern-states/karnataka/elderly-karnataka-woman-reunited-with-kin-after-use-of-google-search-chatgpt-1999011)
- Woman from Parbhani: [DT Next, 2026-11-14](https://www.dtnext.in/news/national/ai-tools-google-search-help-reunite-45-year-old-woman-with-family-in-maharashtra)
- Man reunited at Agra after 15 years: [Deccan Herald, 2019-03-15](https://www.deccanherald.com/man-reunites-with-family-after-15-years-723466.html)

**The home is not named, or only its state or district is**
- Man at Tatapani, near Shimla: [The Tribune, 2021-06-23](https://www.tribuneindia.com/news/chandigarh/two-girls-among-three-reunited-with-families-272679)
- Woman missing for 8 years: [ARNewsline, 2025-07-17](https://www.arnewsline.org/news-text/2025/7/17/hams-reunite-missing-daughter-with-family-after-8-years)
- Woman from Uttar Pradesh: [Deccan Herald, 2025-05-19](https://www.deccanherald.com/india/maharashtra/missing-mentally-ill-woman-reunited-with-family-using-google-search-3547043)
- Woman from Dhemaji, Assam: [Business Standard, 2017-03-07](https://www.business-standard.com/article/pti-stories/assamese-woman-reunited-with-family-after-16-years-117030700768_1.html)
- Woman who said "Duj", Uttar Pradesh: [International Business Times, 2026-03-21](https://www.ibtimes.co.in/declared-dead-found-alive-missing-woman-reunited-family-after-11-years-poonch-899698)
- A child who remembered only unnamed features: Hope and Homes for Children, 2022-03-03

**No place clue: found through language, a photo, Aadhaar, a tattoo, a phone number or police records**
- Woman from Wardha at Sonepat: [The Tribune, 2025-01-19](https://www.tribuneindia.com/news/haryana/missing-for-15-years-mahrashtra-woman-united-with-parents-in-sonepat) and [2025-01-18](https://www.tribuneindia.com/news/haryana/haryana-police-reunite-missing-girl-with-parents-after-15-years)
- Woman from Tamil Nadu: The News Minute, 2018-04-06
- Man from Mayurbhanj and a second person: [Millennium Post, 2024-07-04](https://www.millenniumpost.in/bengal/bengal-ham-radio-helps-connect-two-lost-persons-with-family-members-570482)
- Woman from Palamu, whose recorded address was wrong: [The Tribune, 2024-12-04](https://www.tribuneindia.com/news/india/ham-radio-helps-locate-mentally-disturbed-jailed-womans-family-in-jharkhand)
- Boy from Farrukhabad at Kurukshetra: [The Tribune, 2018-11-28](https://m.tribuneindia.com/article/boy-reunited-with-parents/689888)
- Hearing-impaired teenager: [ARNewsline, 2026-07-09](https://www.arnewsline.org/news-text/2026/7/9/indian-hams-network-helps-hearing-and-speech-impaired-teen)
- Hearing-impaired boy from West Bengal: [Devdiscourse, 2026-05-23](https://www.devdiscourse.com/article/health/3918875-hearing-impaired-boy-from-west-bengal-reunited-with-family-after-2-years)
- Boy from Panipat, aged 5: [The Tribune, 2018-09-13](https://www.tribuneindia.com/news/archive/chandigarh/5-year-old-panipat-boy-reunited-with-his-family-652133)
- Two sisters in Kerala: [Deccan Herald, 2011-06-16](https://www.deccanherald.com/india/kerala-sisters-lost-and-found-after-eight-years-163428.html)
- Child missing for six years: [Deccan Herald, 2018-06-23](https://www.deccanherald.com/india/missing-child-reunited-family-676529.html)
- Man in Durham, North Carolina: [WRAL, 2011-09-21](https://www.wral.com/news/local/story/10164801/)
- Man identified by a tattoo: Open magazine, 2013-12-07
- Other reports opened and rejected for the same reason: [Business Standard, 2013-05-13](https://www.business-standard.com/article/pti-stories/eight-year-old-missing-girl-reunited-with-family-113051300708_1.html); [The Tribune, 2021-07-16](https://www.tribuneindia.com/news/chandigarh/12-year-old-boy-reunited-with-family-283750); The Tribune, 2024-12-24 (a woman from Karnataka); [Siasat, 2025-08-05](https://www.siasat.com/telangana-boy-gone-missing-at-12-reunited-with-family-after-23-years-3254847/amp/); [Millennium Post, 2019-04-29](https://www.millenniumpost.in/kolkata/radio-signals-reach-homes-of-missing-persons-351116)

**Found home by going there in person**
- Man from Dharmasthala: Asianet Newsable, 2026-06-12

**The misspelling was a police record, not the person's memory**
- Boy from Badaun: [Deccan Herald, 2015-04-18](https://www.deccanherald.com/archives/boy-missing-two-years-reunited-2123053). He said only "Delhi", and no Delhi address is reported.

**The page would not open, so we could not check it**
- Woman from Kanpur in Noida, 2022: [LatestLY](https://www.latestly.com/agency-news/india-news-google-maps-up-cops-help-lost-kanpur-woman-with-mental-health-issue-reunite-with-kins-4566904.html) and [Daily Pioneer](https://www.dailypioneer.com/2022/state-editions/30-year-old-woman-reunited-with-her-family-after-2-months.html)
- Minor reunited after 10 years: [Siasat](https://www.siasat.com/minor-reunited-with-family-after-10-years-2597998)
- Man missing for 27 years, Bareilly: [LatestLY](https://www.latestly.com/agency-news/india-news-missing-for-27-years-mentally-challenged-man-reunites-with-family-in-bareilly-6993435.html)
- [Hindustan Times, 2018-09-20](https://www.pressreader.com/india/hindustan-times-bathinda/20180920/281797104909058)

**Already a tuning case**
- Woman from Khajra, Sagar district

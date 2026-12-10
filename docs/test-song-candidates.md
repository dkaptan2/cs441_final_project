# 160 final-test songs

Each of the eight genre groups has 20 songs: 10 for Alp to collect and 10 for Deniz. Rows marked **(core)** form a balanced 80-song subset, 5 per person per genre, to collect first if time is short. The same list is in [`data/manifests/test-songs.csv`](../data/manifests/test-songs.csv), which the import command reads. Linked titles open a U.S. Apple catalog page that identifies the exact recording.

1. Get the studio version of each song: an "Official Audio" or "Artist - Topic" upload rather than a music video, live version or remix. Convert it once to MP3 at 320 kbps.
2. Start each file name with its song number, for example `S152.mp3` or `S152 Daft Punk - Around the World.mp3`, and put every file in one folder on the computer with the trained models.
3. Follow **Batch import and labeling** in the [user guide](user-guide.md) to import the songs, export listening excerpts, label them independently and resolve disagreements.

The genre headings are only for finding songs. Both teammates label every song from its 30-second excerpt, and the final label is what you hear, not the heading. If a recording is unavailable or unusable, log the reason and replace it before freezing. Report the counts you actually labeled, even if they differ from 20 per genre.

150 of these artists were screened by name against all 8,000 FMA-small tracks. Ten replacements made on December 10, 2026 (S002, S007, S034, S038, S068, S072, S079, S080, S087, S142) are clearer examples of their genre; check every artist with `check-fma` from the user guide. The freeze step also refuses any test artist that appears in the models' training data. These are recognizable commercial releases, so describe that population in your report. Possible overlap with the audio used to pretrain PANNs is unknown.

[Electronic](#electronic) · [Experimental](#experimental) · [Folk](#folk) · [Hip-Hop](#hip-hop) · [Instrumental](#instrumental) · [International](#international) · [Pop](#pop) · [Rock](#rock)

## Electronic

Dance and electronic production, from house and techno to dubstep and drum & bass.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S152 | Daft Punk | [Around the World](https://music.apple.com/us/album/around-the-world/696884422?i=696886431) | Alp (core) |
| S002 | Jeff Mills | The Bells | Alp (core) |
| S051 | Faithless | [Insomnia](https://music.apple.com/us/song/insomnia/557828921) | Alp |
| S138 | Avicii | [Levels](https://music.apple.com/us/album/levels/1440787344?i=1440787349) | Deniz (core) |
| S123 | Swedish House Mafia | [Greyhound](https://music.apple.com/us/album/greyhound/6798410313?i=6798410316) | Deniz |
| S111 | Skrillex | [Scary Monsters and Nice Sprites](https://music.apple.com/us/album/scary-monsters-and-nice-sprites/409001929?i=409001935) | Alp (core) |
| S092 | deadmau5 | [Strobe](https://music.apple.com/us/album/strobe/1824106689?i=1824106741) | Alp |
| S016 | Justice | [Genesis](https://music.apple.com/us/album/genesis/259751732?i=259751738) | Deniz |
| S090 | Eric Prydz | [Pjanoo (Club Mix)](https://music.apple.com/us/album/pjanoo-club-mix/1216951593?i=1216952171) | Deniz |
| S129 | Robert Miles | [Children (Dream Version)](https://music.apple.com/us/album/children-dream-version/270572717?i=270572798) | Alp (core) |
| S119 | Darude | [Sandstorm](https://music.apple.com/us/album/sandstorm/271969629?i=271969650) | Deniz (core) |
| S134 | Jamie xx | [Gosh](https://music.apple.com/us/album/gosh/1525506447?i=1525506452) | Deniz (core) |
| S033 | Fatboy Slim | [Right Here, Right Now](https://music.apple.com/us/album/right-here-right-now/714927896?i=714928131) | Alp |
| S056 | Disclosure | [When A Fire Starts To Burn](https://music.apple.com/us/album/when-a-fire-starts-to-burn/1440859266?i=1440859517) | Deniz |
| S096 | The Crystal Method | [Busy Child](https://music.apple.com/us/album/busy-child/1440899631?i=1440899757) | Deniz |
| S020 | The Orb | [Little Fluffy Clouds](https://music.apple.com/us/album/little-fluffy-clouds/1452851519?i=1452851522) | Alp |
| S013 | Kraftwerk | [The Robots](https://music.apple.com/us/album/the-robots/726157248?i=726157329) | Deniz (core) |
| S093 | Bicep | [Glue](https://music.apple.com/us/album/glue/1240586047?i=1240586502) | Alp (core) |
| S042 | Underworld | [Two Months Off](https://music.apple.com/us/album/two-months-off/1444033772?i=1444034223) | Deniz (core) |
| S143 | Pendulum | [Watercolour](https://music.apple.com/us/album/watercolour/369711549?i=369711557) | Alp |

## Experimental

Sound collage, noise, tape music, avant-garde vocal work and other unconventional structures. Mostly spoken tracks were left out because FMA files those under Spoken, a genre the models do not train on.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S103 | The Beatles | [Revolution 9](https://music.apple.com/us/album/revolution-9/1441133180?i=1441134482) | Alp (core) |
| S068 | Edgard Varèse | Poème électronique | Deniz |
| S073 | Pink Floyd | [Several Species of Small Furry Animals Gathered Together In a Cave and Grooving with a Pict](https://music.apple.com/us/album/several-species-of-small-furry-animals-gathered/1065978159?i=1065979026) | Deniz (core) |
| S102 | Björk | [Ancestors](https://music.apple.com/us/album/ancestors/21393649?i=21393726) | Alp |
| S149 | Laurie Anderson | [O Superman](https://music.apple.com/us/album/o-superman/261604943?i=261605086) | Alp (core) |
| S050 | Sonic Youth | [Providence](https://music.apple.com/us/album/providence/520335802?i=520336070) | Deniz |
| S087 | Diamanda Galás | Wild Women with Steak Knives | Deniz (core) |
| S034 | Lou Reed | Metal Machine Music, Pt. 1 | Alp |
| S094 | The Mothers of Invention | [The Chrome Plated Megaphone of Destiny](https://music.apple.com/us/album/the-chrome-plated-megaphone-of-destiny/1443746670?i=1443746888) | Deniz |
| S045 | Aphex Twin | [Gwarek2](https://music.apple.com/us/album/gwarek2/282559693?i=282559897) | Alp (core) |
| S128 | Animal Collective | [Visiting Friends](https://music.apple.com/us/album/visiting-friends/1484067224?i=1484067231) | Deniz |
| S043 | Arca | [Mutant](https://music.apple.com/us/album/mutant/1049134484?i=1049134882) | Alp |
| S025 | Oneohtrix Point Never | [Sticky Drama](https://music.apple.com/us/album/sticky-drama/1035616150?i=1035616163) | Deniz (core) |
| S132 | Scott Walker | [Clara](https://music.apple.com/us/album/clara/146424124?i=146424133) | Alp |
| S053 | Steve Reich | [Come Out](https://music.apple.com/us/album/come-out/1806198214?i=1806198216) | Alp (core) |
| S146 | The Residents | [Constantinople](https://music.apple.com/us/album/constantinople/1204945518?i=1204945521) | Alp |
| S142 | Karlheinz Stockhausen | Gesang der Jünglinge | Deniz (core) |
| S007 | Pierre Schaeffer | Étude aux chemins de fer | Alp (core) |
| S137 | Kate Bush | [Waking the Witch](https://music.apple.com/us/album/waking-the-witch/1675375084?i=1675375390) | Deniz |
| S157 | Einstürzende Neubauten | [Armenia](https://music.apple.com/us/song/armenia/1218379544) | Deniz (core) |

## Folk

Acoustic storytelling, traditional ballads, folk rock and contemporary folk.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S028 | Bob Dylan | [The Times They Are A-Changin'](https://music.apple.com/us/album/the-times-they-are-a-changin/159476281?i=159476284) | Alp (core) |
| S018 | Joni Mitchell | [Both Sides, Now](https://music.apple.com/us/album/both-sides-now/74769392?i=74769301) | Deniz (core) |
| S077 | Joan Baez | [Diamonds And Rust](https://music.apple.com/us/album/diamonds-and-rust/1469550332?i=1469550556) | Deniz |
| S116 | Simon & Garfunkel | [Scarborough Fair / Canticle](https://music.apple.com/us/album/scarborough-fair-canticle/1467438660?i=1467438670) | Alp (core) |
| S037 | Nick Drake | [Pink Moon](https://music.apple.com/us/song/pink-moon/1567147189) | Alp (core) |
| S160 | Tracy Chapman | [Fast Car](https://music.apple.com/us/album/fast-car/79565550?i=79565507) | Deniz (core) |
| S083 | Leonard Cohen | [Suzanne](https://music.apple.com/us/album/suzanne/1826864082?i=1826864089) | Alp |
| S130 | Cat Stevens | [Father and Son](https://music.apple.com/us/album/father-and-son/1535560790?i=1535561410) | Deniz |
| S032 | Gordon Lightfoot | [If You Could Read My Mind](https://music.apple.com/us/album/if-you-could-read-my-mind/342282052?i=342282159) | Alp |
| S014 | The Kingston Trio | [Tom Dooley](https://music.apple.com/us/album/tom-dooley/1442262466?i=1442262980) | Deniz (core) |
| S058 | Peter, Paul and Mary | [Puff, the Magic Dragon](https://music.apple.com/us/album/puff-the-magic-dragon/302068401?i=302068444) | Deniz |
| S015 | Woody Guthrie | [This Land Is Your Land](https://music.apple.com/us/album/this-land-is-your-land/125968823?i=125968828) | Alp (core) |
| S110 | Townes Van Zandt | [Poncho & Lefty](https://music.apple.com/us/album/poncho-lefty/1443479509?i=1443479861) | Alp |
| S026 | John Prine | [Angel From Montgomery](https://music.apple.com/us/album/angel-from-montgomery/1018524551?i=1018524564) | Deniz |
| S121 | Fairport Convention | [Matty Groves](https://music.apple.com/us/album/matty-groves/1440927920?i=1440927925) | Deniz (core) |
| S155 | Fleet Foxes | [White Winter Hymnal](https://music.apple.com/us/album/white-winter-hymnal/281086394?i=281086428) | Alp (core) |
| S076 | Bon Iver | [Skinny Love](https://music.apple.com/us/album/skinny-love/947059824?i=947059829) | Deniz (core) |
| S023 | Iron & Wine | [Naked As We Came](https://music.apple.com/us/album/naked-as-we-came/5644896?i=5644874) | Alp |
| S071 | The Lumineers | [Ho Hey](https://music.apple.com/us/album/ho-hey/1754219081?i=1754219314) | Deniz |
| S095 | Rhiannon Giddens | [At the Purchaser's Option](https://music.apple.com/us/album/at-the-purchasers-option/1179556528?i=1179556532) | Alp |

## Hip-Hop

Rapped performances and beat-driven tracks from several eras and regions.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S141 | Kendrick Lamar | [HUMBLE.](https://music.apple.com/us/album/humble/1440881722?i=1440882165) | Alp (core) |
| S113 | Missy Elliott | [Get Ur Freak On](https://music.apple.com/us/song/get-ur-freak-on/83134182) | Deniz (core) |
| S131 | Nas | [N.Y. State of Mind](https://music.apple.com/us/album/n-y-state-of-mind/856131729?i=856131732) | Alp (core) |
| S097 | Outkast | [Ms. Jackson](https://music.apple.com/us/song/ms-jackson/255836745) | Deniz (core) |
| S049 | The Notorious B.I.G. | [Juicy](https://music.apple.com/us/album/juicy/204669415?i=204669680) | Alp |
| S038 | Nujabes | Aruarian Dance | Alp (core) |
| S106 | JAY-Z | [99 Problems](https://music.apple.com/us/album/99-problems/1440632265?i=1440632660) | Deniz |
| S127 | Lauryn Hill | [Doo Wop (That Thing)](https://music.apple.com/us/album/doo-wop-that-thing/1276760743?i=1276760748) | Alp (core) |
| S052 | Eminem | [Lose Yourself](https://music.apple.com/us/album/lose-yourself/1440903339?i=1440903439) | Alp |
| S122 | Dr. Dre | [Still D.R.E. (feat. Snoop Dogg)](https://music.apple.com/us/album/still-d-r-e-feat-snoop-dogg/1444156266?i=1444156738) | Deniz (core) |
| S150 | A Tribe Called Quest | [Can I Kick It?](https://music.apple.com/us/album/can-i-kick-it/1806751228?i=1806751241) | Alp |
| S135 | Wu-Tang Clan | [C.R.E.A.M. (Cash Rules Everything Around Me)](https://music.apple.com/us/song/c-r-e-a-m-cash-rules-everything-around-me/269843734) | Deniz (core) |
| S089 | J. Cole | [No Role Modelz](https://music.apple.com/us/album/no-role-modelz/1600772499?i=1600773036) | Deniz |
| S070 | Travis Scott | [SICKO MODE](https://music.apple.com/us/album/sicko-mode/1421658111?i=1421658123) | Alp |
| S117 | Cardi B | [Bodak Yellow](https://music.apple.com/us/album/bodak-yellow/1368105671?i=1368105797) | Deniz |
| S099 | Megan Thee Stallion | [Savage](https://music.apple.com/us/album/savage/1501739777?i=1501739781) | Alp |
| S153 | Tyler, The Creator | [Yonkers](https://music.apple.com/us/song/yonkers/433409590) | Deniz (core) |
| S031 | LL COOL J | [Mama Said Knock You Out](https://music.apple.com/us/album/mama-said-knock-you-out/1443010827?i=1443011616) | Deniz |
| S125 | Future | [Mask Off](https://music.apple.com/us/song/mask-off/1253106277) | Deniz |
| S144 | Run-DMC | [It's Tricky](https://music.apple.com/us/album/its-tricky/254344779?i=254344790) | Alp (core) |

## Instrumental

Film and game scores, piano, new age and ambient music, following the project’s FMA definition.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S078 | John Williams | [The Imperial March (Darth Vader's Theme)](https://music.apple.com/us/album/the-imperial-march-darth-vaders-theme/1375815586?i=1375815602) | Alp (core) |
| S055 | Hans Zimmer | [Time](https://music.apple.com/us/album/time/380349905?i=380350246) | Alp |
| S057 | Ennio Morricone | [Gabriel's Oboe](https://music.apple.com/us/album/gabriels-oboe/714408074?i=714408605) | Deniz (core) |
| S062 | Vangelis | [Chariots of Fire (Titles)](https://music.apple.com/us/album/chariots-of-fire-titles/1450958543?i=1450958727) | Alp |
| S001 | Ryuichi Sakamoto | [Merry Christmas Mr. Lawrence](https://music.apple.com/us/album/merry-christmas-mr-lawrence/1500818100?i=1500818105) | Alp (core) |
| S003 | Joe Hisaishi | [One Summer's Day](https://music.apple.com/us/album/one-summers-day/883501721?i=883501723) | Deniz (core) |
| S069 | Michael Giacchino | [Married Life](https://music.apple.com/us/album/married-life/1440617705?i=1440617708) | Deniz |
| S115 | Thomas Newman | [American Beauty](https://music.apple.com/us/album/american-beauty/1437293429?i=1437293471) | Alp |
| S012 | Trent Reznor and Atticus Ross | [Hand Covers Bruise](https://music.apple.com/us/album/hand-covers-bruise/395740920?i=395740925) | Deniz (core) |
| S030 | Justin Hurwitz | [Mia & Sebastian's Theme](https://music.apple.com/us/album/mia-sebastians-theme/1440863506?i=1440863816) | Deniz |
| S048 | Alan Silvestri | [Forrest Gump Suite](https://music.apple.com/us/album/forrest-gump-suite/418556875?i=418557001) | Deniz |
| S035 | George Winston | [Thanksgiving](https://music.apple.com/us/album/thanksgiving/1491090471?i=1491090472) | Alp |
| S140 | Yanni | [One Man's Dream](https://music.apple.com/us/album/one-mans-dream/255942301?i=255942465) | Deniz (core) |
| S120 | Max Richter | [On The Nature Of Daylight](https://music.apple.com/us/album/on-the-nature-of-daylight/1368089903?i=1368090483) | Deniz |
| S147 | Ludovico Einaudi | [Nuvole Bianche](https://music.apple.com/us/album/nuvole-bianche/1440762051?i=1440762319) | Alp (core) |
| S059 | Yiruma | [River Flows In You](https://music.apple.com/us/album/river-flows-in-you/1436677753?i=1436677761) | Deniz |
| S066 | Yann Tiersen | [Comptine d'un autre été, l'après-midi](https://music.apple.com/us/song/comptine-dun-autre-%C3%A9t%C3%A9-lapr%C3%A8s-midi/1575400467) | Alp |
| S091 | Brian Eno | [An Ending (Ascent)](https://music.apple.com/us/album/an-ending-ascent/714861155?i=714861225) | Alp (core) |
| S109 | C418 | [Sweden](https://music.apple.com/us/album/sweden/1867885113?i=1867885632) | Deniz (core) |
| S074 | Gustavo Santaolalla | [The Last of Us](https://music.apple.com/us/album/the-last-of-us/655118434?i=655118443) | Alp (core) |

## International

The project uses this broad FMA grouping for several distinct musical traditions. The final label depends on what you hear. Language and nationality alone do not determine it.

| ID | Primary artist | Recording | Musical tradition to explore | Collector |
| --- | --- | --- | --- | --- |
| S019 | Bob Marley & The Wailers | [Three Little Birds](https://music.apple.com/us/album/three-little-birds/1625213430?i=1625213809) | Jamaican roots reggae | Alp (core) |
| S006 | Toots & The Maytals | [Pressure Drop](https://music.apple.com/us/album/pressure-drop/1535475638?i=1535475657) | Jamaican reggae | Deniz (core) |
| S159 | Celia Cruz | [La Vida Es Un Carnaval](https://music.apple.com/us/album/la-vida-es-un-carnaval/1771348375?i=1771348673) | Salsa | Alp (core) |
| S017 | Héctor Lavoe | [El Cantante](https://music.apple.com/us/album/el-cantante/1701025335?i=1701025846) | Salsa | Deniz |
| S151 | Juan Luis Guerra 4.40 | [Ojalá Que Llueva Cafe](https://music.apple.com/us/album/ojal%C3%A1-que-llueva-cafe/19468947?i=19468935) | Dominican merengue | Alp |
| S022 | Carlos Vives | [La Gota Fría](https://music.apple.com/us/album/la-gota-fr%C3%ADa/1543991915?i=1543991935) | Colombian vallenato | Deniz |
| S011 | Vicente Fernández | [Volver Volver](https://music.apple.com/us/album/volver-volver/322077828?i=322077972) | Mexican ranchera | Alp |
| S088 | Buena Vista Social Club | [Chan Chan](https://music.apple.com/us/album/chan-chan/1716598034?i=1716598344) | Cuban son | Deniz (core) |
| S124 | Miriam Makeba | [Pata Pata](https://music.apple.com/us/album/pata-pata/6816723119?i=6816723296) | South African dance music | Deniz (core) |
| S046 | Fela Kuti | [Water No Get Enemy](https://music.apple.com/us/album/water-no-get-enemy/739004054?i=739004068) | Nigerian Afrobeat | Alp (core) |
| S054 | Youssou N'Dour | [Birima](https://music.apple.com/us/album/birima/168740075?i=168740239) | Senegalese mbalax | Alp |
| S145 | Angélique Kidjo | [Agolo](https://music.apple.com/us/album/agolo/1443206776?i=1443206797) | Beninese dance music | Deniz |
| S047 | Cesária Évora | [Sodade](https://music.apple.com/us/album/sodade/1857941789?i=1857941790) | Cape Verdean morna | Deniz |
| S041 | Gipsy Kings | [Bamboleo](https://music.apple.com/us/album/bamboleo/316136217?i=316136220) | Rumba flamenca | Alp |
| S079 | Khaled | Didi | Algerian raï | Alp (core) |
| S154 | Nusrat Fateh Ali Khan | [Mustt Mustt](https://music.apple.com/us/album/mustt-mustt/1653379088?i=1653379095) | Qawwali fusion, original album version | Alp (core) |
| S024 | A.R. Rahman | [Jai Ho (feat. Sukhwinder Singh, Tanvi Shah & Mahalakshmi Iyer)](https://music.apple.com/us/album/jai-ho-feat-sukhwinder-singh-tanvi-shah-mahalakshmi-iyer/1443884661?i=1443885535) | Hindi film song, original soundtrack | Deniz (core) |
| S108 | The Chieftains | [The Foggy Dew](https://music.apple.com/us/album/the-foggy-dew/254976921?i=254977121) | Irish ballad with Sinéad O'Connor | Alp |
| S044 | Ali Farka Touré & Ry Cooder | [Ai Du (with Ry Cooder) \[with Ry Cooder\]](https://music.apple.com/us/album/ai-du-with-ry-cooder-with-ry-cooder/1528519970?i=1528519981) | Malian guitar music | Deniz |
| S080 | João Gilberto | Chega de Saudade | Brazilian bossa nova | Deniz (core) |

## Pop

Hook-driven pop across decades, with room for overlap with electronic and other styles.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S156 | Taylor Swift | [Blank Space](https://music.apple.com/us/album/blank-space/1440935467?i=1440935808) | Alp (core) |
| S029 | Michael Jackson | [Billie Jean](https://music.apple.com/us/album/billie-jean/269572838?i=269573364) | Alp (core) |
| S008 | Madonna | [Like a Prayer](https://music.apple.com/us/album/like-a-prayer/83448003?i=83445997) | Deniz (core) |
| S098 | Whitney Houston | [I Wanna Dance with Somebody (Who Loves Me)](https://music.apple.com/us/album/i-wanna-dance-with-somebody-who-loves-me/840431884?i=840431935) | Deniz (core) |
| S126 | Britney Spears | [Toxic](https://music.apple.com/us/album/toxic/251947909?i=251948354) | Alp (core) |
| S105 | Lady Gaga | [Bad Romance](https://music.apple.com/us/album/bad-romance/1440814077?i=1440814279) | Alp |
| S100 | Beyoncé | [Single Ladies (Put a Ring on It)](https://music.apple.com/us/album/single-ladies-put-a-ring-on-it/296016891?i=296016899) | Deniz |
| S063 | Dua Lipa | [Levitating](https://music.apple.com/us/album/levitating/1538003494?i=1538003843) | Alp (core) |
| S065 | The Weeknd | [Blinding Lights](https://music.apple.com/us/album/blinding-lights/1499378108?i=1499378607) | Deniz (core) |
| S101 | Ariana Grande | [Into You](https://music.apple.com/us/album/into-you/1440843597?i=1440843926) | Alp |
| S148 | Katy Perry | [Teenage Dream](https://music.apple.com/us/album/teenage-dream/716192216?i=716192601) | Deniz |
| S114 | Carly Rae Jepsen | [Call Me Maybe](https://music.apple.com/us/album/call-me-maybe/1442997662?i=1442997912) | Alp |
| S081 | ABBA | [Dancing Queen](https://music.apple.com/us/album/dancing-queen/1440820126?i=1440820267) | Alp (core) |
| S139 | Harry Styles | [As It Was](https://music.apple.com/us/album/as-it-was/1615584999?i=1615585008) | Deniz |
| S086 | Billie Eilish | [bad guy](https://music.apple.com/us/album/bad-guy/1450695723?i=1450695739) | Deniz (core) |
| S136 | BLACKPINK | [As If It's Your Last](https://music.apple.com/us/album/as-if-its-your-last/1251249729?i=1251249891) | Alp |
| S085 | Chappell Roan | [Good Luck, Babe!](https://music.apple.com/us/album/good-luck-babe/1737497078?i=1737497080) | Deniz |
| S060 | Sabrina Carpenter | [Espresso](https://music.apple.com/us/album/espresso/1752214909?i=1752214923) | Alp |
| S010 | Olivia Rodrigo | [drivers license](https://music.apple.com/us/album/drivers-license/1560734944?i=1560735480) | Deniz |
| S061 | Lorde | [Royals](https://music.apple.com/us/album/royals/1440818584?i=1440818664) | Deniz (core) |

## Rock

Classic rock, alternative, punk, metal and related styles.

| ID | Primary artist | Recording | Collector |
| --- | --- | --- | --- |
| S027 | Queen | [Don't Stop Me Now](https://music.apple.com/us/album/dont-stop-me-now/6781076099?i=6781076300) | Alp |
| S075 | Nirvana | [Smells Like Teen Spirit](https://music.apple.com/us/album/smells-like-teen-spirit/1440783617?i=1440783625) | Alp (core) |
| S067 | AC/DC | [Back In Black](https://music.apple.com/us/album/back-in-black/574050396?i=574050602) | Deniz (core) |
| S004 | The Rolling Stones | [Gimme Shelter (Mono)](https://music.apple.com/us/album/gimme-shelter-mono/1440774096?i=1440775097) | Deniz (core) |
| S133 | Led Zeppelin | [Black Dog](https://music.apple.com/us/album/black-dog/674271135?i=674272183) | Alp (core) |
| S104 | Fleetwood Mac | [Go Your Own Way](https://music.apple.com/us/album/go-your-own-way/594061854?i=594061859) | Alp (core) |
| S040 | Foo Fighters | [Everlong](https://music.apple.com/us/album/everlong/362133451?i=362133505) | Alp |
| S112 | The White Stripes | [Seven Nation Army](https://music.apple.com/us/album/seven-nation-army/1533513536?i=1533513537) | Alp (core) |
| S009 | The Strokes | [Reptilia](https://music.apple.com/us/album/reptilia/302987557?i=302987569) | Deniz |
| S039 | The Killers | [Mr. Brightside](https://music.apple.com/us/album/mr-brightside/1526194184?i=1526194192) | Alp |
| S107 | Paramore | [Misery Business](https://music.apple.com/us/album/misery-business/604804755?i=604804763) | Deniz |
| S021 | Green Day | [Basket Case](https://music.apple.com/us/album/basket-case/1160081985?i=1160082180) | Alp (core) |
| S072 | Pearl Jam | Alive | Deniz |
| S118 | Metallica | [Enter Sandman](https://music.apple.com/us/album/enter-sandman/1572051816?i=1572051818) | Alp |
| S005 | Arctic Monkeys | [Do I Wanna Know?](https://music.apple.com/us/album/do-i-wanna-know/663097964?i=663097965) | Deniz (core) |
| S082 | Heart | [Barracuda](https://music.apple.com/us/album/barracuda/193520066?i=193520079) | Deniz (core) |
| S064 | The Cranberries | Zombie (original 1994 version) | Alp |
| S158 | Rage Against the Machine | [Killing In the Name](https://music.apple.com/us/song/killing-in-the-name/191450927) | Deniz (core) |
| S036 | Soundgarden | [Black Hole Sun](https://music.apple.com/us/album/black-hole-sun/1440811129?i=1440811686) | Deniz |
| S084 | Guns N' Roses | [Sweet Child O' Mine](https://music.apple.com/us/album/sweet-child-o-mine/1377813284?i=1377813701) | Deniz |

During step 2, keep these test songs out of model selection. If you later change the model in response to its final-test results, use a fresh, untouched collection to evaluate the revised model independently.

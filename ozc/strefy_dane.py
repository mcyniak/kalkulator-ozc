"""Strefa klimatyczna każdej gminy w Polsce — dane dla ozc/strefy.py (plik wygenerowany, nie poprawiać ręcznie).

Norma PN-EN 12831:2006 podaje strefy tylko na mapie. Mapę dopasowano do granic kraju i 70 miast (typowy błąd kilku
kilometrów) i nałożono na urzędowe granice 2479 gmin (Geoportal, 2025). Gmina dostaje strefę, w której leży jej większa część.
Zapis: powiat|strefa:gminy;strefa:gminy. „II/III” = strefa II, ale do 10 km jest granica ze strefą III.
"""

GMINY = """bolesławiecki|II/III:Bolesławiec,Gromadka,Osiecznica;III/II:Bolesławiec,Nowogrodziec,Warta Bolesławiecka
dzierżoniowski|III:Bielawa,Dzierżoniów,Niemcza,Pieszyce,Piława Górna,Łagiewniki
głogowski|II:Głogów,Jerzmanowa,Kotla,Pęcław,Żukowice
górowski|II:Góra,Jemielno,Niechlów,Wąsosz
jaworski|III:Bolków,Paszowice;III/II:Jawor,Męcinka,Mściwojów,Wądroże Wielkie
karkonoski|III:Janowice Wielkie,Jeżów Sudecki,Karpacz,Kowary,Mysłakowice,Piechowice,Podgórzyn,Stara Kamienica,Szklarska Poręba
kamiennogórski|III:Kamienna Góra,Lubawka,Marciszów
kłodzki|III:Bystrzyca Kłodzka,Duszniki-Zdrój,Kudowa-Zdrój,Kłodzko,Lewin Kłodzki,Lądek-Zdrój,Międzylesie,Nowa Ruda,Polanica-Zdrój,Radków,Stronie Śląskie,Szczytna
legnicki|II:Prochowice;II/III:Chojnów,Kunice,Legnickie Pole,Miłkowice,Ruja;III/II:Krotoszyce
lubański|III:Leśna,Lubań,Olszyna,Platerówka,Świeradów-Zdrój;III/II:Lubań,Siekierczyn
lubiński|II:Lubin,Rudna,Ścinawa
lwówecki|III:Gryfów Śląski,Lubomierz,Mirsk,Wleń;III/II:Lwówek Śląski
milicki|II:Cieszków,Krośnice,Milicz
oleśnicki|II:Dobroszyce,Dziadowa Kłoda,Międzybórz,Oleśnica,Syców,Twardogóra;II/III:Bierutów
oławski|II/III:Jelcz-Laskowice;III/II:Domaniów,Oława
polkowicki|II:Chocianów,Gaworzyce,Grębocice,Polkowice,Przemków,Radwanice
strzeliński|III:Kondratowice,Przeworno,Strzelin,Wiązów;III/II:Borów
średzki|II/III:Malczyce,Miękinia,Środa Śląska;III/II:Kostomłoty,Udanin
świdnicki|III:Dobromierz,Jaworzyna Śląska,Marcinowice,Strzegom,Świdnica,Świebodzice;III/II:Żarów
trzebnicki|II:Oborniki Śląskie,Prusice,Trzebnica,Wisznia Mała,Zawonia,Żmigród
wałbrzyski|III:Boguszów-Gorce,Czarny Bór,Głuszyca,Jedlina-Zdrój,Mieroszów,Stare Bogaczowice,Szczawno-Zdrój,Walim
wołowski|II:Brzeg Dolny,Wińsko,Wołów
wrocławski|II:Długołęka;II/III:Czernica,Kąty Wrocławskie,Siechnice;III:Jordanów Śląski;III/II:Kobierzyce,Mietków,Sobótka,Żórawina
ząbkowicki|III:Bardo,Ciepłowody,Kamieniec Ząbkowicki,Stoszowice,Ziębice,Ząbkowice Śląskie,Złoty Stok
zgorzelecki|II/III:Pieńsk,Węgliniec;III:Bogatynia,Sulików,Zawidów;III/II:Zgorzelec
złotoryjski|III:Wojcieszów,Świerzawa;III/II:Pielgrzymka,Zagrodno,Złotoryja
Jelenia Góra|III:Jelenia Góra
Legnica|II/III:Legnica
Wrocław|II/III:Wrocław
Wałbrzych|III:Wałbrzych
aleksandrowski|III:Aleksandrów Kujawski,Bądkowo,Ciechocinek,Nieszawa,Raciążek,Waganiec;III/II:Aleksandrów Kujawski,Koneck,Zakrzewo
brodnicki|III:Bartniczka,Bobrowo,Brodnica,Brzozie,Górzno,Jabłonowo Pomorskie,Osiek,Zbiczno,Świedziebnia
bydgoski|II:Białe Błota,Dobrcz,Dąbrowa Chełmińska,Koronowo,Nowa Wieś Wielka,Osielsko,Sicienko;II/III:Solec Kujawski
chełmiński|II:Chełmno;II/III:Chełmno,Kijewo Królewskie,Papowo Biskupie,Stolno,Unisław;III/II:Lisewo
golubsko-dobrzyński|III:Ciechocin,Golub-Dobrzyń,Kowalewo Pomorskie,Radomin,Zbójno
grudziądzki|II/III:Grudziądz;III:Świecie nad Osą;III/II:Gruta,Radzyń Chełmiński,Rogóźno,Łasin
inowrocławski|II:Inowrocław,Janikowo,Pakość,Złotniki Kujawskie;II/III:Dąbrowa Biskupia,Gniewkowo,Inowrocław,Kruszwica,Rojewo
lipnowski|III:Bobrowniki,Chrostkowo,Dobrzyń nad Wisłą,Kikół,Lipno,Skępe,Tłuchowo,Wielgie
mogileński|II:Dąbrowa,Jeziora Wielkie,Mogilno,Strzelno
nakielski|II:Kcynia,Mrocza,Nakło nad Notecią,Sadki,Szubin
radziejowski|II/III:Piotrków Kujawski,Radziejów;III/II:Bytoń,Dobre,Osięciny,Topólka
rypiński|III:Brzuze,Rogowo,Rypin,Skrwilno,Wąpielsk
sępoleński|II:Kamień Krajeński,Sośno,Sępólno Krajeńskie,Więcbork
świecki|II:Bukowiec,Drzycim,Jeżewo,Lniano,Osie,Pruszcz,Świekatowo;II/III:Dragacz,Nowe,Warlubie,Świecie
toruński|II/III:Zławieś Wielka,Łubianka;III:Czernikowo,Lubicz,Obrowo;III/II:Chełmża,Wielka Nieszawka,Łysomice
tucholski|II:Cekcyn,Gostycyn,Kęsowo,Lubiewo,Tuchola,Śliwice
wąbrzeski|III:Dębowa Łąka,Książki,Ryńsk,Wąbrzeźno;III/II:Płużnica
włocławski|III:Baruchowo,Brześć Kujawski,Choceń,Chodecz,Fabianki,Kowal,Lubanie,Lubień Kujawski,Włocławek;III/II:Boniewo,Izbica Kujawska,Lubraniec
żniński|II:Barcin,Gąsawa,Janowiec Wielkopolski,Rogowo,Łabiszyn,Żnin
Bydgoszcz|II:Bydgoszcz
Grudziądz|II/III:Grudziądz
Toruń|III/II:Toruń
Włocławek|III:Włocławek
bialski|IV:Biała Podlaska,Janów Podlaski,Kodeń,Konstantynów,Leśna Podlaska,Międzyrzec Podlaski,Piszczac,Rokitno,Rossosz,Sławatycze,Terespol,Tuczna,Wisznice,Zalesie,Łomazy;IV/III:Drelów,Sosnówka
biłgorajski|III:Aleksandrów,Biszcza,Biłgoraj,Frampol,Goraj,Józefów,Księżpol,Obsza,Potok Górny,Tarnogród,Tereszpol,Turobin,Łukowa
chełmski|III:Białopole,Chełm,Dorohusk,Dubienka,Kamień,Leśniowice,Rejowiec,Rejowiec Fabryczny,Ruda-Huta,Sawin,Siedliszcze,Wierzbica,Wojsławice,Żmudź
hrubieszowski|III:Dołhobyczów,Horodło,Hrubieszów,Mircze,Trzeszczany,Uchanie,Werbkowice
janowski|III:Batorz,Chrzanów,Dzwola,Godziszów,Janów Lubelski,Modliborzyce,Potok Wielki
krasnostawski|III:Fajsławice,Gorzków,Izbica,Krasnystaw,Kraśniczyn,Rudnik,Siennica Różana,Łopiennik Górny,Żółkiewka
kraśnicki|III:Annopol,Dzierzkowice,Gościeradów,Kraśnik,Szastarka,Trzydnik Duży,Urzędów,Wilkołaz,Zakrzówek
lubartowski|III:Abramów,Firlej,Jeziorzany,Kamionka,Kock,Lubartów,Michów,Niedźwiada,Ostrów Lubelski,Ostrówek,Serniki,Uścimów
lubelski|III:Bełżyce,Borzechów,Bychawa,Garbów,Głusk,Jabłonna,Jastków,Konopnica,Krzczonów,Niedrzwica Duża,Niemce,Strzyżewice,Wojciechów,Wysokie,Wólka,Zakrzew
łęczyński|III:Cyców,Ludwin,Milejów,Puchaczów,Spiczyn,Łęczna
łukowski|III:Adamów,Krzywda,Serokomla,Stanin,Stoczek Łukowski,Wojcieszków,Wola Mysłowska;III/IV:Łuków;IV/III:Trzebieszów
opolski|III:Chodel,Józefów nad Wisłą,Karczmiska,Opole Lubelskie,Poniatowa,Wilków,Łaziska
parczewski|III/IV:Dębowa Kłoda,Parczew,Siemień,Sosnowica;IV/III:Jabłoń,Milanów,Podedwórze
puławski|III:Baranów,Janowiec,Kazimierz Dolny,Końskowola,Kurów,Markuszów,Nałęczów,Puławy,Wąwolnica,Żyrzyn
radzyński|III/IV:Borki,Czemierniki,Radzyń Podlaski,Ulan-Majorat;IV/III:Komarówka Podlaska,Kąkolewnica,Wohyń
rycki|III:Dęblin,Kłoczew,Nowodwór,Ryki,Stężyca,Ułęż
świdnicki|III:Mełgiew,Piaski,Rybczewice,Trawniki,Świdnik
tomaszowski|III:Bełżec,Jarczów,Krynice,Lubycza Królewska,Rachanie,Susiec,Tarnawatka,Telatyn,Tomaszów Lubelski,Tyszowce,Ulhówek,Łaszczów
włodawski|III:Hańsk,Urszulin,Wola Uhruska;III/IV:Stary Brus,Wyryki,Włodawa;IV/III:Hanna
zamojski|III:Adamów,Grabowiec,Komarów-Osada,Krasnobród,Miączyn,Nielisz,Radecznica,Sitno,Skierbieszów,Stary Zamość,Sułów,Szczebrzeszyn,Zamość,Zwierzyniec,Łabunie
Biała Podlaska|IV:Biała Podlaska
Chełm|III:Chełm
Lublin|III:Lublin
Zamość|III:Zamość
gorzowski|I/II:Kostrzyn nad Odrą,Kłodawa,Lubiszyn,Witnica;II/I:Bogdaniec,Deszczno,Santok
krośnieński|II:Bobrowice,Bytnica,Dąbie,Gubin,Krosno Odrzańskie,Maszewo
międzyrzecki|II:Bledzew,Międzyrzecz,Przytoczna,Pszczew,Skwierzyna,Trzciel
nowosolski|II:Bytom Odrzański,Kolsko,Kożuchów,Nowa Sól,Nowe Miasteczko,Otyń,Siedlisko
słubicki|II:Cybinka,Rzepin;II/I:Górzyca,Ośno Lubuskie,Słubice
strzelecko-drezdenecki|I/II:Dobiegniew,Strzelce Krajeńskie;II/I:Drezdenko,Stare Kurowo,Zwierzyn
sulęciński|I/II:Słońsk;II:Lubniewice,Sulęcin,Torzym;II/I:Krzeszyce
świebodziński|II:Lubrza,Skąpe,Szczaniec,Zbąszynek,Łagów,Świebodzin
zielonogórski|II:Babimost,Bojadła,Czerwieńsk,Kargowa,Nowogród Bobrzański,Sulechów,Trzebiechów,Zabór,Świdnica
żagański|II:Brzeźnica,Gozdnica,Iłowa,Małomice,Niegosławice,Szprotawa,Wymiarki,Żagań
żarski|II:Brody,Jasień,Lipinki Łużyckie,Lubsko,Przewóz,Trzebiel,Tuplice,Łęknica,Żary
wschowski|II:Szlichtyngowa,Sława,Wschowa
Gorzów Wielkopolski|II/I:Gorzów Wielkopolski
Zielona Góra|II:Zielona Góra
bełchatowski|II:Rusiec;II/III:Kleszczów,Kluki,Szczerców,Zelów;III/II:Bełchatów,Drużbice
kutnowski|III:Bedlno,Dąbrowice,Krośniewice,Krzyżanów,Kutno,Nowe Ostrowy,Oporów,Strzelce,Łanięta,Żychlin
łaski|II:Widawa;II/III:Buczek,Sędziejowice,Łask;III/II:Wodzierady
łęczycki|III:Daszyna,Góra Świętej Małgorzaty,Piątek,Witonia,Łęczyca;III/II:Grabów,Łęczyca,Świnice Warckie
łowicki|III:Bielawy,Chąśno,Domaniewice,Kiernozia,Kocierzew Południowy,Nieborów,Zduny,Łowicz,Łyszkowice
łódzki wschodni|III:Andrespol,Brójce,Koluszki,Nowosolna,Rzgów,Tuszyn
opoczyński|III:Białaczów,Drzewica,Mniszków,Opoczno,Paradyż,Poświętne,Sławno,Żarnów
pabianicki|III:Konstantynów Łódzki,Ksawerów;III/II:Dobroń,Dłutów,Lutomiersk,Pabianice
pajęczański|II:Kiełczygłów,Pajęczno,Rząśnia,Siemkowice;II/III:Działoszyn,Nowa Brzeźnica,Strzelce Wielkie,Sulmierzyce
piotrkowski|III:Aleksandrów,Czarnocin,Grabica,Moszczenica,Rozprza,Ręczno,Sulejów,Wolbórz,Łęki Szlacheckie;III/II:Gorzkowice,Wola Krzysztoporska
poddębicki|II:Pęczniew;II/III:Poddębice,Uniejów,Zadzim;III/II:Dalików,Wartkowice
radomszczański|II/III:Lgota Wielka,Ładzice;III:Kobiele Wielkie,Masłowice,Przedbórz,Wielgomłyny,Żytno;III/II:Dobryszyce,Gidle,Gomunice,Kamieńsk,Kodrąb,Radomsko
rawski|III:Biała Rawska,Cielądz,Rawa Mazowiecka,Regnów,Sadkowice
sieradzki|II:Brzeźnio,Brąszewice,Burzenin,Błaszki,Goszczanów,Klonowa,Sieradz,Warta,Wróblew,Złoczew
skierniewicki|III:Bolimów,Godzianów,Głuchów,Kowiesy,Lipce Reymontowskie,Maków,Nowy Kawęczyn,Skierniewice,Słupia
tomaszowski|III:Budziszewice,Będków,Czerniewice,Inowłódz,Lubochnia,Rokiciny,Rzeczyca,Tomaszów Mazowiecki,Ujazd,Żelechlinek
wieluński|II:Biała,Czarnożyły,Konopnica,Osjaków,Ostrówek,Wieluń,Wierzchlas;II/III:Mokrsko,Pątnów,Skomlin
wieruszowski|II:Bolesławiec,Czastary,Galewice,Lututów,Sokolniki,Wieruszów,Łubnice
zduńskowolski|II:Zapolice,Zduńska Wola;II/III:Szadek,Zduńska Wola
zgierski|III:Głowno,Ozorków,Stryków,Zgierz;III/II:Aleksandrów Łódzki,Parzęczew
brzeziński|III:Brzeziny,Dmosin,Jeżów,Rogów
Łódź|III:Łódź
Piotrków Trybunalski|III:Piotrków Trybunalski
Skierniewice|III:Skierniewice
bocheński|III:Bochnia,Drwinia,Lipnica Murowana,Nowy Wiśnicz,Rzezawa,Trzciana,Łapanów,Żegocina
brzeski|III:Borzęcin,Brzesko,Czchów,Dębno,Gnojnik,Iwkowa,Szczurowa
chrzanowski|III:Alwernia,Babice,Chrzanów,Libiąż,Trzebinia
dąbrowski|III:Bolesław,Dąbrowa Tarnowska,Gręboszów,Mędrzechów,Olesno,Radgoszcz,Szczucin
gorlicki|III:Biecz,Bobowa,Gorlice,Lipinki,Moszczenica,Łużna;III/IV:Ropa,Sękowa,Uście Gorlickie
krakowski|III:Czernichów,Igołomia-Wawrzeńczyce,Iwanowice,Jerzmanowice-Przeginia,Kocmyrzów-Luborzyca,Krzeszowice,Liszki,Michałowice,Mogilany,Skawina,Skała,Sułoszowa,Słomniki,Wielka Wieś,Zabierzów,Zielonki,Świątniki Górne
limanowski|III:Jodłownik,Laskowa,Limanowa,Słopnice,Tymbark;III/IV:Dobra,Kamienica,Mszana Dolna,Niedźwiedź,Szczawa,Łukowica
miechowski|III:Charsznica,Gołcza,Kozłów,Książ Wielki,Miechów,Racławice,Słaboszów
myślenicki|III:Dobczyce,Myślenice,Pcim,Raciechowice,Siepraw,Sułkowice,Tokarnia,Wiśniowa;III/IV:Lubień
nowosądecki|III:Chełmiec,Grybów,Gródek nad Dunajcem,Korzenna,Łososina Dolna;III/IV:Grybów,Kamionka Wielka,Nawojowa,Podegrodzie,Stary Sącz,Łabowa,Łącko;IV/III:Krynica-Zdrój,Muszyna,Piwniczna-Zdrój,Rytro
nowotarski|III/IV:Rabka-Zdrój;IV/III:Czorsztyn,Jabłonka,Krościenko nad Dunajcem,Lipnica Wielka,Nowy Targ,Ochotnica Dolna,Raba Wyżna,Spytkowice,Szczawnica;IV/III/V:Czarny Dunajec,Nowy Targ,Łapsze Niżne;IV/V:Szaflary
olkuski|III:Bolesław,Bukowno,Klucze,Olkusz,Trzyciąż,Wolbrom
oświęcimski|III:Brzeszcze,Chełmek,Kęty,Osiek,Oświęcim,Polanka Wielka,Przeciszów,Zator
proszowicki|III:Koniusza,Koszyce,Nowe Brzesko,Pałecznica,Proszowice,Radziemice
suski|III:Budzów,Zembrzyce;III/IV:Jordanów,Maków Podhalański,Stryszawa,Sucha Beskidzka;IV/III:Bystra-Sidzina,Zawoja
tarnowski|III:Ciężkowice,Gromnik,Lisia Góra,Pleśna,Radłów,Ryglice,Rzepiennik Strzyżewski,Skrzyszów,Szerzyny,Tarnów,Tuchów,Wierzchosławice,Wietrzychowice,Wojnicz,Zakliczyn,Żabno
tatrzański|IV/V:Biały Dunajec;V/IV:Bukowina Tatrzańska,Kościelisko,Poronin,Zakopane
wadowicki|III:Andrychów,Brzeźnica,Kalwaria Zebrzydowska,Lanckorona,Mucharz,Spytkowice,Stryszów,Tomice,Wadowice,Wieprz
wielicki|III:Biskupice,Gdów,Kłaj,Niepołomice,Wieliczka
Kraków|III:Kraków
Nowy Sącz|III/IV:Nowy Sącz
Tarnów|III:Tarnów
białobrzeski|III:Białobrzegi,Promna,Radzanów,Stara Błotnica,Stromiec,Wyśmierzyce
ciechanowski|III:Ciechanów,Glinojeck,Gołymin-Ośrodek,Ojrzeń,Opinogóra Górna,Regimin,Sońsk;III/IV:Grudusk
garwoliński|III:Borowie,Garwolin,Górzno,Maciejowice,Miastków Kościelny,Parysów,Pilawa,Sobolew,Trojanów,Wilga,Łaskarzew,Żelechów
gostyniński|III:Gostynin,Pacyna,Sanniki,Szczawin Kościelny
grodziski|III:Baranów,Grodzisk Mazowiecki,Jaktorów,Milanówek,Podkowa Leśna,Żabia Wola
grójecki|III:Belsk Duży,Błędów,Chynów,Goszczyn,Grójec,Jasieniec,Mogielnica,Nowe Miasto nad Pilicą,Pniewy,Warka
kozienicki|III:Garbatka-Letnisko,Gniewoszów,Grabów nad Pilicą,Głowaczów,Kozienice,Magnuszew,Sieciechów
legionowski|III:Jabłonna,Legionowo,Nieporęt,Serock,Wieliszew
lipski|III:Chotcza,Ciepielów,Lipsko,Rzeczniów,Sienno,Solec nad Wisłą
łosicki|IV:Huszlew,Olszanka,Platerów,Sarnaki,Stara Kornica,Łosice
makowski|III:Czerwonka,Karniewo,Maków Mazowiecki,Rzewnie,Różan,Szelków;III/IV:Krasnosielc,Młynarze,Płoniawy-Bramura,Sypniewo
miński|III:Cegłów,Dobre,Dębe Wielkie,Halinów,Jakubów,Kałuszyn,Latowicz,Mińsk Mazowiecki,Mrozy,Siennica,Stanisławów,Sulejówek
mławski|III:Lipowiec Kościelny,Mława,Radzanów,Strzegowo,Stupsk,Szreńsk,Wiśniewo;III/IV:Dzierzgowo,Szydłowo,Wieczfnia Kościelna
nowodworski|III:Czosnów,Leoncin,Nasielsk,Nowy Dwór Mazowiecki,Pomiechówek,Zakroczym
ostrołęcki|III:Goworowo;III/IV:Czerwin,Olszewo-Borki,Rzekuń,Troszyn;IV:Czarnia,Myszyniec,Łyse;IV/III:Baranowo,Kadzidło,Lelis
ostrowski|III:Wąsewo;III/IV:Brok,Małkinia Górna,Ostrów Mazowiecka,Stary Lubotyń;IV:Boguty-Pianki,Nur,Szulborze Wielkie;IV/III:Andrzejewo,Zaręby Kościelne
otwocki|III:Celestynów,Józefów,Karczew,Kołbiel,Osieck,Otwock,Sobienie-Jeziory,Wiązowna
piaseczyński|III:Góra Kalwaria,Konstancin-Jeziorna,Lesznowola,Piaseczno,Prażmów,Tarczyn
płocki|III:Bielsk,Bodzanów,Brudzeń Duży,Bulkowo,Drobin,Gąbin,Mała Wieś,Nowy Duninów,Radzanowo,Stara Biała,Staroźreby,Słubice,Słupno,Wyszogród,Łąck
płoński|III:Baboszewo,Czerwińsk nad Wisłą,Dzierzążnia,Joniec,Naruszewo,Nowe Miasto,Płońsk,Raciąż,Sochocin,Załuski
pruszkowski|III:Brwinów,Michałowice,Nadarzyn,Piastów,Pruszków,Raszyn
przasnyski|III:Krasne;III/IV:Czernice Borowe,Przasnysz;IV/III:Chorzele,Jednorożec,Krzynowłoga Mała
przysuski|III:Borkowice,Gielniów,Klwów,Odrzywół,Potworów,Przysucha,Rusinów,Wieniawa
pułtuski|III:Gzy,Obryte,Pokrzywnica,Pułtusk,Winnica,Zatory,Świercze
radomski|III:Gózd,Iłża,Jastrzębia,Jedlińsk,Jedlnia-Letnisko,Kowala,Pionki,Przytyk,Skaryszew,Wierzbica,Wolanów,Zakrzew
siedlecki|III:Wodynie;III/IV:Domanice,Kotuń,Mokobody,Skórzec,Wiśniew;IV:Korczew,Przesmyki;IV/III:Mordy,Paprotnia,Siedlce,Suchożebry,Zbuczyn
sierpecki|III:Gozdowo,Mochowo,Rościszewo,Sierpc,Szczutowo,Zawidz
sochaczewski|III:Brochów,Iłów,Młodzieszyn,Nowa Sucha,Rybno,Sochaczew,Teresin
sokołowski|IV:Jabłonna Lacka,Repki,Sterdyń;IV/III:Bielany,Ceranów,Kosów Lacki,Sabnie,Sokołów Podlaski
szydłowiecki|III:Chlewiska,Jastrząb,Mirów,Orońsko,Szydłowiec
warszawski zachodni|III:Błonie,Izabelin,Kampinos,Leszno,Ożarów Mazowiecki,Stare Babice,Łomianki
węgrowski|III:Grębków,Korytnica,Wierzbno,Łochów;III/IV:Liw,Miedzna,Sadowne,Stoczek,Węgrów
wołomiński|III:Dąbrówka,Jadów,Klembów,Kobyłka,Marki,Poświętne,Radzymin,Strachówka,Tłuszcz,Wołomin,Zielonka,Ząbki
wyszkowski|III:Brańszczyk,Długosiodło,Rząśnik,Somianka,Wyszków,Zabrodzie
zwoleński|III:Kazanów,Policzna,Przyłęk,Tczów,Zwoleń
żuromiński|III:Bieżuń,Kuczbork-Osada,Lubowidz,Lutocin,Siemiątkowo,Żuromin
żyrardowski|III:Mszczonów,Puszcza Mariańska,Radziejowice,Wiskitki,Żyrardów
Ostrołęka|III/IV:Ostrołęka
Płock|III:Płock
Radom|III:Radom
Siedlce|III/IV:Siedlce
Warszawa|III:Warszawa
brzeski|III:Brzeg,Grodków,Lewin Brzeski,Olszanka;III/II:Lubsza,Skarbimierz
głubczycki|III:Baborów,Branice,Głubczyce,Kietrz
kędzierzyńsko-kozielski|III:Bierawa,Cisek,Kędzierzyn-Koźle,Pawłowiczki,Polska Cerekiew,Reńska Wieś
kluczborski|II/III:Byczyna;III/II:Kluczbork,Lasowice Wielkie,Wołczyn
krapkowicki|III:Gogolin,Krapkowice,Strzeleczki,Walce,Zdzieszowice
namysłowski|II/III:Domaszowice,Namysłów,Wilków;III/II:Pokój,Świerczów
nyski|III:Głuchołazy,Kamiennik,Korfantów,Nysa,Otmuchów,Paczków,Pakosławice,Skoroszyce,Łambinowice
oleski|II/III:Praszka,Rudniki;III:Dobrodzień,Zębowice;III/II:Gorzów Śląski,Olesno,Radłów
opolski|III:Chrząstowice,Dobrzeń Wielki,Dąbrowa,Komprachcice,Niemodlin,Ozimek,Popielów,Prószków,Tarnów Opolski,Turawa,Tułowice,Łubniany;III/II:Murów
prudnicki|III:Biała,Głogówek,Lubrza,Prudnik
strzelecki|III:Izbicko,Jemielnica,Kolonowskie,Leśnica,Strzelce Opolskie,Ujazd,Zawadzkie
Opole|III:Opole
bieszczadzki|III/IV:Ustrzyki Dolne;IV:Czarna,Lutowiska
brzozowski|III:Brzozów,Domaradz,Dydnia,Jasienica Rosielna,Nozdrzec;III/IV:Haczów
dębicki|III:Brzostek,Czarna,Dębica,Jodłowa,Pilzno,Żyraków
jarosławski|III:Chłopice,Jarosław,Laszki,Pawłosiów,Pruchnik,Radymno,Rokietnica,Roźwienica,Wiązownica
jasielski|III:Brzyska,Jasło,Kołaczyce,Skołyszyn,Tarnowiec;III/IV:Dębowiec,Nowy Żmigród,Osiek Jasielski;IV/III:Krempna
kolbuszowski|III:Cmolas,Dzikowiec,Kolbuszowa,Majdan Królewski,Niwiska,Raniżów
krośnieński|III:Jedlicze,Korczyna,Krościenko Wyżne,Wojaszówka;III/IV:Chorkówka,Iwonicz-Zdrój,Miejsce Piastowe,Rymanów;IV/III:Dukla,Jaśliska
leżajski|III:Grodzisko Dolne,Kuryłówka,Leżajsk,Nowa Sarzyna
lubaczowski|III:Cieszanów,Horyniec-Zdrój,Lubaczów,Narol,Oleszyce,Stary Dzików,Wielkie Oczy
łańcucki|III:Białobrzegi,Czarna,Markowa,Rakszawa,Łańcut,Żołynia
mielecki|III:Borowa,Czermin,Gawłuszowice,Mielec,Padew Narodowa,Przecław,Radomyśl Wielki,Tuszów Narodowy,Wadowice Górne
niżański|III:Harasiuki,Jarocin,Jeżowe,Krzeszów,Nisko,Rudnik nad Sanem,Ulanów
przemyski|III:Bircza,Dubiecko,Krasiczyn,Krzywcza,Medyka,Orły,Przemyśl,Stubno,Żurawica;III/IV:Fredropol
przeworski|III:Adamówka,Gać,Jawornik Polski,Kańczuga,Przeworsk,Sieniawa,Tryńcza,Zarzecze
ropczycko-sędziszowski|III:Iwierzyce,Ostrów,Ropczyce,Sędziszów Małopolski,Wielopole Skrzyńskie
rzeszowski|III:Boguchwała,Błażowa,Chmielnik,Dynów,Głogów Małopolski,Hyżne,Kamień,Krasne,Lubenia,Sokołów Małopolski,Trzebownisko,Tyczyn,Świlcza
sanocki|III/IV:Besko,Sanok,Tyrawa Wołoska,Zarszyn;IV/III:Bukowsko,Komańcza,Zagórz
stalowowolski|III:Bojanów,Pysznica,Radomyśl nad Sanem,Stalowa Wola,Zaklików,Zaleszany
strzyżowski|III:Czudec,Frysztak,Niebylec,Strzyżów,Wiśniowa
tarnobrzeski|III:Baranów Sandomierski,Gorzyce,Grębów,Nowa Dęba
leski|IV:Baligród,Cisna;IV/III:Lesko,Olszanica,Solina
Krosno|III:Krosno
Przemyśl|III:Przemyśl
Rzeszów|III:Rzeszów
Tarnobrzeg|III:Tarnobrzeg
augustowski|IV:Lipsk,Sztabin;IV/V:Augustów,Bargłów Kościelny,Płaska;V/IV:Nowinka
białostocki|IV:Choroszcz,Czarna Białostocka,Dobrzyniewo Duże,Grabówka,Gródek,Juchnowiec Kościelny,Michałowo,Poświętne,Supraśl,Suraż,Turośń Kościelna,Tykocin,Wasilków,Zabłudów,Zawady,Łapy
bielski|IV:Bielsk Podlaski,Boćki,Brańsk,Orla,Rudka,Wyszki
grajewski|IV:Grajewo,Radziłów,Szczuczyn,Wąsosz;IV/V:Grajewo,Rajgród
hajnowski|IV:Białowieża,Czeremcha,Czyże,Dubicze Cerkiewne,Hajnówka,Kleszczele,Narew,Narewka
kolneński|IV:Grabowo,Kolno,Mały Płock,Stawiski,Turośl
łomżyński|IV:Jedwabne,Piątnica,Przytuły,Wizna;IV/III:Miastkowo,Nowogród,Zbójna,Łomża,Śniadowo
moniecki|IV:Goniądz,Jasionówka,Jaświły,Knyszyn,Krypno,Mońki,Trzcianne
sejneński|IV/V:Giby;V/IV:Krasnopol,Puńsk,Sejny
siemiatycki|IV:Drohiczyn,Dziadkowice,Grodzisk,Mielnik,Milejczyce,Nurzec-Stacja,Perlejewo,Siemiatycze
sokólski|IV:Dąbrowa Białostocka,Janów,Korycin,Krynki,Kuźnica,Nowy Dwór,Sidra,Sokółka,Suchowola,Szudziałowo
suwalski|V:Bakałarzewo,Filipów,Jeleniewo,Przerośl,Raczki,Rutka-Tartak,Szypliszki,Wiżajny;V/IV:Suwałki
wysokomazowiecki|IV:Ciechanowiec,Czyżew,Klukowo,Kobylin-Borzymy,Kulesze Kościelne,Nowe Piekuty,Sokoły,Szepietowo,Wysokie Mazowieckie
zambrowski|IV:Kołaki Kościelne,Rutki,Zambrów;IV/III:Szumowo,Zambrów
Białystok|IV:Białystok
Łomża|IV:Łomża
Suwałki|V:Suwałki
bytowski|I:Borzytuchom,Czarna Dąbrówka,Kołczygłowy,Miastko,Trzebielino,Tuchomie;I/II:Bytów,Lipnica,Parchowo,Studzienice
chojnicki|II:Chojnice,Czersk;II/I:Brusy,Chojnice,Konarzyny
człuchowski|I/II:Koczała,Rzeczenica;II:Człuchów;II/I:Czarne,Człuchów,Debrzno,Przechlewo
gdański|I/II:Cedry Wielkie,Kolbudy,Pruszcz Gdański,Przywidz;II/I:Pszczółki,Suchy Dąb,Trąbki Wielkie
kartuski|I:Przodkowo,Sierakowice;I/II:Chmielno,Kartuzy,Somonino,Stężyca,Sulęczyno,Żukowo
kościerski|II:Karsin,Stara Kiszewa;II/I:Dziemiany,Kościerzyna,Liniewo,Lipusz,Nowa Karczma
kwidzyński|II/III:Kwidzyn,Ryjewo,Sadlinki;III/II:Gardeja,Prabuty
lęborski|I:Cewice,Lębork,Nowa Wieś Lęborska,Wicko,Łeba
malborski|II:Malbork,Miłoradz,Nowy Staw;II/I:Lichnowy;II/III:Stare Pole
nowodworski|II/I:Nowy Dwór Gdański,Ostaszewo,Stegna,Sztutowo;II/III:Krynica Morska
pucki|I:Hel,Jastarnia,Kosakowo,Krokowa,Puck,Władysławowo
słupski|I:Damnica,Dębnica Kaszubska,Główczyce,Kobylnica,Kępice,Potęgowo,Redzikowo,Smołdzino,Ustka
starogardzki|II:Bobowo,Czarna Woda,Kaliska,Lubichowo,Osieczna,Osiek,Skórcz,Smętowo Graniczne,Starogard Gdański,Zblewo;II/I:Skarszewy
tczewski|II:Morzeszczyn,Pelplin,Subkowy,Tczew;II/I:Tczew;II/III:Gniew
wejherowski|I:Choczewo,Gniewino,Linia,Luzino,Reda,Rumia,Szemud,Wejherowo,Łęczyce
sztumski|II/III:Stary Targ,Sztum;III:Stary Dzierzgoń;III/II:Dzierzgoń,Mikołajki Pomorskie
Gdańsk|I/II:Gdańsk
Gdynia|I:Gdynia
Słupsk|I:Słupsk
Sopot|I:Sopot
będziński|III:Bobrowniki,Będzin,Czeladź,Mierzęcice,Psary,Siewierz,Sławków,Wojkowice
bielski|III:Bestwina,Czechowice-Dziedzice,Jasienica,Kozy,Porąbka,Wilamowice;III/IV:Buczkowice,Jaworze,Szczyrk,Wilkowice
cieszyński|III:Chybie,Cieszyn,Dębowiec,Hażlach,Skoczów,Strumień,Zebrzydowice;III/IV:Brenna,Goleszów,Ustroń;IV/III:Istebna,Wisła
częstochowski|III:Blachownia,Dąbrowa Zielona,Janów,Kamienica Polska,Koniecpol,Konopiska,Lelów,Mstów,Olsztyn,Poczesna,Przyrów,Starcza;III/II:Kruszyna,Kłomnice,Mykanów,Rędziny
gliwicki|III:Gierałtowice,Knurów,Pilchowice,Pyskowice,Rudziniec,Sośnicowice,Toszek,Wielowieś
kłobucki|II/III:Lipie,Miedźno,Popów;III/II:Krzepice,Kłobuck,Opatów,Panki,Przystajń,Wręczyca Wielka
lubliniecki|III:Boronów,Ciasna,Herby,Kochanowice,Koszęcin,Lubliniec,Pawonków,Woźniki
mikołowski|III:Mikołów,Ornontowice,Orzesze,Wyry,Łaziska Górne
myszkowski|III:Koziegłowy,Myszków,Niegowa,Poraj,Żarki
pszczyński|III:Goczałkowice-Zdrój,Kobiór,Miedźna,Pawłowice,Pszczyna,Suszec
raciborski|III:Kornowac,Krzanowice,Krzyżanowice,Kuźnia Raciborska,Nędza,Pietrowice Wielkie,Racibórz,Rudnik
rybnicki|III:Czerwionka-Leszczyny,Gaszowice,Jejkowice,Lyski,Świerklany
tarnogórski|III:Kalety,Krupski Młyn,Miasteczko Śląskie,Ożarowice,Radzionków,Tarnowskie Góry,Tworóg,Zbrosławice,Świerklaniec
bieruńsko-lędziński|III:Bieruń,Bojszowy,Chełm Śląski,Imielin,Lędziny
wodzisławski|III:Godów,Gorzyce,Lubomia,Marklowice,Mszana,Pszów,Radlin,Rydułtowy,Wodzisław Śląski
zawierciański|III:Irządze,Kroczyce,Ogrodzieniec,Pilica,Poręba,Szczekociny,Włodowice,Zawiercie,Łazy,Żarnowiec
żywiecki|III/IV:Czernichów,Gilowice,Łodygowice,Łękawica,Ślemień,Żywiec;IV:Rajcza,Ujsoły;IV/III:Jeleśnia,Koszarawa,Lipowa,Milówka,Radziechowy-Wieprz,Węgierska Górka,Świnna
Bielsko-Biała|III/IV:Bielsko-Biała
Bytom|III:Bytom
Chorzów|III:Chorzów
Częstochowa|III/II:Częstochowa
Dąbrowa Górnicza|III:Dąbrowa Górnicza
Gliwice|III:Gliwice
Jastrzębie-Zdrój|III:Jastrzębie-Zdrój
Jaworzno|III:Jaworzno
Katowice|III:Katowice
Mysłowice|III:Mysłowice
Piekary Śląskie|III:Piekary Śląskie
Ruda Śląska|III:Ruda Śląska
Rybnik|III:Rybnik
Siemianowice Śląskie|III:Siemianowice Śląskie
Sosnowiec|III:Sosnowiec
Świętochłowice|III:Świętochłowice
Tychy|III:Tychy
Zabrze|III:Zabrze
Żory|III:Żory
buski|III:Busko-Zdrój,Gnojno,Nowy Korczyn,Pacanów,Solec-Zdrój,Stopnica,Tuczępy,Wiślica
jędrzejowski|III:Imielno,Jędrzejów,Małogoszcz,Nagłowice,Oksa,Sobków,Sędziszów,Słupia (Jędrzejowska),Wodzisław
kazimierski|III:Bejsce,Czarnocin,Kazimierza Wielka,Opatowiec,Skalbmierz
kielecki|III:Bieliny,Bodzentyn,Chmielnik,Chęciny,Daleszyce,Górno,Masłów,Miedziana Góra,Mniów,Morawica,Nowa Słupia,Nowiny,Piekoszów,Pierzchnica,Raków,Strawczyn,Zagnańsk,Łagów,Łopuszno
konecki|III:Fałków,Gowarczów,Końskie,Radoszyce,Ruda Maleniecka,Smyków,Stąporków,Słupia Konecka
opatowski|III:Baćkowice,Iwaniska,Lipnik,Opatów,Ożarów,Sadowie,Tarłów,Wojciechowice
ostrowiecki|III:Bałtów,Bodzechów,Kunów,Ostrowiec Świętokrzyski,Waśniów,Ćmielów
pińczowski|III:Działoszyce,Kije,Michałów,Pińczów,Złota
sandomierski|III:Dwikozy,Klimontów,Koprzywnica,Obrazów,Samborzec,Sandomierz,Wilczyce,Zawichost,Łoniów
skarżyski|III:Bliżyn,Skarżysko Kościelne,Skarżysko-Kamienna,Suchedniów,Łączna
starachowicki|III:Brody,Mirzec,Pawłów,Starachowice,Wąchock
staszowski|III:Bogoria,Oleśnica,Osiek,Połaniec,Rytwiany,Staszów,Szydłów,Łubnice
włoszczowski|III:Kluczewsko,Krasocin,Moskorzew,Radków,Secemin,Włoszczowa
Kielce|III:Kielce
bartoszycki|III/IV:Górowo Iławeckie;IV:Bartoszyce,Bisztynek,Sępopol;IV/III:Bartoszyce
braniewski|III:Braniewo,Lelkowo,Płoskinia,Wilczęta;III/II:Braniewo,Frombork;III/IV:Pieniężno
działdowski|III:Działdowo,Lidzbark,Płośnica,Rybno;III/IV:Iłowo-Osada
elbląski|II/III:Elbląg,Gronowo Elbląskie,Markusy,Milejewo,Tolkmicko;III:Godkowo;III/II:Młynary,Pasłęk,Rychliki
ełcki|IV/V:Prostki;V/IV:Ełk,Kalinowo,Stare Juchy
giżycki|IV:Giżycko,Ryn;IV/V:Giżycko,Miłki;V/IV:Kruklanki,Wydminy
iławski|III:Iława,Kisielice,Lubawa,Susz,Zalewo
kętrzyński|IV:Barciany,Korsze,Kętrzyn,Reszel,Srokowo
lidzbarski|III:Orneta;III/IV:Lubomino;IV:Kiwity;IV/III:Lidzbark Warmiński
mrągowski|IV:Mikołajki,Mrągowo,Piecki,Sorkwity
nidzicki|III/IV:Kozłowo;IV/III:Janowiec Kościelny,Janowo,Nidzica
nowomiejski|III:Biskupiec,Grodziczno,Kurzętnik,Nowe Miasto Lubawskie
olecki|V:Olecko,Wieliczki,Świętajno;V/IV:Kowale Oleckie
olsztyński|III/IV:Dobre Miasto,Gietrzwałd,Jonkowo,Olsztynek,Świątki;IV:Biskupiec,Kolno;IV/III:Barczewo,Dywity,Jeziorany,Purda,Stawiguda
ostródzki|III:Dąbrówno,Małdyty,Miłakowo,Miłomłyn,Morąg,Ostróda,Łukta;III/IV:Grunwald
piski|IV:Ruciane-Nida;IV/V:Biała Piska,Orzysz,Pisz
szczycieński|IV:Dźwierzuty,Jedwabno,Pasym,Rozogi,Szczytno,Wielbark,Świętajno
gołdapski|IV/V:Banie Mazurskie;V:Dubeninki;V/IV:Gołdap
węgorzewski|IV:Węgorzewo;IV/V:Budry,Pozezdrze
Elbląg|II/III:Elbląg
Olsztyn|IV/III:Olsztyn
chodzieski|II:Budzyń,Chodzież,Margonin,Szamocin
czarnkowsko-trzcianecki|II:Czarnków,Drawsko,Lubasz,Połajewo;II/I:Krzyż Wielkopolski,Trzcianka,Wieleń
gnieźnieński|II:Czerniejewo,Gniezno,Kiszkowo,Kłecko,Mieleszyn,Niechanowo,Trzemeszno,Witkowo,Łubowo
gostyński|II:Borek Wielkopolski,Gostyń,Krobia,Piaski,Pogorzela,Poniec,Pępowo
grodziski|II:Granowo,Grodzisk Wielkopolski,Kamieniec,Rakoniewice,Wielichowo
jarociński|II:Jaraczewo,Jarocin,Kotlin,Żerków
kaliski|II:Blizanów,Brzeziny,Ceków-Kolonia,Godziesze Wielkie,Koźminek,Lisków,Mycielin,Opatówek,Stawiszyn,Szczytniki,Żelazków
kępiński|II:Baranów,Bralin,Kępno,Perzów,Łęka Opatowska;II/III:Rychtal,Trzcinica
kolski|II:Koło,Kościelec;II/III:Babiak,Dąbie,Grzegorzew,Koło,Osiek Mały;III/II:Chodów,Kłodawa,Olszówka,Przedecz
koniński|II:Golina,Grodziec,Kazimierz Biskupi,Kleczew,Kramsk,Krzymów,Rychwał,Rzgów,Skulsk,Stare Miasto,Wilczyn,Ślesin;II/III:Sompolno,Wierzbinek
kościański|II:Czempiń,Kościan,Krzywiń,Śmigiel
krotoszyński|II:Kobylin,Koźmin Wielkopolski,Krotoszyn,Rozdrażew,Sulmierzyce,Zduny
leszczyński|II:Krzemieniewo,Lipno,Osieczna,Rydzyna,Wijewo,Włoszakowice,Święciechowa
międzychodzki|II:Chrzypsko Wielkie,Kwilcz,Międzychód,Sieraków
nowotomyski|II:Kuślin,Lwówek,Miedzichowo,Nowy Tomyśl,Opalenica,Zbąszyń
obornicki|II:Oborniki,Rogoźno,Ryczywół
ostrowski|II:Nowe Skalmierzyce,Odolanów,Ostrów Wielkopolski,Przygodzice,Raszków,Sieroszewice,Sośnie
ostrzeszowski|II:Czajków,Doruchów,Grabów nad Prosną,Kobyla Góra,Kraszewice,Mikstat,Ostrzeszów
pilski|II:Białośliwie,Kaczory,Miasteczko Krajeńskie,Piła,Ujście,Wyrzysk,Wysoka,Łobżenica;II/I:Szydłowo
pleszewski|II:Chocz,Czermin,Dobrzyca,Gizałki,Gołuchów,Pleszew
poznański|II:Buk,Czerwonak,Dopiewo,Kleszczewo,Komorniki,Kostrzyn,Kórnik,Luboń,Mosina,Murowana Goślina,Pobiedziska,Puszczykowo,Rokietnica,Stęszew,Suchy Las,Swarzędz,Tarnowo Podgórne
rawicki|II:Bojanowo,Jutrosin,Miejska Górka,Pakosław,Rawicz
słupecki|II:Lądek,Orchowo,Ostrowite,Powidz,Strzałkowo,Słupca,Zagórów
szamotulski|II:Duszniki,Kaźmierz,Obrzycko,Ostroróg,Pniewy,Szamotuły,Wronki
średzki|II:Dominowo,Krzykosy,Nowe Miasto nad Wartą,Zaniemyśl,Środa Wielkopolska
śremski|II:Brodnica,Dolsk,Książ Wielkopolski,Śrem
turecki|II:Brudzew,Dobra,Kawęczyn,Malanów,Przykona,Tuliszków,Turek,Władysławów
wągrowiecki|II:Damasławek,Gołańcz,Mieścisko,Skoki,Wapno,Wągrowiec
wolsztyński|II:Przemęt,Siedlec,Wolsztyn
wrzesiński|II:Kołaczkowo,Miłosław,Nekla,Pyzdry,Września
złotowski|I/II:Jastrowie,Okonek;II:Krajenka,Lipka,Zakrzewo,Złotów;II/I:Tarnówka,Złotów
Kalisz|II:Kalisz
Konin|II:Konin
Leszno|II:Leszno
Poznań|II:Poznań
białogardzki|I:Białogard,Karlino,Tychowo
choszczeński|I:Choszczno,Drawno,Krzęcin,Pełczyce,Recz;I/II:Bierzwnik
drawski|I:Czaplinek,Drawsko Pomorskie,Kalisz Pomorski,Wierzchowo,Złocieniec
goleniowski|I:Goleniów,Maszewo,Nowogard,Osina,Przybiernów,Stepnica
gryficki|I:Brojce,Gryfice,Karnice,Płoty,Rewal,Trzebiatów
gryfiński|I:Banie,Cedynia,Chojna,Gryfino,Mieszkowice,Moryń,Stare Czarnowo,Trzcińsko-Zdrój,Widuchowa
kamieński|I:Dziwnów,Golczewo,Kamień Pomorski,Międzyzdroje,Wolin,Świerzno
kołobrzeski|I:Dygowo,Gościno,Kołobrzeg,Rymań,Siemyśl,Ustronie Morskie
koszaliński|I:Biesiekierz,Bobolice,Będzino,Manowo,Mielno,Polanów,Sianów,Świeszyno
myśliborski|I:Boleszkowice,Dębno,Myślibórz;I/II:Barlinek,Nowogródek Pomorski
policki|I:Dobra (Szczecińska),Kołbaskowo,Nowe Warpno,Police
pyrzycki|I:Bielice,Kozielice,Lipiany,Przelewice,Pyrzyce,Warnice
sławieński|I:Darłowo,Malechowo,Postomino,Sławno
stargardzki|I:Chociwel,Dobrzany,Dolice,Ińsko,Kobylanka,Marianowo,Stara Dąbrowa,Stargard,Suchań
szczecinecki|I:Barwice,Biały Bór,Grzmiąca,Szczecinek;I/II:Borne Sulinowo,Szczecinek
świdwiński|I:Brzeżno,Połczyn-Zdrój,Rąbino,Sławoborze,Świdwin
wałecki|I:Mirosławiec;I/II:Człopa,Tuczno,Wałcz
łobeski|I:Dobra,Radowo Małe,Resko,Węgorzyno,Łobez
Koszalin|I:Koszalin
Szczecin|I:Szczecin
Świnoujście|I:Świnoujście
"""

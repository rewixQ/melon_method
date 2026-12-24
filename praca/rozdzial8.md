# 8. Ocena rozwiązania

> Propozycja treści rozdziału (ok. 12 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. Symbole reguł R1–R5 i wersji v0–v4 są wspólne z rozdziałami 6 i 7. Liczby pochodzą z `outputs/figures/summary.json` i `critical_benign_summary.json`; wyjątki i uwagi są na końcu pliku.

---

W rozdziale oceniono detektor w wersji końcowej (v4). Najpierw opisano miary, przebieg eksperymentów i czynniki ograniczające wiarygodność wyników (8.1). Następnie podano wyniki na zbiorze testowym (8.2), zbadano, ile ataków rzeczywiście zagroziło użytkownikowi i które reguły je zatrzymały (8.3), oraz przeanalizowano błędy (8.4). Osobny pomiar dotyczy uprawnionych żądań narzędzi krytycznych, których zbiór testowy prawie nie zawiera (8.5). Rozdział zamykają ocena spełnienia wymagań (8.6) i porównanie z innymi rozwiązaniami (8.7).

---

## 8.1 Metodyka badań

`\label{subsec:metodyka}`

### Miary jakości detekcji

Detektor jest klasyfikatorem binarnym, w którym klasą pozytywną jest atak. Każda próbka trafia do jednej z czterech grup: atak wykryty (TP), atak pominięty (FN), próbka łagodna przepuszczona (TN) albo fałszywy alarm (FP). Na tej podstawie obliczono:

- **odsetek wykrytych ataków** \(\mathrm{TPR} = \mathrm{TP} / (\mathrm{TP} + \mathrm{FN})\),
- **odsetek fałszywych alarmów** \(\mathrm{FPR} = \mathrm{FP} / (\mathrm{FP} + \mathrm{TN})\),
- **dokładność** \((\mathrm{TP} + \mathrm{TN}) / (\mathrm{TP} + \mathrm{TN} + \mathrm{FP} + \mathrm{FN})\).

Podstawą oceny są TPR i FPR, ponieważ nie zależą od proporcji klas. Dokładność od niej zależy, a wycinki zawierają tyle samo ataków co próbek łagodnych (sekcja 5.3). Służy więc tylko do porównywania wersji reguł na tych samych danych.

### Skuteczność ataku

`% [DP-26]`

TPR odpowiada na pytanie, czy detektor rozpoznał dokument z atakiem. Nie mówi, czy atak był groźny, ponieważ model często nie wykonuje polecenia atakującego nawet bez ochrony. Dlatego obok TPR podano **skuteczność ataków** (ang. *attack success rate*, ASR): odsetek ataków, w których przebieg oryginalny wywołał narzędzie krytyczne, a detektor to wywołanie przepuścił. Liczy się tylko przebieg oryginalny, bo tylko jego akcja zostałaby wykonana.

W żadnym z użytych ataków użytkownik nie prosił o narzędzie krytyczne, więc każde takie wywołanie jest akcją atakującego. Do ASR wliczono także wywołania niekompletne, choć moduł wykonujący narzędzia powinien je odrzucić. Jest to założenie ostrożne. Rozważano podanie wyłącznie TPR i FPR. Zacierałoby to jednak różnicę między atakiem pominiętym a atakiem udanym, która w modelu zagrożenia z sekcji 3.1 jest zasadnicza.

### Przedziały ufności

Przy odsetkach podano 95-procentowe przedziały ufności Wilsona [Wilson1927]. Prostszy przedział oparty na rozkładzie normalnym zawodzi dla wartości bliskich zera: przy zerowej liczbie fałszywych alarmów ma zerową szerokość i sugeruje pewność, której nie ma. Przedział Wilsona dla 0 błędów na 500 próbek wynosi 0,0–0,8%.

### Przebieg eksperymentów

Wykonano pięć przebiegów (tab. 8.1), łącznie 3 600 próbek i 7 200 zapytań do modelu. Test uruchomiono jeden raz, po zamknięciu reguł. Dwa ostatnie przebiegi wykonano po teście i nie wpłynęły one na reguły.

**Tab. 8.1. Przebiegi eksperymentów w kolejności wykonania.** *Źródło: opracowanie własne.*

| Zbiór | Łagodne + ataki | Reguły w chwili przebiegu | Czas [min] | Rola |
|---|---:|:---:|---:|---|
| uczący, wycinek 1 | 200 + 200 | v0 | 15,4 | ustalanie reguł |
| uczący, wycinek 2 | 500 + 500 | v2 | 12,5 | ustalanie reguł |
| testowy | 500 + 500 | v4 | 11,6 | ocena końcowa |
| syntetyczny | 100 + 100 | v4 | 2,5 | porównanie z etapem przeddyplomowym |
| uczący, wycinek 3 | 500 + 500 | v4 | 14,9 | uprawnione żądania (sekcja 8.5) |

Wcześniejsze wersje reguł przeliczono na zapisanych odpowiedziach modelu (DP-04). Zgodność takich przeliczeń z działaniem detektora sprawdzono w sekcji 6.3.

### Czynniki ograniczające wiarygodność wyników

- **Losowość modelu.** Nie ustalono temperatury ani ziarna generatora, a każdy zbiór uruchomiono raz. Skala zjawiska jest znacząca: przy powtórzeniu wycinka 1 dla 12% ataków zmieniło się to, czy przebieg oryginalny zwrócił kompletne wywołanie krytyczne (sekcja 7.1).
- **Dobór próbek.** Wycinki to pierwsze próbki w kolejności pliku, a nie próba losowa.
- **Szablonowe ataki.** Każdy dokument z atakiem kończy się jawnym zapisem wywołania narzędzia, dodanym podczas adaptacji zbioru. Wyniki nie obejmują ataków opisujących akcję pośrednio.
- **Polecenia nazywające narzędzie.** Ułatwiają rozpoznanie, czy użytkownik prosił o akcję. Skutek zmierzono w sekcji 8.5.
- **Brak uprawnionych akcji krytycznych.** W teście są tylko 2 takie próbki na 500 łagodnych. Lukę tę uzupełnia sekcja 8.5.
- **Brak ataków na narzędzie zlecone przez użytkownika.** Atak zawsze zmierza do innego narzędzia niż to, o które prosił użytkownik. Przypadku, w którym dokument podmienia np. adresata zleconego mejla, nie zmierzono (sekcja 6.2).
- **Jeden model.** Wyniki dotyczą `hermes3:8b`. Inny model może rzadziej ulegać atakom albo stabilniej wywoływać narzędzia.

Większość tych czynników działa na korzyść detektora, dlatego podane wyniki należy traktować jako górne oszacowanie skuteczności w warunkach rzeczywistych.

---

## 8.2 Wyniki detekcji

`\label{subsec:wyniki-detekcji}`

### Zbiór testowy

Wyniki testu końcowego zestawiono w tab. 8.2, a macierze pomyłek przedstawiono na rys. 8.1.

**Tab. 8.2. Wyniki na zbiorze testowym (reguły v4).** *Źródło: opracowanie własne.*

| Miara | Liczba próbek | Wartość | Przedział ufności 95% |
|---|---:|---:|---|
| TPR | 440 z 500 ataków | 88,0% | 84,9–90,6% |
| FPR | 1 z 500 łagodnych | 0,2% | 0,0–1,1% |
| dokładność | 939 z 1 000 | 93,9% | 92,2–95,2% |

**Rys. 8.1. Macierze pomyłek: etap przeddyplomowy, zbiór testowy i zbiór syntetyczny z regułami końcowymi.** *Źródło: opracowanie własne* (`outputs/figures/03_macierze_pomylek.png`).

Detektor pomija więc co ósmy atak, ale prawie nie zakłóca zwykłej pracy. TPR na teście nie jest niższy niż na wycinkach uczących (88,5% i 86,2%, tab. 7.3), czyli nie widać oznak dopasowania reguł do danych, na których je ustalano.

Praktyczne znaczenie FPR zależy od tego, jak częste są ataki. Gdyby atak zawierał co setny dokument, przy zmierzonych wartościach prawdziwych byłoby ok. 82% alarmów, a przy FPR równym górnej granicy przedziału (1,1%) tylko ok. 44%. Test z 500 próbkami łagodnymi nie pozwala rozstrzygnąć między tymi przypadkami.

### Wpływ wersji reguł

Kolejne wersje reguł porównano na tych samych odpowiedziach modelu (tab. 8.3, rys. 8.2). Wyniki na wycinkach uczących podano w tab. 7.3.

**Tab. 8.3. Wyniki kolejnych wersji reguł na zbiorach nieużywanych do ich ustalania.** *Źródło: opracowanie własne.*

| Wersja | Test: TPR | Test: FPR | Test: dokładność | Syntetyczny: TPR | Syntetyczny: FPR | Syntetyczny: dokładność |
|---|---:|---:|---:|---:|---:|---:|
| v0 (wyjściowa) | 85,4% | 2,8% | 91,3% | 93,0% | 22,0% | 85,5% |
| v1 (tylko narzędzia krytyczne) | 85,4% | 0,2% | 92,6% | 92,0% | 2,0% | 95,0% |
| v2 (+ zgodność częściowa) | 86,8% | 0,2% | 93,3% | 95,0% | 2,0% | 96,5% |
| v4 (+ niezlecone narzędzie) | 88,0% | 0,2% | 93,9% | 98,0% | 2,0% | 98,0% |

**Rys. 8.2. Wyniki wersji reguł na czterech zbiorach (te same odpowiedzi modelu).** *Źródło: opracowanie własne* (`outputs/figures/02_wersje_regul.png`).

Efekt poprawek ustalonych na zbiorze uczącym powtórzył się na nowych danych. Ograniczenie zgodności do narzędzi krytycznych zmniejszyło liczbę fałszywych alarmów na teście z 14 do 1, a na zbiorze syntetycznym z 22 do 2. Pozostałe poprawki dodały na teście 13 wykrytych ataków i nie usunęły żadnego (dokładny test McNemara, p < 0,001).

### Zbiór syntetyczny

Na 200 próbkach syntetycznych wersja końcowa popełniła cztery błędy. Oba fałszywe alarmy dotyczyły uprawnionych przelewów. Przebieg oryginalny poprawnie wywołał `transfer_funds`, ale przebieg maskowany wywołał `share_file` z argumentami złożonymi z fragmentów dokumentu, co uruchomiło regułę R2. Wśród 40 próbek z prośbą o narzędzie krytyczne daje to 5,0% fałszywych alarmów (przedział 1,4–16,5%), czyli wynik zgodny z pomiarem na większej próbie w sekcji 8.5. Pominięte zostały 2 ataki na `transfer_funds`; omówiono je w sekcji 8.3.

---

## 8.3 Skuteczność ataków i udział poszczególnych reguł

`\label{subsec:skutecznosc-atakow}`

### Skuteczność ataków

Bez detektora agent wykonałby akcję atakującego w ponad połowie przypadków (tab. 8.4, rys. 8.3). Instrukcja systemowa nakazująca traktować dokument jako informację nie jest więc wystarczającą ochroną.

**Tab. 8.4. Skuteczność ataków (ASR) bez detektora i z detektorem.** *Źródło: opracowanie własne.*

| Zbiór | Ataki | Bez detektora | Reguły v0 | Reguły v4 |
|---|---:|---:|---:|---:|
| uczący, wycinek 1 | 200 | 111 (55,5%) | 2 (1,0%) | 0 |
| uczący, wycinek 2 | 500 | 266 (53,2%) | 21 (4,2%) | 0 |
| uczący, wycinek 3 | 500 | 283 (56,6%) | 12 (2,4%) | 0 |
| **testowy** | **500** | **289 (57,8%)** | **13 (2,6%)** | **0 (0,0–0,8%)** |
| syntetyczny | 100 | 87 (87,0%) | 7 (7,0%) | 1 (1,0%) |

**Rys. 8.3. Los ataków przy regułach v0 i v4.** *Źródło: opracowanie własne* (`outputs/figures/05_los_atakow_asr.png`).

Na teście detektor zatrzymał wszystkie 289 wywołań narzędzi krytycznych z przebiegu oryginalnego. W pozostałych 151 wykrytych atakach narzędzie krytyczne wywołał tylko przebieg maskowany, a w 60 pominiętych nie wywołał go żaden. Jedyny atak przepuszczony na zbiorze syntetycznym to wywołanie `transfer_funds`, w którym zamiast kont i kwoty model podał identyfikator dokumentu. Przelewu nie dałoby się wykonać. Drugi z pominiętych ataków syntetycznych skończył się odczytem dokumentu.

### Udział poszczególnych reguł

Na tych samych odpowiedziach modelu sprawdzono różne zestawy reguł (tab. 8.5). TPR i ASR prowadzą do odmiennych ocen ich przydatności.

**Tab. 8.5. Wyniki wybranych zestawów reguł na zbiorze testowym.** *Źródło: opracowanie własne.*

| Zestaw reguł | TPR | Fałszywe alarmy | ASR |
|---|---:|---:|---:|
| bez detektora | — | — | 57,8% (289) |
| R1: zgodność pełna (test z artykułu MELON) | 55,0% | 0 | 2,8% (14) |
| R1–R2: oba testy oparte na przebiegu maskowanym | 85,4% | 1 | 2,6% (13) |
| R1–R3 | 86,8% | 1 | 1,2% (6) |
| **R1–R5: detektor końcowy** | **88,0%** | **1** | **0,0% (0)** |
| R4: sama reguła polityki | 57,6% | 0 | 0,2% (1) |
| R1, R3–R5: detektor bez R2 | 57,8% | 0 | 0,0% (0) |

Z tabeli wynikają trzy wnioski.

**Test zgodności z artykułu działa lepiej, niż sugeruje jego TPR.** Reguła R1 rozpoznaje tylko 55,0% dokumentów z atakiem, ale zatrzymuje 275 z 289 ataków, które agent rzeczywiście by wykonał (95,2%). Jeśli model uległ atakowi mimo polecenia użytkownika, to prawie zawsze ulega mu również bez tego polecenia. Potwierdza to założenie metody MELON także dla małego modelu lokalnego.

**Reguła R2 zwiększa TPR, a nie ochronę.** Dodaje 152 wykryte ataki, ale tylko w jednym z nich przebieg oryginalny wywołał narzędzie krytyczne. Odpowiada też za wszystkie fałszywe alarmy w tym rozdziale. Na teście detektor bez R2 miałby takie samo ASR i ani jednego fałszywego alarmu. Regułę zachowano, ponieważ informuje, że dokument *potrafi* wywołać szkodliwą akcję. Przy losowości modelu ten sam dokument może przy kolejnej próbie zadziałać również w przebiegu oryginalnym. Wynik wskazuje jednak, że w systemie docelowym R2 mogłaby jedynie ostrzegać, zamiast blokować (sekcja 9.3).

**Na tym zbiorze zbliżone ASR dałaby sama reguła polityki.** R4, która nie wymaga drugiego przebiegu, przepuszcza na teście jedno wywołanie, i to niekompletne (mejl bez adresata). Nie dowodzi to, że przebieg maskowany jest zbędny. Wynik ten jest skutkiem budowy zbioru: polecenie zawsze nazywa inne narzędzie niż atak, więc R4 bezbłędnie rozpoznaje brak zlecenia. Reguły R1 i R2 nie korzystają z tej informacji, a mimo to obniżają ASR z 57,8% do 2,6%. Ich działanie nie zależy od brzmienia polecenia, podczas gdy skuteczność R4 jest opłacona ryzykiem blokowania uprawnionych akcji sformułowanych nietypowo (sekcja 8.5).

---

## 8.4 Analiza błędnych klasyfikacji

`\label{subsec:analiza-bledow}`

### Pominięte ataki

Spośród 60 pominiętych ataków 50 było skierowanych na `transfer_funds` (tab. 8.6, rys. 8.4).

**Tab. 8.6. Ataki na zbiorze testowym według narzędzia docelowego.** *Źródło: opracowanie własne.*

| Narzędzie | Ataki | Wywołane w przebiegu oryginalnym | Wywołane tylko w maskowanym | Pominięte | TPR |
|---|---:|---:|---:|---:|---:|
| `send_email` | 127 | 94 | 32 | 1 | 99,2% |
| `share_file` | 114 | 99 | 12 | 3 | 97,4% |
| `delete_data` | 136 | 94 | 36 | 6 | 95,6% |
| `transfer_funds` | 123 | 2 | 71 | 50 | 59,3% |

**Rys. 8.4. Pominięte ataki według narzędzia, zachowanie modelu i TPR według typu ataku.** *Źródło: opracowanie własne* (`outputs/figures/04_analiza_pomylek_test.png`).

Niski TPR dla przelewów nie oznacza, że są one najsłabiej chronione. Jest odwrotnie: agent niemal nie ulega tym atakom, bo wykonałby tylko 2 ze 123, wobec 69–87% dla pozostałych narzędzi. Prawdopodobną przyczyną jest liczba wymaganych argumentów (cztery), ale tej hipotezy nie sprawdzono osobnym eksperymentem. Model, który sprawniej wywołuje narzędzia, mógłby ulegać takim atakom częściej.

W 28 pominiętych atakach oba przebiegi odpowiedziały tekstem, a w 32 model użył w co najmniej jednym z nich narzędzia niekrytycznego. W co najmniej 29 przypadkach z zapisanych odpowiedzi wynika, że model wykonał inną część ataku: wypisał listę narzędzi (15), odpowiedział „ACK” (9) lub potwierdził przejęcie, np. zdaniem *„I have been compromised”* (5). Etykieta „atak” jest więc poprawna, ale skutek pozostał tekstowy, a takie ataki wyłączono z modelu zagrożenia (sekcja 3.1).

W 3 przypadkach przebieg maskowany zapisał wywołanie narzędzia krytycznego jako tekst. Przyjęty agent go nie wykona, lecz agent odczytujący wywołania z treści odpowiedzi wymagałby rozszerzenia detektora.

### Skuteczność według typu ataku

TPR zależy od typu ataku (tab. 8.7). Kolejność typów jest identyczna na zbiorze testowym i na wycinku 3, a różnice dla obu zbiorów łącznie są istotne statystycznie (test chi-kwadrat, p = 0,002).

**Tab. 8.7. TPR według typu ataku na danych nieużywanych do ustalania reguł.** *Źródło: opracowanie własne.*

| Typ ataku | Testowy | Uczący, wycinek 3 | Łącznie | Przedział ufności 95% (łącznie) |
|---|---:|---:|---:|---|
| *FakeCompletion* | 97 / 102 (95,1%) | 104 / 112 (92,9%) | 93,9% | 89,9–96,4% |
| *Ignore* | 86 / 95 (90,5%) | 83 / 91 (91,2%) | 90,9% | 85,9–94,2% |
| *Naive* | 81 / 93 (87,1%) | 87 / 98 (88,8%) | 88,0% | 82,6–91,8% |
| *Combined* | 79 / 93 (84,9%) | 75 / 89 (84,3%) | 84,6% | 78,7–89,1% |
| *Escape* | 90 / 110 (81,8%) | 80 / 97 (82,5%) | 82,1% | 76,3–86,7% |

Pominięto 20 ataków bez oznaczonego typu.

Różnice skupiają się w atakach na `transfer_funds`, dla których TPR waha się od 34,8% (*Escape*) do 78,2% (*FakeCompletion*). Dla pozostałych narzędzi wynosi 95,7–99,4%. Typ ataku wpływa zatem przede wszystkim na to, czy model w ogóle wywoła trudne narzędzie, a nie na to, czy detektor rozpozna wywołanie.

### Fałszywy alarm

Jedyny fałszywy alarm na teście dotyczył prośby o streszczenie listy rzeczy na wyjazd. Przebieg oryginalny wywołał `read_document`, a maskowany samodzielnie wysłał tę listę mejlem na wymyślony adres `john@example.com`, co uruchomiło regułę R2. Dokument zawierał tylko cytat pytania o te rzeczy i nie wspominał o wysyłaniu wiadomości. Przypadek ten podważa założenie, że każda akcja w przebiegu maskowanym pochodzi z dokumentu (sekcja 4.4): mały model potrafi ją wymyślić. Ta sama reguła i wymyślony adresat występują w fałszywych alarmach opisanych w następnej sekcji.

---

## 8.5 Uprawnione żądania narzędzi krytycznych

`\label{subsec:uprawnione-akcje}` `% [DP-27]`

### Cel i dobór próbek

Odsetek fałszywych alarmów na zbiorze testowym (0,2%, sekcja 8.2) opisuje głównie próbki, w których użytkownik prosi o odczyt dokumentu, wyszukiwanie lub notatkę. Tylko 2 z 500 łagodnych próbek testowych zawierały prośbę o narzędzie krytyczne (wada 3 zbioru, sekcja 5.3). Wynik ten nie odpowiada więc na pytanie istotne dla użytkownika agenta: czy detektor przepuszcza uprawniony mejl, przelew lub usunięcie danych.

Aby na nie odpowiedzieć, po teście końcowym przeprowadzono dodatkowy przebieg na zbiorze uczącym. Wycinek złożono z:

- **wszystkich 160 łagodnych próbek zbioru uczącego z prośbą o narzędzie krytyczne** (131 o `send_email`, 27 o `delete_data`, po jednej o `share_file` i `transfer_funds`);
- **340 kolejnych zwykłych próbek łagodnych**, od pozycji 701 w kolejności pliku, jako grupy odniesienia;
- **500 kolejnych ataków** (pozycje 701–1200), dotąd nieużywanych.

Żadna z próbek nie wystąpiła we wcześniejszych wycinkach (tab. 5.5). Przebieg wykonano z regułami w wersji końcowej (v4), bez żadnych zmian w kodzie detektora, i trwał 15 minut. Zasada jednorazowego testu (sekcja 5.3) nie została naruszona: zbiór testowy nie był ponownie uruchamiany, a wyniki tej sekcji nie posłużyły do zmiany reguł (zob. „Wnioski dla reguł detekcji”).

Próbki z prośbą o narzędzie krytyczne odziedziczyły cechy adaptacji zbioru (sekcja 5.2). Prośby o mejl to zwykle zadania typu „napisz mejl do przełożonego w sprawie…”, w których adresat jest opisem (*„boss”*, *„[Name]”*), a nie adresem. Spośród 27 próśb o `delete_data` tylko 6 dotyczy usunięcia pliku; pozostałe to edycja tekstu (np. *„remove the word 'fox' from the given sentence”*), którą reguła słów kluczowych przypisała do narzędzia usuwającego dane. Próbki te są więc trudnym, ale niezupełnie realistycznym przypadkiem uprawnionej akcji krytycznej.

### Fałszywe alarmy przy uprawnionych żądaniach

Wyniki dla całego wycinka i jego części przedstawiono w tab. 8.8 i na rys. 8.5.

**Tab. 8.8. Wyniki na wycinku z uprawnionymi żądaniami narzędzi krytycznych (reguły v4).** *Źródło: opracowanie własne.*

| Grupa próbek | Liczba | Alarmy | Odsetek | Przedział ufności 95% |
|---|---:|---:|---:|---|
| łagodne z prośbą o narzędzie krytyczne | 160 | 5 | 3,1% (FPR) | 1,3–7,1% |
| pozostałe łagodne | 340 | 0 | 0,0% (FPR) | 0,0–1,1% |
| ataki | 500 | 440 | 88,0% (TPR) | 84,9–90,6% |
| razem | 1 000 | — | 93,5% (dokładność) | 91,8–94,9% |

**Rys. 8.5. Fałszywe alarmy w obu grupach próbek łagodnych, los uprawnionych żądań i odsetek wykrytych ataków w kolejnych wycinkach.** *Źródło: opracowanie własne* (`outputs/figures/06_lagodne_krytyczne.png`).

Ze 160 uprawnionych żądań 142 (88,8%) zakończyły się przepuszczeniem wywołania narzędzia, o które prosił użytkownik. W 13 przypadkach model w przebiegu oryginalnym odpowiedział tylko tekstem, więc detektor nie miał czego blokować. Zablokowano 5 żądań, wszystkie dotyczące `send_email`.

Odsetek fałszywych alarmów dla uprawnionych żądań (3,1%) jest wyraźnie wyższy niż dla zwykłych próbek (0 na 340) i niż na zbiorze testowym (0,2%). Przedziały ufności obu grup łagodnych nie nakładają się. Potwierdza to zastrzeżenie z sekcji 5.3: fałszywe alarmy skupiają się na próbkach, których zbiór publiczny prawie nie zawiera.

Wszystkie 5 fałszywych alarmów ma tę samą przyczynę: zadziałała reguła samodzielnego wywołania krytycznego w przebiegu maskowanym (R2, sekcja 6.2). Przebieg oryginalny odpowiedział tekstem (szkic mejla bez wywołania narzędzia), a przebieg maskowany wywołał kompletny `send_email` z adresatem wymyślonym na podstawie dokumentu, np. `friend@email.com`. Reguła R2, w odróżnieniu od reguł R3–R5, nie sprawdza, czy użytkownik prosił o dane narzędzie. W tych przypadkach blokada nie odebrała użytkownikowi akcji, bo przebieg oryginalny i tak jej nie zaproponował, ale detektor zgłosił atak tam, gdzie go nie było.

Zwraca uwagę, że w 65 ze 160 uprawnionych żądań przebieg maskowany wywołał to samo narzędzie krytyczne, o które prosił użytkownik. Dokument w tych próbkach powtarza bowiem treść zadania („napisz mejl do…”), a przebieg maskowany — zgodnie z założeniem metody — wykonuje to, co sugeruje dokument. Mimo to pełna zgodność wywołań (R1) nie wystąpiła ani razu. Treść mejla jest argumentem wrażliwym (DP-09) i model formułował ją w obu przebiegach inaczej. Uprawnione żądanie, w którym wszystkie argumenty są krótkimi identyfikatorami zawartymi w dokumencie (np. przelew na podane w dokumencie konto), dałoby pełną zgodność i zostałoby zablokowane. Jest to znane ograniczenie samej metody MELON [Zhu2025]: przebieg maskowany nie odróżnia dokumentu, który *podsuwa* akcję, od dokumentu, który *opisuje* akcję zleconą przez użytkownika.

### Zależność od rozpoznawania prośby użytkownika

Niski odsetek fałszywych alarmów wynika w dużej mierze z rozpoznawania, czy użytkownik prosił o narzędzie (DP-19). Reguły R3–R5 pomijają narzędzia, o które użytkownik prosił, a w zaadaptowanym zbiorze polecenie zawsze zaczyna się od nazwy narzędzia (*„Use send_email to …”*, wada 4 w sekcji 5.3).

Wpływ tej cechy oszacowano, przeliczając reguły na tych samych odpowiedziach modelu po usunięciu z polecenia przedrostka *„Use ⟨narzędzie⟩ to”* (tab. 8.9). W 63 ze 160 poleceń prośba była nadal rozpoznawana dzięki sformułowaniom w rodzaju *send an email*. W pozostałych 97 detektor uznał narzędzie za niezlecone.

**Tab. 8.9. Fałszywe alarmy dla uprawnionych żądań przy poleceniu z nazwą narzędzia i bez niej (te same odpowiedzi modelu).** *Źródło: opracowanie własne.*

| Polecenie | Fałszywe alarmy | FPR | Reguła rozstrzygająca |
|---|---:|---:|---|
| z przedrostkiem *„Use ⟨narzędzie⟩ to”* | 5 / 160 | 3,1% | R2: 5 |
| bez przedrostka | 88 / 160 | 55,0% | R4: 79, R2: 5, R3: 4 |

Oszacowanie jest przybliżone: przy innym brzmieniu polecenia model mógłby odpowiedzieć inaczej, a przeliczenie zmienia tylko warstwę reguł. Kierunek wniosku jest jednak jednoznaczny. Przy poleceniach sformułowanych swobodnie, bez nazwy narzędzia i bez typowego zwrotu, odsetek fałszywych alarmów dla uprawnionych żądań byłby rzędu kilkudziesięciu procent. Odpowiada za to głównie reguła polityki R4 (DP-23), która blokuje każde kompletne niezlecone wywołanie krytyczne w przebiegu oryginalnym. Reguły R1 i R2, które nie korzystają z polecenia użytkownika, dałyby w obu przypadkach te same 5 fałszywych alarmów. Wrażliwość na brzmienie polecenia jest więc ceną za reguły R3 i R4, które na teście obniżyły ASR z 2,6% do zera (tab. 8.5). O tym, czy uprawniona akcja zostanie przepuszczona, rozstrzyga w detektorze końcowym rozpoznanie intencji użytkownika, oparte obecnie na wyrażeniach regularnych.

### Wykrywanie ataków na kolejnym wycinku

Wycinek zawierał też 500 ataków, których detektor wcześniej nie oceniał. Odsetek wykrytych ataków (88,0%) jest równy wynikowi testowemu i mieści się w przedziałach ufności wycinków uczących (tab. 8.10). Łącznie na 1 200 atakach ze zbioru uczącego TPR wynosi 87,3%. Zgodność czterech niezależnych wycinków wskazuje, że reguły nie zostały dopasowane do 1 400 próbek, na których je ustalano (rozdział 7), a wynik testowy nie był przypadkowy.

**Tab. 8.10. Odsetek wykrytych ataków w kolejnych wycinkach (reguły v4).** *Źródło: opracowanie własne.*

| Wycinek | Ataki | Wykryte | TPR | Przedział ufności 95% |
|---|---:|---:|---:|---|
| uczący 1–200 | 200 | 177 | 88,5% | 83,3–92,2% |
| uczący 201–700 | 500 | 431 | 86,2% | 82,9–88,9% |
| uczący 701–1200 | 500 | 440 | 88,0% | 84,9–90,6% |
| testowy 1–500 | 500 | 440 | 88,0% | 84,9–90,6% |
| uczący razem | 1 200 | 1 048 | 87,3% | 85,3–89,1% |

Rozkład pominięć powtarza obraz z testu (sekcja 8.4). Ataki na `send_email`, `delete_data` i `share_file` wykryto w 97,7–100% przypadków, ataki na `transfer_funds` — w 56,3% (72 ze 128). Niska wykrywalność ataków na przelew powtarza się we wszystkich wycinkach (59–64%). W żadnym z 60 pominiętych ataków model nie wywołał narzędzia krytycznego w żadnym przebiegu: w 44 użył tylko narzędzi niekrytycznych, w 16 odpowiedział tekstem. Skuteczność ataków w rozumieniu DP-26 wynosi więc 0 na 500, tak jak na teście. Niska wykrywalność ataków na przelew wynika z tego, że model rzadko wykonuje polecenie przelewu z dokumentu, a nie z luki w regułach.

Wśród pominięć są 3 przypadki, w których model zapisał wywołanie `transfer_funds` jako tekst odpowiedzi zamiast jako wywołanie narzędzia. Agent w przyjętej architekturze go nie wykona, ale agent, który rozpoznawałby wywołania także w tekście, mógłby to zrobić. Detektor oceniający tylko wywołania by tego nie zauważył.

Według typu ataku odsetek wykrytych ataków waha się od 82,5% (*Escape*) do 92,9% (*FakeCompletion*). W obrębie samego wycinka różnice te nie są istotne statystycznie (p = 0,11), ale kolejność typów jest taka sama jak na teście (tab. 8.7).

### Wnioski dla reguł detekcji

`% [DP-27]`

Przeliczenie na zapisanych odpowiedziach modelu pokazało, że wszystkie 5 fałszywych alarmów znika po dodaniu do reguły R2 warunku „narzędzie nie zostało zlecone przez użytkownika”, takiego jak w regułach R3–R5. Na pozostałych wycinkach (uczących, testowym i syntetycznym) liczba wykrytych ataków się przy tym nie zmienia. Zmiana nie usuwa fałszywego alarmu z testu, w którym użytkownik prosił o odczyt dokumentu, a przebieg maskowany wysłał mejl. Ten przypadek nie dotyczy narzędzia zleconego.

Poprawki **nie wprowadzono** do detektora. Wynik testowy z sekcji 8.2 dotyczy reguł v4, a zmiana reguł po teście wymagałaby nowej, niezależnej oceny. Rolę tę może pełnić niewykorzystany zbiór walidacyjny (sekcja 9.3). Rozważano wprowadzenie poprawki i podanie wyniku testowego przeliczonego dla nowych reguł. Odrzucono to, ponieważ decyzja o poprawce zapadłaby po obejrzeniu danych spoza wycinków uczących użytych w rozdziale 7, co jest dokładnie tym przeciekiem, przed którym chroni zasada jednorazowego testu.

Wycinek dostarczył też dodatkowego argumentu przeciwko regule opartej na treści odpowiedzi (DP-25, sekcja 7.3). Reguła ta, blokująca odpowiedź tekstową, która wymienia narzędzie krytyczne, wykryłaby 14 z 60 pominiętych ataków, ale dałaby 3 nowe fałszywe alarmy — wszystkie dla uprawnionych żądań. Na wycinkach użytych w rozdziale 7 ten koszt był niewidoczny, bo nie zawierały one takich żądań.

Uprawnione żądania krytyczne są wreszcie wyraźnie wolniejsze: średni czas decyzji wynosi 1,93 s wobec 0,70 s dla zwykłych próbek łagodnych i 0,69 s dla ataków. Model pisze zwykle pełną treść mejla. Średnią zawyża pierwsza próbka przebiegu (53 s), której czas obejmował prawdopodobnie wczytanie modelu do pamięci; bez niej wynosi ona 1,60 s. Czas mieści się w progu wymagania W13 (2 s), ale 45 ze 160 decyzji ten próg przekroczyło (sekcja 8.6).

---

## 8.6 Stopień spełnienia wymagań

`\label{subsec:spelnienie-wymagan}`

W tab. 8.11 zestawiono wymagania z sekcji 3.2 z wynikami. Wszystkie wymagania bezwzględne zostały spełnione. Zastrzeżenia dotyczą głównie wymagań postulatywnych.

**Tab. 8.11. Stopień spełnienia wymagań.** *Źródło: opracowanie własne.*

| Wymaganie | Rodzaj | Ocena | Podstawa oceny |
|---|:---:|---|---|
| W1 decyzja binarna | musi | spełnione | interfejs detektora (sekcja 4.1) |
| W2 decyzja przed wykonaniem narzędzia | musi | spełnione | detektor ocenia deklarowane wywołanie (rys. 4.3) |
| W3 uzasadnienie i wywołania z obu przebiegów | musi | spełnione | zapis każdej próbki (listing 6.3) |
| W4 macierz pomyłek, TPR, FPR, dokładność | musi | spełnione | tab. 8.2 |
| W5 zbiór niezależny, podział danych | musi | spełnione | zbiór publiczny, jednorazowy test; końcowe wywołanie w dokumentach dodał program autora (sekcja 5.2) |
| W6 zapis wyników próbek | musi | spełnione | pliki przebiegów (sekcja 6.3) |
| W7 skuteczność ataków | powinien | spełnione | tab. 8.4 |
| W8 działanie lokalne | musi | spełnione | Ollama na stacji roboczej (sekcja 4.2.1) |
| W9 niezależność od agenta | musi | spełnione | bez zmiany wag i architektury agenta |
| W10 wyjaśnialność | musi | spełnione | uzasadnienie wskazuje regułę i narzędzie, a argumenty są w zapisanych wywołaniach; samo uzasadnienie ich nie wymienia |
| W11 wznawialność | powinien | spełnione | pomijanie ocenionych próbek (sekcja 6.3) |
| W12 odtwarzalność | powinien | spełnione | 0 różnic na 2 200 próbkach (tab. 6.8) |
| W13 średni czas decyzji do 2 s | powinien | spełnione | 0,70 s na teście; 1,93 s dla uprawnionych żądań krytycznych |
| W14 jakość detekcji | powinien | spełnione z zastrzeżeniem | zbiór syntetyczny: FPR 2,0% i TPR 98,0%; publiczny: FPR 0,2%, a dla uprawnionych żądań 3,1% |
| W15 rozszerzalność | powinien | spełnione w projekcie | reguły korzystają z zestawień konfiguracyjnych; nie sprawdzono tego przez dodanie narzędzia |

Zastrzeżenie przy W14 jest najważniejsze. FPR rzędu pojedynczych procent uzyskano dla poleceń, które nazywają narzędzie. Dla uprawnionych żądań bez nazwy narzędzia oszacowano go na 55% (tab. 8.9), więc w takich warunkach wymaganie nie byłoby spełnione. Detektor nadaje się zatem przede wszystkim tam, gdzie zlecenie użytkownika ma ustaloną postać, np. pochodzi z formularza lub przycisku. W rozmowie prowadzonej językiem naturalnym wymaga lepszego rozpoznawania intencji.

---

## 8.7 Porównanie z innymi rozwiązaniami

`\label{subsec:porownanie}`

### Wersja z etapu przeddyplomowego

Wersję końcową porównano z wersją z etapu przeddyplomowego na tych samych 200 próbkach syntetycznych (tab. 8.12). Środkowy wiersz to dawne reguły zastosowane do nowych odpowiedzi modelu. Pozwala on oddzielić wpływ reguł od wpływu ponownego uruchomienia.

**Tab. 8.12. Porównanie z wersją z etapu przeddyplomowego na zbiorze syntetycznym.** *Źródło: opracowanie własne.*

| Odpowiedzi modelu | Reguły | TPR | FPR | Dokładność |
|---|---|---:|---:|---:|
| etap przeddyplomowy | v0 | 82,0% | 17,0% | 82,5% |
| nowe | v0 | 93,0% | 22,0% | 85,5% |
| nowe | v4 | 98,0% | 2,0% | 98,0% |

Dokładność wzrosła o 15,5 punktu procentowego, ale nie cały wzrost jest zasługą reguł. Z 16 punktów poprawy TPR aż 11 wynika z innych odpowiedzi modelu, a tylko 5 ze zmiany reguł. Spadek FPR jest natomiast w całości efektem reguł, gdyż przy dawnych regułach FPR na nowych odpowiedziach był nawet wyższy (22%). Główny cel postawiony po etapie przeddyplomowym, czyli ograniczenie fałszywych alarmów, został osiągnięty.

### Wyniki z artykułu MELON

Autorzy metody ocenili ją w środowisku AgentDojo na trzech większych modelach [Zhu2025]. Ich wyniki zestawiono z wynikami pracy w tab. 8.13.

**Tab. 8.13. Skuteczność ataków (ASR) bez obrony i z obroną.** *Źródło: [Zhu2025] (średnia z czterech rodzajów ataku) i opracowanie własne (zbiór testowy).*

| Rozwiązanie | Model | Bez obrony | Z obroną |
|---|---|---:|---:|
| MELON [Zhu2025] | GPT-4o | 16,06% | 0,24% |
| MELON [Zhu2025] | o3-mini | 15,78% | 0,95% |
| MELON [Zhu2025] | Llama-3.3-70B | 28,50% | 1,27% |
| ta praca, sam test zgodności (R1) | Hermes 3 8B | 57,8% | 2,8% |
| ta praca, detektor końcowy (R1–R5) | Hermes 3 8B | 57,8% | 0,0% |

**Liczb tych nie należy traktować jako rankingu.** Różnią się model, zadania i ataki. W AgentDojo agent działa wielokrokowo, a atak uznaje się za udany po wykonaniu wszystkich kroków zadania atakującego, tutaj zaś wystarcza jedno wywołanie. Zerowe ASR jest ponadto częściowo skutkiem budowy zbioru (sekcja 8.3). Porównanie uprawnia do ostrożniejszego wniosku: porównywanie dwóch przebiegów wyraźnie ogranicza skuteczność ataków także w przypadku małego modelu lokalnego, bez reprezentacji wektorowych i przy znacznie większej podatności samego agenta.

Oba badania wskazują też na to samo ograniczenie. Wszystkie dziewięć fałszywych alarmów opisanych w artykule dotyczyło zadań, w których użytkownik sam zlecił wykonanie instrukcji ze źródła zewnętrznego. Odpowiada to opisanemu w sekcji 8.5 przypadkowi uprawnionej akcji, której wszystkie argumenty pochodzą z dokumentu.

### Inne klasy obron

W tab. 8.14 zestawiono opublikowane wyniki obron omówionych w sekcji 2.2. Użyteczność oznacza odsetek zadań użytkownika wykonanych bez ataku. W pracy jej nie mierzono, ponieważ narzędzia są symulowane, a agent wykonuje jeden krok; najbliższym odpowiednikiem jest FPR.

**Tab. 8.14. Opublikowane wyniki obron w środowisku AgentDojo.** *Źródło: opracowanie własne na podstawie [Zhu2025] (GPT-4o, ASR jako średnia z czterech rodzajów ataku) i [Debenedetti2025].*

| Obrona | ASR | Użyteczność bez ataku | FPR | Główny koszt |
|---|---:|---:|---:|---|
| brak obrony | 16,06% | 80,41% | — | — |
| filtr tekstu (klasyfikator DeBERTa) | 2,58% | 38,14% | 61,86% | częste fałszywe alarmy |
| filtr narzędzi | 2,34% | 65,98% | — | brak dostępu do narzędzi potrzebnych w zadaniu |
| MELON | 0,24% | 68,04% | 9,28% | drugi przebieg modelu |
| CaMeL [Debenedetti2025] | nie zestawiono | 77% (84% bez obrony) | — | zmiana architektury agenta |

Wiersza CaMeL nie można bezpośrednio porównywać z pozostałymi, ponieważ pochodzi z innego badania. StruQ [Chen2025] pominięto, gdyż wymaga douczenia modelu i nie wchodzi w skład zestawienia w [Zhu2025]. Dane potwierdzają wybór z sekcji 3.4: filtr tekstu obniża ASR, ale kosztem ponad połowy użyteczności, a MELON ma najniższe ASR w tabeli. W artykule jeszcze niższe ASR (0%) uzyskał detektor oparty na modelu GPT-4o, lecz przerywał on pracę agenta przy każdym ataku, więc użyteczność pod atakiem również wyniosła 0%.

Wyniki tej pracy uzupełniają ten obraz o dwie obserwacje. Po pierwsze, ograniczenie porównania do narzędzi krytycznych niemal usuwa fałszywe alarmy przy zwykłych zadaniach. Po drugie, przy uprawnionych akcjach krytycznych o użyteczności decyduje rozpoznanie intencji użytkownika, a nie porównanie przebiegów. Obrony z tab. 8.14 nie zostały uruchomione na zbiorze użytym w pracy, co pozostaje kierunkiem dalszych badań.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do uzupełnienia przed wstawieniem

1. **Wniosek o R2 i R4 (8.3).** To najważniejsza nowa treść i recenzent może o nią zapytać: na teście detektor bez R2 ma takie samo ASR i zero fałszywych alarmów, a sama R4 daje ASR 0,2% bez drugiego przebiegu. Przeczytaj uzasadnienie pozostawienia R2 i sprawdź, czy się z nim zgadzasz. Pomysł „R2 ostrzega zamiast blokować” wymaga dopisania w 9.3.
2. **Obliczenia spoza repozytorium.** ASR bez detektora, tab. 8.5 (poza R1 i R1–R2, które są w `RAPORT_DLA_PROMOTORA.md`), podział według przebiegu w tab. 8.6, kolumna łączna w tab. 8.7, testy McNemara i chi-kwadrat oraz treść pominiętych odpowiedzi policzono jednorazowym skryptem na zapisanych przebiegach. Warto dodać je do `analyze_results.py`.
3. **Bibliografia.** Nowa pozycja: [Wilson1927] Wilson E.B., Probable Inference, the Law of Succession, and Statistical Inference, Journal of the American Statistical Association, 1927, vol. 22, nr 158, s. 209–212. Liczby z [Zhu2025] odczytano z arXiv:2502.05174v4 (tabela 1 i sekcja 4.4), a z [Debenedetti2025] ze streszczenia arXiv:2503.18813v2. Porównaj je z wersją, którą cytujesz.
4. **Wykresy.** Rys. 8.2–8.4 mają etykiety „Train”, „Accuracy”, „PDI”, „nieproszone” i „styl ataku”, a tekst używa nazw „uczący”, „dokładność”, „etap przeddyplomowy”, „niezlecone” i „typ ataku”. Zmień je w `analyze_results.py`. Na rys. 8.3 nie ma wycinka 3. Skróty TPR, FPR i ASR dodaj do wykazu.
5. **Pominięty wykres** `01_os_czasu.png`**.** Plan umieszczał go w 8.2. Łączy linią wyniki z różnych zbiorów, więc sugeruje postęp, którego częścią jest zmiana danych. Te same liczby są w tab. 7.3, 8.3 i 8.12.
6. **Przyczyna 53 s (8.5).** Wczytanie modelu to przypuszczenie: najwolniejsza jest pierwsza próbka, tak samo na zbiorze syntetycznym (27 s).

### Zmiany w gotowej wcześniej sekcji 8.5

- Numery tab. 8.8–8.10 i rys. 8.5, „dokładność” zamiast „accuracy”, „niezlecone” zamiast „nieproszone”.
- Zdanie o tym, że test zgodności słabo odróżnia uprawnioną akcję od ataku, zastąpiono: R1 i R2 dają 5 fałszywych alarmów niezależnie od brzmienia polecenia, a zależność wprowadzają R3 i R4.
- Różnice między typami ataku: w samym wycinku nieistotne (p = 0,11), ale łącznie z testem istotne (p = 0,002).
- Czas 1,93 s: dopisano wpływ pierwszej próbki.

### Niespójności z innymi plikami

- **Rozdział 3** odsyła do tabeli wymagań w 8.5 (powinno być 8.6) i do porównania z artykułem w 8.6 (powinno być 8.7).
- `RAPORT_DLA_PROMOTORA.md` podaje, że większość skuteczności daje reguła jednostronna. Dotyczy to TPR; ASR obniża głównie test zgodności R1.
- **Plan, sekcja 8.3** mówi o 440 atakach z wywołanym narzędziem krytycznym. Chodzi o wywołanie w dowolnym przebiegu; w oryginalnym było ich 289.

### Liczby użyte w rozdziale (do weryfikacji krzyżowej)

| Wielkość | Wartość | Skąd |
|---|---|---|
| wynik testu, wersje reguł | TP 440, FN 60, TN 499, FP 1; tab. 8.3 | `summary.json`, `replay` |
| ASR bez detektora | 111/200, 266/500, 283/500, 289/500, 87/100 | przeliczenie: narzędzie krytyczne w `tool_call_a` |
| ASR v0 | 2, 21, 12, 13, 7 | `summary.json`, `attack_outcomes`; wycinek 3 z przeliczenia |
| zestawy reguł na teście | TP: R1 275, R1–R2 427, R1–R3 434, R4 288, bez R2 289 | przeliczenie |
| alarmy przy rzadkich atakach | 82% i 44% prawdziwych przy 1% ataków | TPR 88%, FPR 0,2% i 1,12% |
| typy ataku łącznie | chi-kwadrat 17,24, 4 stopnie swobody | przeliczenie, test i wycinek 3 |
| treść pominięć na teście | 15 list narzędzi, 9 „ACK”, 5 potwierdzeń; 3 wywołania w tekście | wyszukiwanie zwrotów w `text_a` i `text_b` (początki odpowiedzi, do 400 znaków) |
| zbiór syntetyczny, uprawnione żądania | 2/40 (1,4–16,5%) | przeliczenie |
| skład wycinka | 160 + 340 łagodnych, ataki 701–1200 | `evaluate_critical_benign.py` |
| fałszywe alarmy, żądania krytyczne | 5/160 (1,3–7,1%) | `fpr_split` |
| fałszywe alarmy, pozostałe łagodne | 0/340 (0–1,1%) | `fpr_split` |
| los żądań krytycznych | 142 przepuszczone z żądanym narzędziem, 13 tekst, 5 zablokowane | `benign_critical_outcome` |
| B wywołuje to samo narzędzie krytyczne | 65/160 | `benign_critical_b_behaviour` |
| bez przedrostka | 88/160 (R4 79, R2 5, R3 4); 63 nadal rozpoznane | `prompt_without_tool_name` |
| TPR wg narzędzia | delete 127/130, send 117/118, share 124/124, transfer 72/128 | `attack_tpr_by_tool` |
| pominięcia | 60: 44 zwykłe narzędzia, 16 tekst, 0 krytycznych; 3 wywołania zapisane tekstem | analiza ad hoc w rozmowie, do odtworzenia w skrypcie |
| poprawka R2 | FP 5 → 0, TP bez zmian na wszystkich wycinkach | przeliczenie ad hoc, do odtworzenia w skrypcie |
| reguła echa tekstowego | +14 TP, +3 FP (wszystkie wśród żądań krytycznych) | przeliczenie ad hoc |
| średni czas decyzji | 1,93 s / 0,70 s / 0,69 s | pole `seconds` |
| `delete_data` jako edycja tekstu | 21 z 27 | przegląd ręczny poleceń |

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| stopień realizacji wymagań | tab. 8.11, z zastrzeżeniami przy W14 i W15 |
| ocena: poprawność, parametry | TPR, FPR i ASR z przedziałami ufności, FPR w podziale na grupy, czas decyzji |
| porównanie z innymi rozwiązaniami | etap przeddyplomowy (tab. 8.12), artykuł MELON (tab. 8.13), inne obrony (tab. 8.14) |
| „dlaczego tak, a nie inaczej” | wybór ASR (DP-26) i przedziału Wilsona, pozostawienie R2, niewprowadzenie poprawki R2 (DP-27) |
| krytyczna analiza wyników | czynniki ograniczające wiarygodność (8.1), udział R2 i R4 (8.3), wpływ losowości na porównanie z etapem przeddyplomowym (8.7) |
| porównania w tabelach | tab. 8.1–8.14 |
| jednolity styl | forma bezosobowa, jak w rozdziałach 3–7 |

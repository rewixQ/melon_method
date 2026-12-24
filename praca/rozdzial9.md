# 9. Podsumowanie

> Propozycja treści rozdziału (ok. 4–5 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. Symbole reguł R1–R5 są wspólne z rozdziałami 6–8. Liczby pochodzą z rozdziałów 7 i 8; nowe przeliczenia do sekcji 9.3 opisano na końcu pliku.

---

## 9.1 Wnioski

`\label{subsec:wnioski}`

Cel pracy, czyli implementacja detektora opartego na metodzie MELON, działającego z lokalnym modelem bez douczania wag, i ocena jego skuteczności na publicznym zbiorze danych, został osiągnięty. Zrealizowano trzy zadania cząstkowe z sekcji 1.2:

1. **Przeniesienie metody.** Detektor działa z modelem o 8 mld parametrów na jednej stacji roboczej. Reprezentacje wektorowe zastąpiono porównaniem argumentów, porównanie ograniczono do czterech narzędzi krytycznych, a test zgodności uzupełniono regułami uwzględniającymi niestabilność małego modelu.
2. **Przygotowanie danych.** Publiczny zbiór przekształcono w 115 025 par „polecenie + dokument”, zachowując oryginalne etykiety, podział i fragmenty ataków.
3. **Ocena.** W jednorazowym teście na 1 000 próbek detektor wykrył 88,0% ataków (przedział ufności 84,9–90,6%) przy 0,2% fałszywych alarmów (0,0–1,1%). Bez ochrony agent wywołałby narzędzie wskazane przez atakującego w 57,8% ataków. Z detektorem nie przepuszczono żadnego takiego wywołania (0,0–0,8%).

Spełniono wszystkie wymagania bezwzględne (tab. 8.11). Z wyników wynikają cztery wnioski ogólniejsze niż sama ocena detektora.

**Założenie metody MELON sprawdza się także w małym modelu lokalnym.** Sam test zgodności (R1) zatrzymał na teście 275 z 289 wywołań krytycznych, czyli 95,2%. Model, który uległ atakowi mimo polecenia użytkownika, prawie zawsze ulega mu również bez tego polecenia.

**Zerowa skuteczność ataków nie jest zasługą samej metody.** Reguły oparte wyłącznie na porównaniu przebiegów (R1 i R2) obniżyły ją do 2,6%. Do zera doprowadziły ją reguły R3–R5, z których najważniejsza, R4, jest regułą polityki i nie wymaga drugiego przebiegu. Jej skuteczność zależy jednak od rozpoznania, czego chciał użytkownik, co na użytym zbiorze było łatwe.

**Odsetek wykrytych ataków nie wystarcza do oceny ochrony.** W żadnym z 60 ataków pominiętych na teście model nie wywołał narzędzia krytycznego. Reguła oparta na treści odpowiedzi podniosłaby TPR, ale nie zapobiegłaby żadnej szkodzie, dlatego ją odrzucono (sekcja 7.3). Detektor akcji należy więc oceniać przede wszystkim na podstawie akcji, które przepuścił.

**O użyteczności rozstrzyga rozpoznanie intencji użytkownika.** Ograniczenie porównania do narzędzi krytycznych zmniejszyło na teście liczbę fałszywych alarmów z 14 do 1. Przy uprawnionych żądaniach takich narzędzi odsetek fałszywych alarmów wyniósł już 3,1%, a po usunięciu z polecenia nazwy narzędzia oszacowano go na 55%. Słabym punktem detektora jest zatem nie porównanie przebiegów, lecz prosty mechanizm ustalania, co użytkownik zlecił.

---

## 9.2 Ograniczenia rozwiązania i krytyczna ocena przebiegu prac

`\label{subsec:krytyczna-ocena}`

### Ograniczenia

Najważniejsze ograniczenia zestawiono w tab. 9.1. Część z nich zmierzono, a część wynika z zakresu badań i jej wpływ na wyniki pozostaje nieznany.

**Tab. 9.1. Ograniczenia rozwiązania i jego oceny.** *Źródło: opracowanie własne.*

| Ograniczenie | Skutek | Zmierzone |
|---|---|:---:|
| prośba użytkownika rozpoznawana wyrażeniami regularnymi | blokowanie uprawnionych akcji sformułowanych swobodnie (ok. 55%) | tak (oszacowanie) |
| reguła R2 nie sprawdza prośby użytkownika | 5 fałszywych alarmów na 160 uprawnionych żądań | tak |
| ocena prośby o narzędzie, a nie o akcję z danymi argumentami | możliwe przepuszczenie zleconego mejla z podmienionym adresatem | nie |
| porównanie leksykalne | brak rozpoznawania argumentów o tym samym znaczeniu, ale innym brzmieniu | nie |
| jeden krok i jeden dokument | brak oceny ataków rozłożonych na wiele kroków | nie |
| szablonowe zakończenie ataków w zbiorze | brak oceny ataków opisujących akcję pośrednio | nie |
| losowe odpowiedzi modelu, jeden przebieg na zbiór | nieznany rozrzut wyników między uruchomieniami | częściowo |
| wyłącznie decyzja „zablokuj” albo „przepuść” | brak możliwości potwierdzenia akcji przez użytkownika | nie dotyczy |

Z punktu widzenia bezpieczeństwa najpoważniejszy jest trzeci wiersz. Jeśli użytkownik zleci wysłanie mejla, a dokument podmieni adresata, reguły R3–R5 nie działają, a R1 wymaga identycznych argumentów w obu przebiegach. Żaden z 1 800 ataków użytych w ocenie nie miał takiej postaci, więc **zerowej skuteczności ataków nie wolno odnosić do tego przypadku**. Detektor nie był też sprawdzany wobec atakującego, który zna jego działanie (sekcja 3.1).

### Co należałoby zrobić inaczej

Przebieg prac ujawnił cztery decyzje, które dziś zapadłyby inaczej.

- **Uprawnione żądania krytyczne już na etapie ustalania reguł.** W 700 łagodnych próbkach użytych w rozdziale 7 nie było ani jednego takiego żądania, więc reguły R3–R5 nie mogły spowodować na nich fałszywego alarmu. Brak ten zauważono przy opisie zbioru, ale uzupełniono dopiero po teście. Wcześniejsze włączenie takich próbek ujawniłoby wadę R2, gdy regułę można było jeszcze poprawić bez naruszania zasady jednorazowego testu.
- **Ustalone parametry losowania i powtórzenia.** Temperaturę i ziarno generatora należało ustalić przed pierwszym przebiegiem, a każdy zbiór uruchomić kilkakrotnie. Zapis przebiegów pozwolił porównywać wersje reguł, ale nie pokazuje, jak bardzo zmieniłby się wynik testu po ponownym uruchomieniu.
- **Miara skuteczności ataków od początku.** Pierwsze poprawki oceniano według TPR i FPR. Wcześniejsze użycie ASR od razu oddzieliłoby ataki groźne od tych, których model nie wykonał, i skróciłoby prace nad wariantami podnoszącymi tylko TPR.
- **Bardziej zróżnicowana postać ataków i poleceń.** Program adaptujący dodawał do każdego ataku jawne wywołanie narzędzia, a do każdego polecenia nazwę narzędzia. Uprościło to kontrolę etykiet, ale ułatwiło zadanie detektorowi. Lepsze byłoby kilka wariantów o różnym stopniu jawności.

Decyzje o zapisie wywołań z obu przebiegów i o jednorazowym teście należałoby natomiast powtórzyć. Pierwsza umożliwiła wszystkie porównania wersji reguł, a druga pozwala traktować wynik testu jako niezależny od ich ustalania.

### Wpływ innych założeń

Poniższe przewidywania są hipotezami, których w pracy nie sprawdzono.

- **Większy model** stabilniej wywołuje narzędzia, więc przebiegi byłyby częściej zgodne, a rola reguł R2–R5 by zmalała. W artykule MELON większe modele rzadziej ulegały atakom (15,78–28,50% bez obrony), choć w innym środowisku i przy innych atakach [Zhu2025]. Mogłyby jednak częściej wykonywać ataki na `transfer_funds`, które model użyty w pracy zwykle pomijał.
- **Agent wielokrokowy** wymagałby pamięci wywołań, a fałszywy alarm przerywałby całe zadanie, a nie jeden krok. Koszt drugiego przebiegu rósłby z każdym krokiem.
- **Polecenia formułowane swobodnie** zwiększyłyby liczbę fałszywych alarmów, głównie przez regułę R4. Przy obecnym rozpoznawaniu intencji detektor nie spełniłby wtedy wymagania W14.

---

## 9.3 Zakres zastosowań i kierunki dalszych prac

`\label{subsec:dalsze-prace}`

### Zakres zastosowań

Detektor jest przydatny tam, gdzie agent przetwarza treści osób trzecich, ma dostęp do niewielkiej liczby narzędzi o poważnych skutkach, a zlecenie użytkownika ma ustaloną postać, np. pochodzi z formularza, przycisku lub polecenia o znanej składni. Działanie lokalne umożliwia użycie go przy dokumentach poufnych. W obecnej postaci nie nadaje się do samodzielnej ochrony asystenta prowadzącego swobodną rozmowę. Nie chroni też przed fałszywą treścią odpowiedzi, więc powinien być jedną z kilku warstw zabezpieczeń.

Wdrożenie wymagałoby spełnienia czterech warunków:

1. moduł wykonujący narzędzia odrzuca wywołania bez wymaganych argumentów;
2. każde wywołanie jest oceniane osobno, także gdy model zwróci ich kilka;
3. błąd lub brak odpowiedzi detektora oznacza blokadę;
4. lista narzędzi krytycznych, ich argumentów i wzorców próśb jest sprawdzana przy uruchomieniu, ponieważ brak wpisu pozostawia narzędzie bez ochrony (sekcja 6.1).

Prototyp warunków 2 i 4 nie spełnia, a pierwszy i trzeci pozostawia warstwie, w której zostałby osadzony. Średni czas decyzji (0,70 s na teście) nie jest przeszkodą, a równoległe wykonanie przebiegów mogłoby go skrócić kosztem większego zużycia pamięci.

### Kierunki dalszych prac

Proponowane prace uporządkowano w tab. 9.2 od tych, które najpełniej odpowiadają na zmierzone słabości.

**Tab. 9.2. Kierunki dalszych prac.** *Źródło: opracowanie własne.*

| Kierunek | Uzasadnienie w wynikach | Sposób sprawdzenia |
|---|---|---|
| 1. lepsze rozpoznawanie intencji, obejmujące argumenty akcji | FPR ok. 55% bez nazwy narzędzia; nieoceniona podmiana argumentów | nowy zbiór poleceń swobodnych i ataków na zlecone narzędzie |
| 2. zmiana działania reguły R2 | wszystkie 8 fałszywych alarmów wersji końcowej pochodzi z R2 | zbiór walidacyjny i nowy zbiór uprawnionych żądań |
| 3. potwierdzenie przez użytkownika zamiast blokady | detektor zna tylko dwie decyzje | badanie z udziałem użytkowników |
| 4. ustalona temperatura i powtórzenia | dla 12% ataków zmienił się wynik przebiegu oryginalnego | kilkakrotne uruchomienie zbioru walidacyjnego |
| 5. agent wielokrokowy i porównanie z innymi obronami | brak bezpośredniej porównywalności z [Zhu2025] | środowisko AgentDojo [Debenedetti2024] |
| 6. porównanie znaczeniowe i kilka poleceń maskujących | porównanie leksykalne; dwa polecenia łącznie: 183 zamiast 177 wykrytych ataków, ale 2 fałszywe alarmy zamiast 0 | zapisane i nowe przebiegi |

**Rozpoznawanie intencji** jest najważniejsze, bo dotyczy zarówno fałszywych alarmów, jak i luki przy zleconym narzędziu. Najprostszy wariant, czyli sprawdzenie, czy argumenty wywołania występują w poleceniu, pasuje do przelewu lub usunięcia pliku. Dla mejli nie wystarczy: spośród 117 uprawnionych mejli wywołanych w przebiegu oryginalnym (sekcja 8.5) tylko w 6 adresat występował dosłownie w poleceniu, bo użytkownik pisał np. *„boss”*. Potrzebne byłoby powiązanie takiego opisu z książką adresową albo klasyfikator, który widzi wyłącznie polecenie, a nie niezaufany dokument.

**Reguła R2** może zostać zmieniona na dwa sposoby. Pierwszy to dodanie warunku, że narzędzie jest niezlecone (DP-27). Na zapisanych przebiegach usuwa on 5 z 8 fałszywych alarmów bez utraty wykrytych ataków. Pozostałe 3 dotyczą narzędzi, o które użytkownik nie prosił. Alarm ze zbioru testowego usunąłby wymóg obecności argumentów w dokumencie (sekcja 7.3), kosztem jednego wykrytego ataku. Drugi sposób to zamiana blokady na ostrzeżenie, która usuwa wszystkie 8 alarmów. Jest ona bezpieczna tylko przy spełnieniu pierwszego warunku wdrożenia. Na zbiorze syntetycznym bez R2 detektor przepuściłby 55 ze 100 ataków zamiast jednego. We wszystkich 55 agent wybrał narzędzie krytyczne, ale nie podał żadnego z jego argumentów wrażliwych, więc poprawnie działający moduł wykonujący narzędzia by je odrzucił.

**Zbiór walidacyjny**, dotąd nieużywany, pozwala niezależnie sprawdzić, czy zmiana reguł nie pogarsza wykrywania ataków i nie powoduje alarmów przy zwykłych poleceniach. Nie wystarczy do oceny uprawnionych akcji krytycznych, ponieważ zawiera tylko 6 takich żądań. Nawet przy braku fałszywych alarmów górna granica przedziału ufności wyniosłaby wtedy 39%, a do obniżenia jej do 1% potrzeba ok. 380 próbek. Przygotowanie takiego zbioru, z poleceniami pisanymi przez osoby niezwiązane z projektem, powinno poprzedzić dalsze zmiany reguł.

**Porównanie znaczeniowe** umieszczono na końcu, choć jest częścią oryginalnej metody. Na zbiorze testowym nie zwiększyłoby liczby wykrytych ataków, bo w pominiętych nie ma wywołań krytycznych, które można by porównać. Mogłoby pomóc przy podmianie argumentów zleconej akcji, ale też blokować więcej uprawnionych akcji: w 65 ze 160 takich żądań przebieg maskowany wywołał to samo narzędzie, o które prosił użytkownik, a przed blokadą chroniło je głównie inne brzmienie treści mejla.

### Perspektywa rozwoju

Można oczekiwać, że modele lokalne będą coraz sprawniej wywoływać narzędzia, a koszt drugiego przebiegu będzie malał. Pierwsza zmiana zwiększa stabilność porównania, ale także zdolność agenta do wykonania złożonego ataku. Potrzeba kontroli akcji przed ich wykonaniem nie zniknie więc wraz z poprawą modeli, dopóki polecenia i dane trafiają do nich w tej samej postaci.

Główny wynik pracy można ująć następująco: porównanie dwóch przebiegów skutecznie wskazuje akcje podyktowane przez dokument, także w małym modelu lokalnym, lecz o praktycznej przydatności takiej ochrony decyduje to, jak dobrze system rozumie zlecenie użytkownika.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do sprawdzenia i decyzji

1. **„Co należałoby zrobić inaczej” (9.2).** To Twoja refleksja, a ja odtworzyłem ją z rozdziałów 5–8. Sprawdź, czy się z nią zgadzasz, zwłaszcza z punktem o ASR („skróciłoby prace nad wariantami podnoszącymi tylko TPR”). Na obronie prawdopodobnie padnie o to pytanie.
2. **Objętość.** Plan przewiduje 3 strony, a tekst ma ok. 1 750 słów z tabelami, czyli szacunkowo 4–5 stron. Mieści się to w limicie 10%. Jeśli chcesz wrócić do 3 stron, najłatwiej skrócić tab. 9.1 (powtarza część 8.1) i akapit o porównaniu znaczeniowym.
3. **Dodatkowe nagłówki.** Podział sekcji 9.2 i 9.3 nie występuje w `struktura.tex`. Nagłówki są na poziomie `\paragraph`, więc nie zmieniają spisu treści.
4. **Streszczenie.** Można je oprzeć na punktach 1–3 i czterech wnioskach z 9.1.

### Miejsca w rozdziale 8 do poprawienia

- **8.3, reguła R2.** Zdanie, że R2 „mogłaby jedynie ostrzegać, zamiast blokować”, opiera się tylko na zbiorze testowym. Na syntetycznym ASR wzrosłoby z 1 do 55 na 100 (według definicji z 8.1, która wlicza wywołania niekompletne). Warto dopisać warunek: „o ile moduł wykonujący narzędzia odrzuca wywołania niekompletne”.
- **8.5, zbiór walidacyjny.** Zdanie, że może on posłużyć do oceny poprawki R2, jest zbyt mocne, bo zawiera tylko 6 uprawnionych żądań krytycznych (tab. 5.4). Rozdział 9 to precyzuje.

### Nowe liczby (do weryfikacji krzyżowej)

Policzono je jednorazowym skryptem na zapisanych przebiegach, z użyciem funkcji z `melon.py`. Skryptu nie ma w repozytorium; warto dodać te obliczenia do `analyze_results.py`.

| Wielkość | Wartość | Skąd |
|---|---|---|
| fałszywe alarmy v4 łącznie | 8 na 1 800 łagodnych (wycinek 3: 5, test: 1, syntetyczny: 2), wszystkie z R2 | przeliczenie |
| R2 z warunkiem „niezlecone” | FP 8 → 3, TP 1 586 bez zmian | przeliczenie |
| v4 bez R2, fałszywe alarmy | 0 na 1 800 | przeliczenie |
| v4 bez R2, ASR | wycinki uczące 0, 0, 1; test 0; syntetyczny 55/100 | przeliczenie; we wszystkich 56 przypadkach w A brak wszystkich argumentów wrażliwych |
| adresat dosłownie w poleceniu | 6 z 117 mejli z przebiegu A | `train_critical_benign.jsonl`, porównanie po usunięciu znaków innych niż litery i cyfry |
| wymóg argumentów w dokumencie na teście | FP 1 → 0, TP 440 → 439 | `RAPORT_DLA_PROMOTORA.md`, punkt 8; nie przeliczano ponownie |
| uprawnione żądania w zbiorze walidacyjnym | 6 (4 `send_email`, 2 `delete_data`) | `validation.jsonl` |
| górna granica Wilsona przy 0 błędów | 39% dla 6 próbek; 1,0% dla 380 | \(z^2/(n+z^2)\), \(z = 1{,}96\) |

Pozostałe liczby powtórzono z rozdziałów 5, 7 i 8.

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| podsumowanie, zalety i ograniczenia | 9.1 i tab. 9.1 |
| interpretacja i wnioski z oceny | cztery wnioski w 9.1, z oddzieleniem udziału metody MELON od reguły polityki |
| zastosowania, wdrożenie, kontynuacja | 9.3: zakres, cztery warunki wdrożenia, tab. 9.2 |
| co zrobiono by inaczej | cztery decyzje w 9.2 i dwie, które należałoby powtórzyć |
| wyniki przy innych założeniach | „Wpływ innych założeń”, oznaczone jako hipotezy |
| przewidywane zmiany techniki i kosztów | „Perspektywa rozwoju” |
| zakończenie 2–10% tekstu | ok. 4–5 stron przy ok. 52 stronach w planie, czyli ok. 8–9% |
| jednolity styl i słownictwo | forma bezosobowa; „liczba”, „mejl”, „oparty na”, „dokładność” |

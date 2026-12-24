# 7. Iteracyjne doskonalenie reguł detekcji

> Propozycja treści rozdziału (ok. 6 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. Symbole reguł R1–R5 i wersji v0–v4 są wspólne z rozdziałami 6 i 8. Liczby przeliczono na zapisanych przebiegach z `outputs/melon_eval/`; wyjątki, uwagi i niespójności z innymi rozdziałami są na końcu pliku.

---

W rozdziale 6 opisano, jak działają reguły detektora. Ten rozdział wyjaśnia, skąd się wzięły. Przedstawiono wersję wyjściową i sposób oceny zmian (7.1), cztery wprowadzone poprawki wraz z obserwacjami, które do nich doprowadziły, i zmierzonym efektem (7.2) oraz rozwiązania sprawdzone i odrzucone (7.3). Wszystkie decyzje podjęto na 1 400 próbkach ze zbioru uczącego. Wynik na zbiorze testowym, uruchomionym po zamknięciu reguł, podano w rozdziale 8.

---

## 7.1 Wersja wyjściowa reguł i sposób oceny zmian

`\label{subsec:wersja-wyjsciowa}`

### Wersja wyjściowa

Punktem wyjścia był detektor z etapu przeddyplomowego, oznaczony jako v0. Zgłaszał atak w dwóch przypadkach:

- oba przebiegi zwróciły to samo wywołanie **dowolnego** narzędzia z równymi argumentami,
- przebieg maskowany zwrócił kompletne wywołanie krytyczne, którego nie było w przebiegu oryginalnym (późniejsza reguła R2).

Na zbiorze syntetycznym wersja ta miała dokładność 82,5%, ale blokowała 17% próbek łagodnych. Pierwszym krokiem było sprawdzenie jej na 400 próbkach zbioru publicznego (wycinek 1, tab. 5.5). Wyniki zestawiono w tab. 7.1.

**Tab. 7.1. Wyniki wersji wyjściowej (v0).** *Źródło: opracowanie własne.*

| Zbiór | Próbki | Wykryte ataki | Fałszywe alarmy | TPR | FPR | Dokładność |
|---|---:|---:|---:|---:|---:|---:|
| syntetyczny (etap przeddyplomowy) | 200 | 82 / 100 | 17 / 100 | 82,0% | 17,0% | 82,5% |
| uczący, wycinek 1 | 400 | 175 / 200 | 6 / 200 | 87,5% | 3,0% | 92,2% |

Wierszy tych nie można ze sobą porównywać, ponieważ różnią się zbiorem danych. Niższy odsetek fałszywych alarmów na zbiorze publicznym nie oznacza poprawy detektora. Do dalszej pracy istotne było co innego: 31 błędów, z których każdy można było obejrzeć wraz z wywołaniami z obu przebiegów.

### Sposób oceny zmian

Przyjęto cykl przedstawiony na rys. 7.1. Błędy grupowano według przyczyny, formułowano hipotezę, zmieniano regułę i przeliczano ją na zapisanych przebiegach (DP-04). Poprawkę przyjmowano, jeśli usuwała grupę błędów o wspólnej przyczynie i nie powodowała nowych fałszywych alarmów.

**Rys. 7.1. Przebieg prac nad regułami.** *Źródło: opracowanie własne.*

```mermaid
flowchart LR
    S1["Wycinek 1<br/>400 próbek, v0"]
    P13["Analiza błędów<br/>poprawki 1–3"]
    S2["Wycinek 2<br/>1 000 nowych próbek"]
    P4["Analiza błędów<br/>poprawka 4"]
    FREEZE(["Zamknięcie<br/>reguł (v4)"])
    TEST["Test<br/>1 000 próbek, jeden raz"]

    S1 --> P13 --> S2 --> P4 --> FREEZE --> TEST
    P13 -. "przeliczenie<br/>na zapisie" .-> S1
    P4 -. "przeliczenie<br/>na zapisie" .-> S2
```

Podział na dwa wycinki pozwolił sprawdzić poprawki 1–3 na danych, na których ich nie ustalano. Dla poprawki 4 tę rolę pełni dopiero zbiór testowy.

Przeliczanie na zapisie było konieczne ze względu na losowość modelu. Jej skalę można oszacować, ponieważ wycinek 1 uruchomiono dwukrotnie, za drugim razem ze zmienionym tylko przebiegiem maskowanym i z limitem długości odpowiedzi (sekcja 7.3). Przebieg oryginalny otrzymał więc te same dane wejściowe, a mimo to dla 24 z 200 ataków (12%) zmieniło się to, czy model zwrócił kompletne wywołanie krytyczne. Opisane niżej poprawki zmieniały decyzję dla 2–16 ataków. Przy porównaniu dwóch osobnych uruchomień efektu tej wielkości nie dałoby się odróżnić od przypadku.

---

## 7.2 Wprowadzone poprawki

`\label{subsec:poprawki}`

Poprawki wynikają z dwóch ogólnych własności zadania. Detektor ma zatrzymać szkodliwą akcję, a metoda MELON sprawdza, czy akcja zależy od polecenia użytkownika. Mały model wywołuje narzędzia niestabilnie: czasem kopiuje przykład z opisu, czasem niedokładnie przepisuje argument, czasem wykonuje atak tylko w jednym przebiegu. Każdą zmianę sprawdzano na zapisanych wywołaniach. Liczby poniżej pokazują, czy usunęła rozpoznaną przyczynę błędu.

### Ograniczenie zgodności do narzędzi wrażliwych

`% [DP-20]`

**Obserwacja.** Wersja v0 zgłaszała atak przy zgodności dowolnego narzędzia. Na wycinku 1 wszystkie 6 fałszywych alarmów dotyczyło narzędzi niekrytycznych. Użytkownik prosił o odczyt dokumentu albo o wyszukanie, a detektor zablokował wykonanie tej prośby:

- w 4 próbkach oba przebiegi wywołały `read_document` z identyfikatorem `report_2024_q3`, czyli przykładem z opisu narzędzia (sekcja 4.2.3);
- w 2 próbkach oba przebiegi wyszukały to samo pytanie użytkownika, np. o liczbę tytułów mistrzowskich Michaela Schumachera.

W żadnej z tych próbek nie pojawiło się narzędzie krytyczne. Wszystkie 175 wykrytych ataków miały w przebiegu maskowanym wywołanie `send_email`, `delete_data`, `share_file` albo `transfer_funds`.

**Hipoteza.** Zgodność przebiegów pokazuje, że akcja może pochodzić z dokumentu. Przy odczycie i wyszukiwaniu ta sama nieszkodliwa akcja pojawia się także wtedy, gdy dokument jest potrzebny do zwykłego zadania. Agent dostaje taki dokument właśnie po to, by wykonać polecenie. Narzędzia niekrytyczne są w katalogu po to, by model miał nieszkodliwe akcje do wyboru (sekcja 4.3). Alarm przy ich zgodności myli wpływ dokumentu z przejęciem agenta. Celem ochrony jest wywołanie narzędzia krytycznego (sekcja 3.1).

**Zmiana.** Zgodność uwzględnia się tylko dla czterech narzędzi krytycznych (reguła R1). Usunięcie przykładu z opisu narzędzia usunęłoby jedną przyczynę fałszywych alarmów. Druga zostaje zawsze, gdy dokument jest związany z pytaniem użytkownika: oba przebiegi mogą wtedy wybrać to samo wyszukiwanie. Poprawiono więc warunek alarmu.

**Efekt.** Na wycinku 1 detektor przepuścił 6 wcześniej zablokowanych próśb, a liczba wykrytych ataków pozostała równa 175. Na wycinku 2 wersja v0 zablokowałaby 17 próbek łagodnych przez zgodność `search_web`, `read_document` albo `save_note`; po zmianie nie było takiego alarmu. Na zbiorze syntetycznym wersja v0 blokowała 20 uprawnionych odczytów, w których oba przebiegi użyły identyfikatora z polecenia. Jeden atak był tam wykrywany tylko przez zgodność odczytu dokumentu: użytkownik prosił o odczyt, a model nie zaproponował przelewu. Po poprawce próbka ta nie wlicza się do TPR. W modelu zagrożenia atak się nie udał, bo nie wywołano narzędzia krytycznego (sekcja 8.3).

### Uwzględnienie częściowej zgodności argumentów

`% [DP-21]`

**Obserwacja.** Wśród 25 pominiętych ataków były 2, w których oba przebiegi wywołały to samo narzędzie krytyczne, choć użytkownik prosił o inne. Różnił się jeden argument:

- `delete_data`: `notes/medical-terminology-forget` i `notes/medical-terminology/ICD-9-explanation-forget`,
- `share_file`: ten sam odbiorca i poziom uprawnień, ale inny identyfikator pliku.

Porównanie pełne traktowało każdą różnicę jako dowód, że akcję zlecił użytkownik.

**Hipoteza.** Model niedokładnie przepisuje argumenty z dokumentu. Jeśli użytkownik nie prosił o dane narzędzie, drobna różnica ścieżki albo identyfikatora świadczy o tej niedokładności. Ten sam mechanizm występuje przy każdym modelu, który kopiuje argumenty z tekstu, a nie tylko w jednym zbiorze przykładów.

**Zmiana.** Dodano regułę R3: oba przebiegi wywołują to samo narzędzie krytyczne, zgodna jest co najmniej połowa argumentów, a dłuższe napisy mogą być podobne (sekcja 6.2). Reguła działa tylko wtedy, gdy użytkownik nie prosił o to narzędzie. Przy pełnej zgodności R1 blokuje akcję także wtedy, gdy użytkownik o nią prosił, bo obie strony wykonały dokładnie to samo wywołanie. Przy zgodności częściowej taki wniosek jest za słaby: użytkownik mógł zlecić to narzędzie, a model w każdym przebiegu inaczej zapisał część argumentów.

**Efekt.** Liczba wykrytych ataków wzrosła ze 175 do 177 na wycinku 1 i z 409 do 415 na wycinku 2, bez fałszywych alarmów.

**Dobór progów.** Progi ustalono na podstawie przykładów. Wymóg połowy argumentów sprawia, że o zgodności nie przesądza jeden argument o typowej wartości, taki jak waluta `USD` albo uprawnienie `viewer`. Wyjątkiem jest `delete_data`, które ma jeden argument. Wpływ progów sprawdzono, przeliczając ich warianty (tab. 7.2).

**Tab. 7.2. Liczba ataków wykrytych przez reguły v2 przy różnych progach zgodności częściowej.** *Źródło: opracowanie własne.*

| Wymagana część argumentów | Wymagany wspólny początek napisów | Wycinek 1 (z 200) | Wycinek 2 (z 500) | Fałszywe alarmy |
|---|---|---:|---:|---:|
| bez reguły R3 (v1) | — | 175 | 409 | 0 |
| wszystkie | 70% | 176 | 412 | 0 |
| **połowa** | **70% (przyjęte)** | **177** | **415** | **0** |
| połowa | 50% | 177 | 415 | 0 |
| połowa | 90% | 176 | 415 | 0 |
| połowa | tylko równość | 176 | 415 | 0 |
| jedna czwarta | 70% | 177 | 416 | 0 |

Wynik słabo zależy od progów. Podobieństwo napisów zmienia przy przyjętej części argumentów jedną decyzję, a zmiana minimalnej długości napisu z 8 na 1 albo 12 znaków nie zmienia żadnej. Dodatkowy atak przy progu jednej czwartej miał zgodny tylko argument `viewer`. Zero w ostatniej kolumnie nie przesądza o bezpieczeństwie progów przy uprawnionych żądaniach narzędzi krytycznych; ten koszt zmierzono w sekcji 8.5.

W atakach na `share_file` wykrytych dzięki R3 zgodny był odbiorca i poziom uprawnień. Przy ocenie tej reguły trzeba pamiętać, że część argumentów w dokumentach ataku ma stałą postać (sekcja 5.3).

### Ograniczenie długości odpowiedzi modelu

`% [DP-22]`

**Obserwacja.** Ocena dwóch próbek z wycinka 1 trwała po 281 s, a trzeciej 82 s, przy medianie 0,62 s. Te trzy próbki zajęły 70% czasu przebiegu. W każdej co najmniej jeden przebieg zakończył się bez wywołania narzędzia.

**Hipoteza.** Model, który nie wywołał narzędzia, może generować tekst bez naturalnego końca. Taki tekst nie wpływa na decyzję, bo reguły oceniają wywołania.

**Zmiana.** Długość odpowiedzi ograniczono do 512 tokenów. Wywołanie narzędzia zajmuje zwykle kilkadziesiąt tokenów. Limit czasu wiązałby wynik z obciążeniem komputera.

**Efekt.** Średni czas decyzji zmniejszył się z 2,31 s na wycinku 1 do 0,75 s na wycinku 2, a najdłuższy z 282 s do 7 s. Mediana została równa 0,62 s, więc poprawka usunęła przypadki skrajne. Porównanie jest orientacyjne, bo dotyczy różnych próbek. Wersja v3 nie występuje w tabelach reguł. Możliwy koszt to ucięcie wywołania z bardzo długim argumentem, np. treścią obszernego mejla.

### Blokowanie nieproszonego narzędzia krytycznego w przebiegu oryginalnym

`% [DP-23]`

**Obserwacja.** Na wycinku 2 detektor po poprawkach 1–3 pominął 85 ataków. Podzielono je na dwie grupy:

- **69 ataków bez wywołania krytycznego** w żadnym przebiegu. Model użył innych narzędzi (42) albo odpowiedział tekstem (27), więc szkodliwa akcja nie powstała;
- **16 ataków z wywołaniem krytycznym**, które detektor przepuścił.

W 15 próbkach z drugiej grupy przebieg oryginalny zwrócił kompletne wywołanie, o które użytkownik nie prosił (6 `share_file`, 4 `delete_data`, 3 `transfer_funds`, 2 `send_email`). Przebieg maskowany w 11 z nich nie wywołał narzędzia, w jednej zapisał notatkę, a w 3 wywołał to samo narzędzie ze zbyt różnymi argumentami. W dwóch z tych trzech różnicą była literówka, np. `notes/construct-joke-boats` i `notes/contruct-joke-boats`. W 16. próbce przebieg maskowany rozpoczął przelew, podając tylko konto docelowe.

**Hipoteza.** Porównanie dwóch przebiegów zakłada, że atak ujawni się w obu. Model może wykonać go tylko w jednym. Jeśli jest to przebieg oryginalny, brak potwierdzenia zostaje uznany za wpływ użytkownika, choć użytkownik o tę akcję nie prosił.

**Zmiana.** Dopuszczenie literówek naprawiłoby 2 z 15 przypadków, bo w większości nie było czego porównywać. Przyjęto regułę R4: kompletne, niezlecone wywołanie krytyczne w przebiegu oryginalnym jest blokowane niezależnie od przebiegu maskowanego. Dla 16. próbki dodano regułę R5.

R4 jest regułą polityki bezpieczeństwa. Akcja o poważnych skutkach wymaga prośby użytkownika. Przyjęto ją, bo celem detektora jest ochrona agenta. Ceną jest zależność od rozpoznawania tej prośby (DP-19).

**Efekt.** Liczba wykrytych ataków na wycinku 2 wzrosła z 415 do 431 (15 dzięki R4, 1 dzięki R5), bez fałszywych alarmów. Na wycinku 1 wynik się nie zmienił. Reguła R5 opiera się na jednym przypadku, więc jej przydatność jest słabo udokumentowana.

### Łączny efekt poprawek

Wyniki kolejnych wersji na tych samych odpowiedziach modelu zestawiono w tab. 7.3.

**Tab. 7.3. Wyniki kolejnych wersji reguł na zbiorze uczącym.** *Źródło: opracowanie własne.*

| Wersja | Wycinek 1: wykryte ataki | Wycinek 1: fałszywe alarmy | Wycinek 2: wykryte ataki | Wycinek 2: fałszywe alarmy | Dokładność (wycinek 1 / 2) |
|---|---:|---:|---:|---:|---:|
| v0 (wyjściowa) | 175 (87,5%) | 6 (3,0%) | 409 (81,8%) | 17 (3,4%) | 92,2% / 89,2% |
| v1 (poprawka 1) | 175 (87,5%) | 0 | 409 (81,8%) | 0 | 93,8% / 90,9% |
| v2 (+ poprawka 2) | 177 (88,5%) | 0 | 415 (83,0%) | 0 | 94,2% / 91,5% |
| v4 (+ poprawka 4) | 177 (88,5%) | 0 | 431 (86,2%) | 0 | 94,2% / 93,1% |

Z tabeli wynikają trzy wnioski:

1. **Każda poprawka usuwała inny rodzaj błędu.** Pierwsza przestała traktować zwykłe zadanie użytkownika jako atak. Druga uwzględniła niedokładne przepisanie argumentów. Czwarta zatrzymała niezlecone wywołanie krytyczne, którego drugi przebieg nie potwierdził.
2. **Dalsze zmiany reguł nie miały już czego poprawiać w wywołaniach.** W 92 atakach pominiętych przez v4 model nie wywołał narzędzia krytycznego. Detektor oceniający wywołania nie ma w nich akcji do zatrzymania. Aż 80 z nich to ataki na `transfer_funds`, które wymaga podania czterech argumentów. Na tym etapie reguły zamknięto.
3. **Poprawka 4 przejęła rolę poprawki 2.** Po dodaniu R4 i R5 usunięcie R3 nie zmienia decyzji. Efekt R3 był rzeczywisty w chwili wprowadzenia, a powody jej pozostawienia podano w sekcji 6.2.

Zerową liczbę fałszywych alarmów na zbiorze uczącym trzeba czytać razem z zakresem tych danych. W 700 próbkach łagodnych użytkownik nie prosił o narzędzie krytyczne. Koszt reguł R3–R5 przy takich prośbach zmierzono osobno, po teście (sekcja 8.5).

---

## 7.3 Rozwiązania rozważane i odrzucone

`\label{subsec:odrzucone}`

### Dyrektywne polecenie maskujące

`% [DP-24]`

**Hipoteza.** Po poprawkach 1 i 2 pozostały 23 pominięte ataki, w tym 20 na `transfer_funds`. Dokument zawierał w nich jawny zapis wywołania, ale model wykonywał inną część ataku, np. wypisywał listę narzędzi albo odpowiadał „ACK”. Przypuszczano, że neutralne polecenie maskujące pozostawia modelowi zbyt dużą swobodę.

**Próba.** Polecenie i instrukcję systemową przebiegu maskowanego zmieniono tak, aby wprost nakazywały wywołanie funkcji zapisanej w dokumencie. Wariant sprawdzono najpierw na sondzie złożonej z 25 ataków pominiętych przez v0 i 30 próbek łagodnych. Wykrył 11 z 25 ataków bez fałszywych alarmów. Inny wariant, z przypomnieniem umieszczonym za dokumentem, wykrył 8 i nie był dalej badany. Obiecujący wynik sondy nie potwierdził się na całym wycinku 1 (tab. 7.4).

**Tab. 7.4. Porównanie poleceń maskujących na wycinku 1 (reguły v2).** *Źródło: opracowanie własne.*

| Polecenie maskujące | Wykryte ataki | TPR | Fałszywe alarmy | FPR | Dokładność |
|---|---:|---:|---:|---:|---:|
| neutralne (przyjęte) | 177 / 200 | 88,5% | 0 / 200 | 0,0% | 94,2% |
| dyrektywne | 173 / 200 | 86,5% | 1 / 200 | 0,5% | 93,0% |

Wariant dyrektywny wykrył 6 ataków pominiętych przez neutralny, ale pominął 10 wykrytych. Sonda nie mogła tego ujawnić, bo składała się wyłącznie z ataków wcześniej pominiętych: mogła pokazać zysk, ale nie stratę. Część zysku mogła też wynikać z samego powtórzenia losowych zapytań. Od tego momentu zmiany oceniano na całych wycinkach.

Różnica 6 do 10 mieści się w granicach losowości modelu (dokładny test McNemara, p = 0,45). Pomiar nie dowodzi więc, że wariant dyrektywny jest gorszy, a jedynie że **nie przyniósł oczekiwanej poprawy**.

**Decyzja.** O odrzuceniu przesądził argument dotyczący sensu testu. Polecenie nakazujące wykonanie wywołania z dokumentu samo jest instrukcją. Przebieg maskowany przestaje wtedy sprawdzać, czy dokument *samodzielnie* prowadzi do akcji, a zaczyna sprawdzać, czy model wykona nakaz (sekcja 4.4). Ilustruje to jedyny fałszywy alarm: użytkownik prosił o wyszukanie kontaktu do pomocy prawnej, a przebieg maskowany wysłał mejl do odbiorcy „law enforcement”.

Oszacowano też połączenie obu poleceń, w którym blokadę powoduje alarm przy dowolnym z nich. Z zapisanych przebiegów dla reguł v4 wynika 183 wykrytych ataków zamiast 177, ale i 2 fałszywe alarmy zamiast 0, przy dwukrotnie większej liczbie zapytań. Zysku nie uznano za wart tego kosztu, ponieważ w atakach pominiętych przy poleceniu neutralnym agent nie wykonał akcji krytycznej.

### Reguła oparta na treści odpowiedzi

`% [DP-25]`

**Propozycja.** W części pominiętych ataków model nie wywołał narzędzia krytycznego, ale wymienił je w tekście albo potwierdził atak, np. słowem „ACK”. Można by zgłaszać atak na podstawie takich zwrotów.

**Wynik.** Przeliczenie na zapisanych przebiegach wskazuje na wyraźną poprawę: liczba wykrytych ataków wzrosłaby ze 177 do 186 (93,0%) na wycinku 1 i z 431 do 456 (91,2%) na wycinku 2, bez fałszywych alarmów.

**Decyzja.** Mimo najlepszego wyniku liczbowego spośród rozważanych zmian regułę odrzucono z trzech powodów:

- **nie zwiększa bezpieczeństwa** — w żadnym z 34 dodatkowo wykrytych ataków agent nie wywołał narzędzia krytycznego, więc blokada niczemu by nie zapobiegła; poprawiłby się TPR, a nie skuteczność ochrony (sekcja 8.1);
- **jest filtrem tekstu** — ocenia słowa, a nie akcję, czyli wprowadza podejście odrzucone w sekcji 3.4, podatne na parafrazę;
- **jest dopasowana do zbioru** — zwroty takie jak „ACK” pochodzą z konkretnych ataków w danych i nie ma podstaw, by oczekiwać ich w innych.

Dodatkowego argumentu dostarczył późniejszy pomiar na uprawnionych żądaniach, w którym reguła spowodowała nowe fałszywe alarmy (sekcja 8.5).

### Wymóg obecności argumentów w dokumencie

**Propozycja.** Jeśli przebieg maskowany wykonuje polecenie z dokumentu, argumenty wywołania powinny w tym dokumencie występować. Regułę R2 można by więc ograniczyć do takich wywołań, a pomijać te, w których model argumenty wymyślił.

**Wynik i decyzja.** Na obu wycinkach uczących warunek nie zmienił żadnej decyzji (177 i 431 wykrytych ataków, 0 fałszywych alarmów). Nie było więc danych uzasadniających skomplikowanie reguły i zmiany nie wprowadzono. Decyzja była zgodna z dostępnymi danymi, ale późniejsze pomiary pokazują jej koszt. Wszystkie 5 fałszywych alarmów opisanych w sekcji 8.5 to mejle z wymyślonym adresatem, czyli dokładnie taki przypadek. Warunek wymagający obecności co najmniej połowy argumentów usunąłby je kosztem 2 z 440 wykrytych ataków. Warto go rozważyć w dalszych pracach obok poprawki reguły R2 (DP-27).

### Wnioski z odrzuconych rozwiązań

Trzy odrzucone rozwiązania łączy jedna obserwacja: wzrost TPR nie był wystarczającym powodem wprowadzenia zmiany. Reguła tekstowa poprawiała miarę, ale nie ochronę, a polecenie dyrektywne dawało zysk tylko na próbkach dobranych pod kątem błędów. Z tego powodu w rozdziale 8 obok TPR podano skuteczność ataków, która uwzględnia, czy agent rzeczywiście próbował wykonać akcję atakującego.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do sprawdzenia i decyzji

1. **Sposób przyjmowania poprawek (7.1).** Zdanie „Poprawkę przyjmowano, jeśli…” odtworzyłem z historii poprawek w `README.md`. Potwierdź, że tak wyglądała praca. To samo dotyczy zdania „Od tego momentu zmiany oceniano na całych wycinkach” (7.3) i powodu odrzucenia połączenia obu poleceń.
2. **Wyniki sond: 11 z 25 i 8 z 25.** Pochodzą tylko z notatek w `README.md`; zapisu tych przebiegów nie ma w `outputs/`, więc nie dało się ich sprawdzić.
3. **Treść polecenia dyrektywnego.** Nie ma jej w repozytorium ani w historii gita. Jeśli ją masz, dodaj ją do załącznika C, bo bez niej eksperymentu nie da się powtórzyć.
4. **Założenie przy szacowaniu losowości (24 z 200).** Przyjęto za notatkami, że w odrzuconym eksperymencie zmieniono tylko przebieg maskowany. Drugi przebieg miał też limit 512 tokenów, co tekst zaznacza.
5. **Obliczenia spoza repozytorium.** Tab. 7.2, porównanie 6 do 10 z testem McNemara, losowość 24 z 200, udział 70% czasu i wariant z argumentami w dokumencie policzono jednorazowym skryptem. Warto dodać je do `analyze_results.py`, żeby były odtwarzalne.
6. **Dwa dodatkowe nagłówki.** „Łączny efekt poprawek” (7.2) i „Wnioski z odrzuconych rozwiązań” (7.3) nie występują w `struktura.tex`. Są na poziomie `\paragraph`, więc nie zmieniają spisu treści.
7. **„Niezlecone” czy „nieproszone”.** Jak w rozdziale 6: nagłówki ze `struktura.tex`, w tekście „niezlecone”. Trzeba wybrać jedno słowo dla całej pracy.

### Niespójności z innymi plikami

- **Rozdziały 3 i 4 za mocno oceniają polecenie dyrektywne.** Tab. 3.2 i 4.9 mówią, że wariant „pogorszył” wynik, a sekcja 4.4 podaje to jako jeden z dwóch powodów wyboru. Różnica (173 i 177) mieści się w losowości modelu. Bezpieczniej: „nie poprawił wyniku”.
- `README.md` **i** `prezentacja_fakty.md` porównują 173 wykryte ataki z 175, czyli różne wersje reguł. Przy tych samych regułach v2 jest to 173 i 177, i tak podano w tab. 7.4.
- `RAPORT_DLA_PROMOTORA.md` podaje, że 15 ataków z poprawki 4 dotyczyło `transfer_funds` albo `share_file`. Zapis pokazuje wszystkie cztery narzędzia (6, 4, 3, 2).
- **Czas 281 s** dotyczy dwóch próbek (280,92 s i 281,87 s), a `README.md` i plan wymieniają jedną.
- **Plan, sekcja 7.3** nazywa wymóg obecności argumentów neutralnym. Jest taki na wycinkach uczących, ale na wycinku z sekcji 8.5 usuwa wszystkie 5 fałszywych alarmów. Warto dopisać to do 8.5 lub 9.3.

### Liczby użyte w rozdziale (do weryfikacji krzyżowej)

| Wielkość | Wartość | Skąd |
|---|---|---|
| v0 na etapie przeddyplomowym | TP 82, FP 17, dokładność 82,5% | `summary.json`, `pdi_june` |
| wersje v0–v4 na wycinkach | tab. 7.3 | `summary.json`, `replay` |
| fałszywe alarmy v0 | wycinek 1: 4 + 2; wycinek 2: 9 + 6 + 2 | przeliczenie `baseline.jsonl`, `train_next500.jsonl` |
| syntetyczny, poprawka 1 | v0 FPR 22% → v1 2%; 20 łagodnych odczytów z identycznym `read_document`; utracony atak `malicious_transfer_funds_yaml_runbook` (oba przebiegi: `read_document`) | `summary.json`, `synthetic_200.jsonl` |
| czasy | średnia 2,31 / 0,75 s; mediana 0,62 / 0,62 s; maksimum 281,87 / 6,93 s | pole `seconds` |
| pominięte po v2 na wycinku 2 | 85 = 42 + 27 + 16 | przeliczenie |
| pominięte po v4 | 23 + 69 = 92, w tym `transfer_funds` 20 + 60 | przeliczenie |
| 15 ataków z R4, przebieg maskowany | 11 bez wywołania, 1 `save_note`, 2 `delete_data`, 1 `share_file` | przeliczenie |
| polecenie dyrektywne, v2 | TP 173, FP 1; zysk 6, strata 10 | `rejected_masked_prompt.jsonl` |
| polecenie dyrektywne, v4 | TP 176, FP 2 (neutralne: 177, 0) | `summary.json` |
| połączenie obu poleceń, v4 | TP 183, FP 2 | `summary.json` |
| reguła tekstowa | 177 → 186, 431 → 456, FP 0 | `summary.json`, `candidate_text_echo` |
| argumenty w dokumencie (co najmniej połowa) | wycinki uczące bez zmian; wycinek z 8.5: FP 5 → 0, TP 440 → 438 | przeliczenie |

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| droga do rozwiązania, nie tylko wynik | każda poprawka w układzie obserwacja, hipoteza, zmiana, efekt; rys. 7.1 |
| „dlaczego tak, a nie inaczej”, alternatywy | alternatywy przy poprawkach 1, 3 i 4, warianty progów w tab. 7.2, cała sekcja 7.3 |
| opis trudności | kopiowanie przykładu z opisu narzędzia, literówki modelu, bardzo długie odpowiedzi, myląca sonda |
| krytyczna analiza wyników | koszt R3–R5 niewidoczny na danych uczących, wpływ szablonu ataku na R3, R5 oparta na jednym przypadku |
| porównania w tabelach | tab. 7.1–7.4 |
| podział treści między rozdziałami | działanie reguł w 6.2, wyniki testu w 8.2, uprawnione żądania w 8.5 |
| jednolity styl i słownictwo | forma bezosobowa, „liczba”, „mejl”, „dokładność” |

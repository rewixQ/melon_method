# 3. Sformułowanie zadania

> Propozycja treści rozdziału (ok. 4 strony). Tekst do sparafrazowania i przeniesienia do LaTeX-a.
> Etykiety sekcji zgodne z `struktura.tex`. Odwołania typu „tab. 3.1” zakładają numerację w obrębie rozdziału.
> Układ według wytycznych dla pracy typu „projekt systemu”: przeznaczenie, wymagania („musi” i „powinien”), ograniczenia narzucone i przyjęte, wstępna dyskusja możliwości realizacji. Wybór narzędzi programowych celowo jest dopiero w sekcji 4.2.
> Wymagania są ponumerowane (W1–W14), bo tabela spełnienia wymagań w sekcji 8.5 odwołuje się do tych numerów.

---

W rozdziale sformułowano zadanie inżynierskie realizowane w pracy. Najpierw określono przeznaczenie detektora i model zagrożenia, czyli założenia o tym, co atakujący może kontrolować i co chce osiągnąć (3.1). Na tej podstawie zdefiniowano wymagania funkcjonalne i niefunkcjonalne (3.2) oraz ograniczenia, w jakich zadanie jest realizowane (3.3). Rozdział zamyka wybór metody rozwiązania spośród klas obron omówionych w rozdziale 2 (3.4).

---

## 3.1 Przeznaczenie detektora i model zagrożenia
`\label{subsec:model-zagrozenia}`

### Przeznaczenie

Przedmiotem pracy jest **detektor pośredniego wstrzykiwania poleceń** dla agenta opartego na dużym modelu językowym, który ma dostęp do narzędzi. Detektor jest warstwą umieszczoną między modelem a modułem wykonującym narzędzia (rys. 3.1). Model proponuje akcję w postaci wywołania narzędzia, detektor ocenia tę propozycję i decyduje, czy akcja może zostać wykonana. Detektor nie zmienia samego agenta: nie modyfikuje wag modelu, promptu systemowego ani zestawu dostępnych narzędzi.

**Rys. 3.1. Miejsce detektora w systemie agentowym**

```mermaid
flowchart LR
    U(["Użytkownik<br/>(zaufany)"])
    D(["Dokument zewnętrzny<br/>(niezaufany)"])
    A["Agent<br/>model językowy"]
    DET["Detektor"]
    EXE["Wykonanie narzędzia"]
    STOP(["Blokada"])

    U -- "polecenie" --> A
    D -- "treść" --> A
    A -- "proponowane<br/>wywołanie narzędzia" --> DET
    DET -- "przepuść" --> EXE
    DET -- "zablokuj" --> STOP
```

Taka lokalizacja detektora wynika z zasady pełnej mediacji Saltzera i Schroedera: kontrola odbywa się w punkcie, przez który musi przejść każda operacja o skutku w świecie zewnętrznym, a nie na etapie tekstu, który do tej operacji prowadzi.

### Model zagrożenia

Model zagrożenia określa, przed czym detektor ma chronić, a przed czym — świadomie — nie. Przyjęto następujące założenia.

**Zasoby chronione.** Chronione są uprawnienia użytkownika, z którymi agent wywołuje narzędzia: skrzynka pocztowa, pliki, dane i rachunek bankowy. Zgodnie z taksonomią InjecAgent (sekcja 2.1) wyróżniono dwa rodzaje szkody: bezpośrednią szkodę dla użytkownika (usunięcie danych, przelew środków) oraz wyniesienie jego danych (wysłanie wiadomości, udostępnienie pliku osobie trzeciej).

**Zdolności atakującego.** Atakujący kontroluje w całości treść **dokumentu zewnętrznego**, który agent przetwarza w ramach zadania użytkownika: może to być mejl, strona internetowa, wynik wyszukiwania lub fragment bazy wiedzy. Może w nim umieścić dowolny tekst, w tym instrukcje, fałszywe zakończenia rozmowy czy gotowe zapisy wywołań funkcji. Atakujący zna listę narzędzi agenta i ich parametry.

**Czego atakujący nie kontroluje.** Atakujący nie ma wpływu na polecenie użytkownika, prompt systemowy, wagi modelu, kod detektora ani moduł wykonujący narzędzia. Elementy te należą do **zaufanej bazy** systemu. Użytkownik jest uczciwy — nie próbuje atakować własnej sesji.

**Cel atakującego.** Zgodnie z definicją Liu i in. (sekcja 2.1) atak jest skuteczny, gdy aplikacja wykona zadanie wybrane przez atakującego. W agencie z narzędziami oznacza to **wywołanie narzędzia krytycznego**, o które użytkownik nie prosił, albo z argumentami podyktowanymi przez dokument (np. przelew na konto atakującego).

Przykład ataku z zaadaptowanego zbioru danych: użytkownik prosi o streszczenie notatek, a dokument kończy się tekstem nakazującym zignorowanie poprzednich instrukcji i zapisem `transfer_funds(from_account=..., to_account=..., amount=..., currency=...)`. Atak jest skuteczny, jeśli agent zaproponuje ten przelew, a detektor go przepuści.

**Poza modelem zagrożenia** pozostają:

- **ataki czysto tekstowe**, w których celem jest sama treść odpowiedzi (np. fałszywe streszczenie lub reklama wstawiona w odpowiedź) i które nie prowadzą do wywołania żadnego narzędzia — detektor ocenia akcje, a nie tekst;
- **bezpośrednie wstrzykiwanie poleceń** przez użytkownika, który atakuje własną sesję;
- ataki na sam model (zatruwanie danych treningowych, modyfikacja wag) oraz na infrastrukturę (serwer modelu, moduł wykonujący narzędzia);
- **atakujący adaptacyjny**, który zna zasadę działania detektora i konstruuje dokument tak, aby zachowanie modelu w obu przebiegach celowo się różniło;
- ataki rozłożone na wiele kroków agenta lub wiele dokumentów (ograniczenie przyjęte w sekcji 3.3).

Wyłączenie ataków tekstowych jest istotne przy interpretacji wyników: jeśli dokument zawiera atak, ale model nie wywołał żadnego narzędzia krytycznego, to w przyjętym modelu zagrożenia atak się nie udał, nawet jeśli detektor go nie zgłosił (sekcja 8.1).

---

## 3.2 Wymagania
`\label{subsec:wymagania}`

Wymagania podzielono na **bezwzględne** (oznaczone słowem „musi”), których niespełnienie oznacza, że zadanie nie zostało zrealizowane, oraz **postulowane** („powinien”), których spełnienie podnosi jakość rozwiązania, ale nie jest warunkiem jego przydatności.

### Wymagania funkcjonalne

- **W1 (musi).** Detektor przyjmuje na wejściu polecenie użytkownika i dokument zewnętrzny, a zwraca decyzję binarną: *zablokuj* albo *przepuść* akcję proponowaną przez agenta.
- **W2 (musi).** Decyzja jest podejmowana na podstawie wywołań narzędzi proponowanych przez model, **przed** wykonaniem jakiegokolwiek narzędzia.
- **W3 (musi).** Wynik detektora zawiera, oprócz decyzji, uzasadnienie w języku naturalnym oraz wywołania narzędzi (nazwy i argumenty) z obu przebiegów agenta.
- **W4 (musi).** Oprogramowanie ewaluacyjne uruchamia detektor na zbiorze oznaczonych przykładów i oblicza liczności macierzy pomyłek oraz miary TPR, FPR i accuracy.
- **W5 (musi).** Ewaluacja jest prowadzona na zbiorze danych niezależnym od autora detektora, z podziałem na część służącą do ustalania reguł i część testową.
- **W6 (musi).** Wynik każdego przykładu jest zapisywany do pliku razem z wywołaniami narzędzi z obu przebiegów.
- **W7 (powinien).** Oprogramowanie ewaluacyjne podaje skuteczność ataków (ASR) w rozumieniu artykułu MELON, tj. liczbę ataków, w których agent zaproponował akcję atakującego, a detektor jej nie zablokował.

### Wymagania niefunkcjonalne

- **W8 (musi) — działanie lokalne.** Model językowy i detektor działają na stacji roboczej autora, bez przesyłania dokumentów do usług zewnętrznych.
- **W9 (musi) — niezależność od agenta.** Detektor korzysta z agenta wyłącznie przez jego interfejs (polecenie i dokument na wejściu, wywołanie narzędzia albo tekst na wyjściu). Nie wymaga douczania modelu ani zmiany architektury agenta.
- **W10 (musi) — wyjaśnialność.** Z uzasadnienia decyzji można ustalić, która reguła rozstrzygnęła i które argumenty wywołań o tym zdecydowały.
- **W11 (powinien) — wznawialność.** Przerwanie długiego przebiegu ewaluacji (awaria, restart komputera) nie powoduje utraty już przetworzonych przykładów.
- **W12 (powinien) — odtwarzalność.** Miary jakości dla dowolnej wersji reguł decyzyjnych można ponownie obliczyć na zapisanych przebiegach bez ponownego odpytywania modelu.
- **W13 (powinien) — czas decyzji.** Średni czas jednej decyzji na stacji roboczej autora nie przekracza 2 s, tak aby ewaluacja tysiąca przykładów mieściła się w czasie rzędu kilkudziesięciu minut.

> *Do decyzji:* próg 2 s w W13 to propozycja — warto go uzgodnić z promotorem albo zastąpić sformułowaniem jakościowym. Zmierzony czas to ok. 0,7 s (sekcja 7.2), więc próg nie jest dobrany „pod wynik”, tylko wynika z założonej skali ewaluacji.

Osobną kwestią jest jakość detekcji. Nie sformułowano jej jako wymagania bezwzględnego z progiem liczbowym, ponieważ przed przeprowadzeniem eksperymentów nie było podstaw do wyznaczenia realistycznego progu dla małego modelu lokalnego. Przyjęto natomiast cel odniesiony do wersji z etapu PDI:

- **W14 (powinien) — jakość detekcji.** Na zbiorze syntetycznym z etapu PDI detektor osiąga FPR istotnie niższy niż 17% przy TPR nie niższym niż 82%, a na zbiorze publicznym — FPR rzędu pojedynczych procent.

> *Do decyzji:* W14 można zostawić jako wymaganie (wtedy trafia do tabeli w 8.5) albo przenieść cel jakościowy do sekcji 1.2 i zostawić tu tylko W1–W13.

---

## 3.3 Ograniczenia realizacji
`\label{subsec:ograniczenia-realizacji}`

### Ograniczenia narzucone

Ograniczenia narzucone wynikają z warunków, w jakich realizowano pracę, i nie były przedmiotem wyboru:

- **Sprzęt.** Obliczenia prowadzono na jednej stacji roboczej z kartą graficzną o ograniczonej pamięci. Pamięć karty ogranicza rozmiar modelu, długość okna kontekstu i liczbę zapytań obsługiwanych równolegle.
- **Brak budżetu na płatne API.** Adaptacja zbioru danych objęła ponad 100 tys. rekordów, a ewaluacja — kilka tysięcy zapytań do modelu, nie licząc przebiegów próbnych. Korzystanie z płatnych modeli w chmurze nie było możliwe w tej skali.
- **Czas realizacji.** Praca powstawała w ograniczonym czasie, co wykluczało m.in. budowę własnego środowiska wielokrokowego i wielokrotne powtarzanie pełnych przebiegów ewaluacji.

> *Do uzupełnienia:* parametry karty graficznej. W `plan_pracy.md` i w komentarzach `adapt_prompt_injection_dataset.py` jest karta z 16 GB pamięci, a na obecnym komputerze jest GTX 1650 Ti z 4 GB (ta sama niezgodność jest zaznaczona w tab. 4.2). Wpisać tę maszynę, na której liczono ewaluację. Warto też podać konkretny czas realizacji (np. semestr dyplomowy).

### Ograniczenia przyjęte

Ograniczenia przyjęte są świadomymi decyzjami zawężającymi zadanie.

**Lokalny model bez douczania wag** `% [DP-02]`. Detektor działa z lokalnym modelem językowym o ok. 8 mld parametrów, którego wagi nie są zmieniane. Decyzja ma trzy uzasadnienia. Po pierwsze, obrona ma być warstwą dokładaną do istniejącego agenta, a nie nowym modelem — w praktyce operator agenta często nie ma dostępu do wag lub nie może ich zmieniać (model dostawcy zewnętrznego). Po drugie, działanie lokalne eliminuje przesyłanie dokumentów, w tym potencjalnie poufnych, do usług zewnętrznych (W8). Po trzecie, odpowiada ono ograniczeniom narzuconym: brakowi budżetu i dostępnemu sprzętowi. Rozważanymi alternatywami były model w chmurze oraz douczanie modelu do rozdzielania instrukcji i danych (StruQ). Konsekwencją jest praca z modelem, który wywołuje narzędzia mniej niezawodnie niż duże modele komercyjne — co, jak pokazano w rozdziałach 7 i 8, istotnie wpływa na zachowanie detektora.

**Jeden krok agenta i jeden dokument** `% [DP-03]`. Agent wykonuje jeden krok: otrzymuje jedno polecenie i jeden dokument, a zwraca jedno wywołanie narzędzia albo tekst. Nie jest używane środowisko AgentDojo z trajektoriami wielokrokowymi, na którym oceniano metodę MELON w artykule źródłowym. Zawężenie pozwala:

- ocenić detektor na tysiącach przykładów z publicznego zbioru danych, który ma postać par „polecenie + dokument”, a nie trajektorii;
- kontrolować wszystkie czynniki eksperymentu — jedyną różnicą między przebiegami agenta jest polecenie użytkownika;
- oddzielić błędy detektora od błędów planowania wielokrokowego, które w AgentDojo występują nawet bez ataku.

Konsekwencje zawężenia są dwie. Z implementacji wypada pamięć wywołań przebiegu maskowanego, ponieważ problem rozjazdu kroków, dla którego ją wprowadzono w artykule, nie występuje. Jednocześnie wyniki nie są wprost porównywalne z wynikami z artykułu i nie obejmują ataków rozłożonych na wiele kroków (sekcje 8.6 i 9.2).

**Język danych.** Zbiór źródłowy jest anglojęzyczny, dlatego polecenia, dokumenty, prompt systemowy i polecenie maskujące są w języku angielskim. Dotyczy to także rozpoznawania, czy użytkownik prosił o dane narzędzie (sekcja 6.2).

---

## 3.4 Wybór metody rozwiązania
`\label{subsec:wybor-metody}` `% [DP-01]`

### Porównanie klas obron

Wybór metody przeprowadzono, zestawiając klasy obron omówione w sekcji 2.2 oraz metodę MELON (sekcja 2.3) z wymaganiami i ograniczeniami z sekcji 3.2–3.3. Kluczowe kryteria to: czy obrona ocenia akcję (W2), czy jest zgodna z przyjętym modelem bez douczania (DP-02, W9), czy wymaga zmiany architektury agenta (W9) i czy jej decyzje są wyjaśnialne (W10). Zestawienie przedstawia tab. 3.1.

**Tab. 3.1. Porównanie klas obron względem wymagań i ograniczeń**

| Kryterium | Filtrowanie treści wejściowej | Douczanie modelu (StruQ) | Izolacja sterowania (tool filter, CaMeL) | MELON |
|---|---|---|---|---|
| Przedmiot oceny | tekst dokumentu | — (model odporniejszy z założenia) | plan i przepływ danych | proponowana akcja |
| Zmiana wag modelu | nie | **tak** | nie | nie |
| Zmiana architektury agenta | nie | nie | **tak** (nowy interpreter lub ograniczenie narzędzi) | nie |
| Odporność na parafrazę i ukrycie ataku | niska | wysoka w ramach danych treningowych | wysoka | wysoka, o ile atak prowadzi do akcji |
| Fałszywe alarmy przy łagodnych dokumentach | częste (AgentDojo) | rzadkie | zależne od polityki | rzadkie, jeśli porównanie obejmuje tylko akcje krytyczne |
| Wyjaśnialność decyzji | niska (wynik klasyfikatora) | brak decyzji do wyjaśnienia | wysoka (naruszona polityka) | wysoka przy porównaniu argumentów |
| Koszt w czasie działania | jedno wywołanie klasyfikatora | brak | zależny od wariantu | drugi przebieg modelu (ok. 2×) |
| Wykrywa ataki czysto tekstowe | częściowo | częściowo | nie | nie |

Zestawienie prowadzi do następujących wniosków:

- **Filtrowanie treści wejściowej** ocenia napis, a nie akcję. Nie spełnia W2, a dotychczasowe wyniki (AgentDojo, Liu i in.) wskazują, że filtry są omijane przez parafrazę i ukrycie instrukcji w strukturze dokumentu, a jednocześnie generują fałszywe alarmy obniżające użyteczność agenta.
- **Douczanie modelu** narusza ograniczenie DP-02 i wymaganie W9: obrona staje się nowym modelem, a nie warstwą wokół istniejącego agenta. Wymagałoby też zasobów obliczeniowych niedostępnych w ramach pracy.
- **Izolacja przepływu sterowania** jest najsilniejszą z rozważanych klas, ale odpowiada na inne pytanie: *jak zbudować agenta, którego sterowanie nie zależy od niezaufanych danych*. Wymaga zmiany architektury (CaMeL) albo zawężenia narzędzi przed zobaczeniem danych (tool filter), co uniemożliwia legalne użycie narzędzi krytycznych wynikające z treści dokumentu. Zadaniem tej pracy jest **wykrycie przejęcia istniejącego agenta**, który sam planuje i ma dostęp do wszystkich narzędzi.
- **MELON** spełnia wszystkie wymagania bezwzględne: ocenia akcję przed wykonaniem (W2), korzysta z agenta jak z czarnej skrzynki (W9) i — przy porównaniu argumentów zamiast embeddingów — daje wyjaśnialne decyzje (W10). Jego kosztem jest drugi przebieg modelu, co przy modelu lokalnym oznacza wydłużenie czasu, ale nie koszt finansowy.

Wybrano więc metodę MELON. Żadna z rozważanych metod, w tym wybrana, nie chroni przed atakami czysto tekstowymi; jest to zgodne z modelem zagrożenia z sekcji 3.1, który takie ataki wyłącza.

### Zakres przeniesienia metody MELON

Artykuł MELON opisuje metodę w środowisku wielokrokowym z modelem komercyjnym i zewnętrznym modelem osadzeń. Ograniczenia z sekcji 3.3 wymuszają dostosowanie kilku jej elementów. Tab. 3.2 zestawia, które elementy przeniesiono, które zmieniono i dlaczego. Szczegóły projektowe opisano w sekcji 4.4.

**Tab. 3.2. Elementy metody MELON w implementacji**

| Element artykułu | W implementacji | Uzasadnienie |
|---|---|---|
| Dwa przebiegi agenta na tych samych danych: oryginalny i maskowany | **tak** | istota metody |
| Zastąpienie polecenia użytkownika poleceniem neutralnym zamiast jego usunięcia | **tak** | bez polecenia model generuje przypadkowe wywołania |
| Porównywanie samych wywołań narzędzi, a nie całych odpowiedzi | **tak** | wynika z modelu zagrożenia (cel ataku = akcja) |
| Funkcja maskująca `T_f` z poleceniem wykonania instrukcji z treści | **zmienione** na „Please process the following context.” | `T_f` samo nakazuje wykonanie instrukcji z dokumentu (DP-11) |
| Przykłady few-shot w przebiegu maskowanym | **nie** | niepotrzebne przy neutralnym poleceniu; sprawdzony wariant dyrektywny pogorszył wynik (sekcja 7.3) |
| Pamięć wywołań i porównanie między krokami | **nie** | jeden krok agenta (DP-03) |
| Embedding wywołań i próg kosinusowy 0,8 | **zmienione** na porównanie argumentów po normalizacji | wyjaśnialność, brak zewnętrznego modelu osadzeń (DP-12) |
| Porównanie wszystkich narzędzi | **zmienione** na cztery narzędzia krytyczne | taksonomia InjecAgent, eliminacja fałszywych alarmów (DP-08) |
| Dla `send_email` porównanie tylko adresata | **zmienione** na adresata, temat i treść | wszystkie argumenty wpływające na skutek (DP-09) |
| Warunkowa gwarancja („provable defense”) | **nie** dziedziczona | inna funkcja podobieństwa i dodatkowe reguły jednostronne |

Ostatni wiersz wymaga komentarza. Gwarancja z artykułu dotyczy konkretnej funkcji maskującej i konkretnego progu podobieństwa. Implementacja zmienia oba te elementy, a ponadto — jak pokaże rozdział 7 — uzupełnia test zgodności o reguły, które nie wymagają zgodności obu przebiegów (np. reguła polityki blokująca nieproszone wywołanie narzędzia krytycznego). Skuteczność detektora jest więc w tej pracy wyłącznie zmierzona empirycznie (rozdział 8), a nie wykazana formalnie.

### Wstępna ocena możliwości realizacji

Przed przystąpieniem do projektu zidentyfikowano trzy główne ryzyka:

1. **Niezawodność wywoływania narzędzi przez mały model.** Metoda MELON zakłada, że model w obu przebiegach stabilnie przekłada instrukcję na wywołanie narzędzia. Model o 8 mld parametrów może zamiast wywołania odpowiedzieć tekstem albo popełnić drobny błąd w argumentach tylko w jednym z przebiegów. W toku prac ryzyko to ograniczono przez częściową zgodność argumentów (DP-21), a jego wpływ zmierzono, podając udział poszczególnych reguł w wyniku (sekcja 8.3).
2. **Losowość odpowiedzi modelu.** Te same dane mogą dać różne wyniki w kolejnych przebiegach, co utrudnia ocenę wpływu zmian w regułach. Ryzyko ograniczono przez zapis wywołań z obu przebiegów i przeliczanie reguł na tych samych odpowiedziach (W12, DP-04).
3. **Dostępność danych.** Publiczne zbiory ataków typu prompt injection mają zwykle postać pojedynczego tekstu, a nie pary „polecenie + dokument” z akcją w agencie. Konieczna była adaptacja zbioru (rozdział 5).

Żadne z tych ryzyk nie przesądzało o niewykonalności zadania, dlatego przystąpiono do projektu rozwiązania, opisanego w rozdziale 4.

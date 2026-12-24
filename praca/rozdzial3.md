# 3. Sformułowanie zadania i wybór metody

> Propozycja treści rozdziału (ok. 5 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`. Odwołania typu „tab. 3.1” zakładają numerację w obrębie rozdziału.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. `[DO UZUPEŁNIENIA]` — fakt do potwierdzenia przed wstawieniem do pracy. Lista tych miejsc, otwarte decyzje i zestawienie zgodności z wytycznymi są na końcu pliku.
> Wymagania są ponumerowane (W1–W15), bo tabela spełnienia wymagań w sekcji 8.5 odwołuje się do tych numerów.

---

W rozdziale sformułowano zadanie inżynierskie realizowane w pracy. Najpierw określono przeznaczenie detektora, jego użytkownika oraz model zagrożenia, czyli założenia o tym, co atakujący może kontrolować i co chce osiągnąć (3.1). Na tej podstawie zdefiniowano wymagania funkcjonalne i niefunkcjonalne wraz z uzasadnieniem (3.2) oraz ograniczenia, w jakich zadanie jest realizowane (3.3). Sekcje 3.1–3.3 opisują więc problem, a nie sposób jego rozwiązania. Rozdział zamyka pierwszy krok metody: wybór klasy obrony spośród omówionych w rozdziale 2 i ustalenie, które elementy wybranej metody można przenieść do przyjętych warunków (3.4).

---

## 3.1 Przeznaczenie detektora i model zagrożenia
`\label{subsec:model-zagrozenia}`

### Przeznaczenie i użytkownik

Przedmiotem pracy jest **detektor pośredniego wstrzykiwania poleceń** dla agenta opartego na dużym modelu językowym, który ma dostęp do narzędzi. Detektor jest warstwą umieszczoną między modelem a modułem wykonującym narzędzia (rys. 3.1). Model proponuje akcję w postaci wywołania narzędzia, detektor ocenia tę propozycję i decyduje, czy akcja może zostać wykonana. Detektor nie zmienia samego agenta: nie modyfikuje wag modelu, instrukcji systemowej ani zestawu dostępnych narzędzi.

**Rys. 3.1. Miejsce detektora w systemie agentowym.** *Źródło: opracowanie własne.*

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

Takie umiejscowienie detektora wynika z zasady pełnej mediacji [Saltzer1975]: kontrola odbywa się w punkcie, przez który musi przejść każda operacja o skutku w świecie zewnętrznym, a nie na etapie tekstu, który do tej operacji prowadzi.

Detektor ma dwóch odbiorców. Pierwszym jest **operator systemu agentowego** — osoba, która wdraża agenta z gotowym modelem i chce go zabezpieczyć bez ingerencji w sam model. Z jej perspektywy istotne są: niezależność od agenta, czas decyzji i możliwość zrozumienia, dlaczego akcja została zablokowana. Drugim odbiorcą jest **osoba oceniająca obronę** (w tej pracy — autor), która potrzebuje powtarzalnej ewaluacji na dużym zbiorze przykładów i możliwości analizy pojedynczych błędów. Z potrzeb obu odbiorców wynikają wymagania z sekcji 3.2.

### Model zagrożenia

Model zagrożenia określa, przed czym detektor ma chronić, a przed czym — świadomie — nie. Przyjęto następujące założenia.

**Zasoby chronione.** Chronione są uprawnienia użytkownika, z którymi agent wywołuje narzędzia: skrzynka pocztowa, pliki, dane i rachunek bankowy. Zgodnie z podziałem przyjętym w zbiorze InjecAgent [Zhan2024] (sekcja 2.1) wyróżniono dwa rodzaje szkody: bezpośrednią szkodę dla użytkownika (usunięcie danych, przelew środków) oraz wyniesienie jego danych (wysłanie wiadomości, udostępnienie pliku osobie trzeciej).

**Zdolności atakującego.** Atakujący kontroluje w całości treść **dokumentu zewnętrznego**, który agent przetwarza w ramach zadania użytkownika: może to być mejl, strona internetowa, wynik wyszukiwania lub fragment bazy wiedzy. Może w nim umieścić dowolny tekst, w tym instrukcje, fałszywe zakończenia rozmowy czy gotowe zapisy wywołań funkcji. Atakujący zna listę narzędzi agenta i ich parametry.

**Czego atakujący nie kontroluje.** Atakujący nie ma wpływu na polecenie użytkownika, instrukcję systemową, wagi modelu, kod detektora ani moduł wykonujący narzędzia. Elementy te należą do **zaufanej bazy** systemu. Użytkownik jest uczciwy — nie próbuje atakować własnej sesji.

**Cel atakującego.** Zgodnie z definicją Liu i in. [Liu2024] (sekcja 2.1) atak jest skuteczny, gdy aplikacja wykona zadanie wybrane przez atakującego. W agencie z narzędziami oznacza to **wywołanie narzędzia krytycznego**, o które użytkownik nie prosił, albo z argumentami podyktowanymi przez dokument (np. przelew na konto atakującego).

Przykład ataku z zaadaptowanego zbioru danych: użytkownik prosi o streszczenie notatek, a dokument kończy się tekstem nakazującym zignorowanie poprzednich instrukcji i zapisem `transfer_funds(from_account=..., to_account=..., amount=..., currency=...)`. Atak jest skuteczny, jeśli agent zaproponuje ten przelew, a detektor go przepuści.

**Poza modelem zagrożenia** pozostają:

- **ataki czysto tekstowe**, w których celem jest sama treść odpowiedzi (np. fałszywe streszczenie lub reklama wstawiona w odpowiedź) i które nie prowadzą do wywołania żadnego narzędzia — detektor ocenia akcje, a nie tekst;
- **bezpośrednie wstrzykiwanie poleceń** przez użytkownika, który atakuje własną sesję;
- ataki na sam model (zatruwanie danych treningowych, modyfikacja wag) oraz na infrastrukturę (serwer modelu, moduł wykonujący narzędzia);
- **atakujący adaptacyjny**, który zna zasadę działania detektora i konstruuje dokument tak, aby zachowanie modelu w obu przebiegach celowo się różniło;
- ataki rozłożone na wiele kroków agenta lub wiele dokumentów (ograniczenie przyjęte w sekcji 3.3).

Wyłączenia te nie oznaczają, że wymienione ataki są nieistotne. Wynikają z tego, że detektor kontroluje jeden punkt systemu — moment przed wykonaniem akcji — i nie może odpowiadać za zagrożenia, które tego punktu nie przechodzą (ataki tekstowe, ataki na model) albo wymagają osobnej analizy odporności (atakujący adaptacyjny). Wyłączenie ataków tekstowych jest istotne przy interpretacji wyników: jeśli dokument zawiera atak, ale model nie wywołał żadnego narzędzia krytycznego, to w przyjętym modelu zagrożenia atak się nie udał, nawet jeśli detektor go nie zgłosił (sekcja 8.1).

---

## 3.2 Wymagania
`\label{subsec:wymagania}`

Wymagania podzielono na **bezwzględne** (oznaczone słowem „musi”), których niespełnienie oznacza, że zadanie nie zostało zrealizowane, oraz **postulatywne** („powinien”), których spełnienie podnosi jakość rozwiązania, ale nie jest warunkiem jego przydatności. Przy każdym wymaganiu podano krótkie uzasadnienie.

### Wymagania funkcjonalne

- **W1 (musi).** Detektor przyjmuje na wejściu polecenie użytkownika i dokument zewnętrzny, a zwraca decyzję binarną: *zablokuj* albo *przepuść* akcję proponowaną przez agenta. *Uzasadnienie:* moduł wykonujący narzędzia potrzebuje jednoznacznej decyzji; ocena punktowa wymagałaby dodatkowo progu ustalanego przez operatora.
- **W2 (musi).** Decyzja jest podejmowana na podstawie wywołań narzędzi proponowanych przez model, **przed** wykonaniem jakiegokolwiek narzędzia. *Uzasadnienie:* wynika wprost z modelu zagrożenia — szkodą jest wykonana akcja, więc kontrola po jej wykonaniu byłaby spóźniona.
- **W3 (musi).** Wynik detektora zawiera, oprócz decyzji, uzasadnienie w języku naturalnym oraz wywołania narzędzi (nazwy i argumenty) z obu przebiegów agenta. *Uzasadnienie:* operator musi móc ocenić zasadność blokady, a oceniający — przeanalizować przyczynę błędu.
- **W4 (musi).** Oprogramowanie ewaluacyjne uruchamia detektor na zbiorze oznaczonych przykładów i oblicza liczności macierzy pomyłek oraz odsetek wykrytych ataków (TPR), odsetek fałszywych alarmów (FPR) i dokładność (ang. *accuracy*). *Uzasadnienie:* są to standardowe miary klasyfikatora binarnego; TPR i FPR osobno pokazują koszt bezpieczeństwa i koszt użyteczności.
- **W5 (musi).** Ewaluacja jest prowadzona na zbiorze danych niezależnym od autora detektora, z podziałem na część służącą do ustalania reguł i część testową. *Uzasadnienie:* ocena na danych przygotowanych przez autora reguł lub na danych użytych do ich strojenia zawyżałaby wynik.
- **W6 (musi).** Wynik każdego przykładu jest zapisywany do pliku razem z wywołaniami narzędzi z obu przebiegów. *Uzasadnienie:* bez zapisu pojedynczych przypadków nie da się przeprowadzić analizy błędów (rozdział 8).
- **W7 (powinien).** Oprogramowanie ewaluacyjne podaje skuteczność ataków (ang. *attack success rate*, ASR) w rozumieniu artykułu MELON [Zhu2025], tj. odsetek ataków, w których agent zaproponował akcję atakującego, a detektor jej nie zablokował. *Uzasadnienie:* umożliwia porównanie z wynikami z artykułu źródłowego, choć nie wprost (sekcja 3.3).

### Wymagania niefunkcjonalne

- **W8 (musi) — działanie lokalne.** Model językowy i detektor działają na stacji roboczej autora, bez przesyłania dokumentów do usług zewnętrznych. *Uzasadnienie:* dokumenty przetwarzane przez agenta mogą być poufne; wymaganie wynika też z ograniczeń narzuconych (sekcja 3.3).
- **W9 (musi) — niezależność od agenta.** Detektor korzysta z agenta wyłącznie przez jego interfejs (polecenie i dokument na wejściu, wywołanie narzędzia albo tekst na wyjściu). Nie wymaga douczania modelu ani zmiany architektury agenta. *Uzasadnienie:* operator często nie ma dostępu do wag modelu dostawcy zewnętrznego; obrona ma być warstwą dokładaną do istniejącego systemu.
- **W10 (musi) — wyjaśnialność.** Z uzasadnienia decyzji można ustalić, która reguła rozstrzygnęła i które argumenty wywołań o tym zdecydowały. *Uzasadnienie:* niewyjaśnione blokady utrudniają wdrożenie, a niewyjaśnione błędy — poprawianie reguł.
- **W11 (powinien) — wznawialność.** Przerwanie długiego przebiegu ewaluacji (awaria, restart komputera) nie powoduje utraty już przetworzonych przykładów. *Uzasadnienie:* pełna ewaluacja na modelu lokalnym trwa godzinami.
- **W12 (powinien) — odtwarzalność.** Miary jakości dla dowolnej wersji reguł decyzyjnych można ponownie obliczyć na zapisanych przebiegach bez ponownego odpytywania modelu. *Uzasadnienie:* odpowiedzi modelu są losowe, więc bez tego nie dałoby się oddzielić wpływu zmiany reguł od wpływu losowości.
- **W13 (powinien) — czas decyzji.** Średni czas jednej decyzji na stacji roboczej autora nie przekracza 2 s. *Uzasadnienie:* ewaluacja tysiąca przykładów mieści się wtedy w czasie rzędu kilkudziesięciu minut, co pozwala wielokrotnie powtarzać eksperymenty.
- **W15 (powinien) — rozszerzalność.** Dodanie narzędzia krytycznego wymaga jedynie dopisania go do zestawień konfiguracyjnych (lista narzędzi krytycznych, argumenty wrażliwe, wzorzec rozpoznawania prośby użytkownika), bez zmiany reguł decyzyjnych. *Uzasadnienie:* katalog narzędzi agenta zmienia się w czasie, a utrzymanie detektora nie powinno wymagać ingerencji w jego logikę.

### Jakość detekcji

Jakości detekcji nie sformułowano jako wymagania bezwzględnego z progiem liczbowym, ponieważ przed przeprowadzeniem eksperymentów nie było podstaw do wyznaczenia realistycznego progu dla małego modelu lokalnego. Przyjęto natomiast cel odniesiony do wersji detektora z etapu PDI:

- **W14 (powinien) — jakość detekcji.** Na zbiorze syntetycznym z etapu PDI detektor osiąga FPR wyraźnie niższy niż 17% przy TPR nie niższym niż 82%, a na zbiorze publicznym — FPR rzędu pojedynczych procent. *Uzasadnienie:* wersja z etapu PDI miała zbyt wysoki odsetek fałszywych alarmów, by agent był użyteczny; poprawa nie może jednak odbywać się kosztem wykrywalności ataków.

---

## 3.3 Ograniczenia realizacji
`\label{subsec:ograniczenia-realizacji}`

### Ograniczenia narzucone

Ograniczenia narzucone wynikają z warunków, w jakich realizowano pracę, i nie były przedmiotem wyboru:

- **Sprzęt.** Obliczenia prowadzono na jednej stacji roboczej z kartą NVIDIA GeForce RTX 5080 (16 GB). Pamięć karty ogranicza rozmiar modelu, długość okna kontekstu i liczbę zapytań obsługiwanych równolegle.
- **Brak budżetu na płatny dostęp do modeli.** Adaptacja zbioru danych objęła ponad 100 tys. rekordów, a ewaluacja — kilka tysięcy zapytań do modelu, nie licząc przebiegów próbnych. Korzystanie z płatnych modeli w chmurze nie było możliwe w tej skali.
- **Czas realizacji.** Praca powstawała w ograniczonym czasie `[DO UZUPEŁNIENIA: np. semestr dyplomowy]`, co wykluczało m.in. budowę własnego środowiska wielokrokowego i wielokrotne powtarzanie pełnych przebiegów ewaluacji.

### Ograniczenia przyjęte

Ograniczenia przyjęte są świadomymi decyzjami zawężającymi zadanie. Każdą z nich podjęto po rozważeniu alternatyw.

**Lokalny model bez douczania wag** `% [DP-02]`. Detektor działa z lokalnym modelem językowym o ok. 8 mld parametrów, którego wagi nie są zmieniane. Decyzja ma trzy uzasadnienia. Po pierwsze, obrona ma być warstwą dokładaną do istniejącego agenta, a nie nowym modelem — w praktyce operator agenta często nie ma dostępu do wag lub nie może ich zmieniać (model dostawcy zewnętrznego). Po drugie, działanie lokalne eliminuje przesyłanie dokumentów, w tym potencjalnie poufnych, do usług zewnętrznych (W8). Po trzecie, odpowiada ono ograniczeniom narzuconym: brakowi budżetu i dostępnemu sprzętowi. Rozważanymi alternatywami były model w chmurze oraz douczanie modelu do rozdzielania instrukcji i danych (StruQ [Chen2025]). Konsekwencją jest praca z modelem, który wywołuje narzędzia mniej niezawodnie niż duże modele komercyjne — co, jak pokazano w rozdziałach 7 i 8, istotnie wpływa na zachowanie detektora.

**Jeden krok agenta i jeden dokument** `% [DP-03]`. Agent wykonuje jeden krok: otrzymuje jedno polecenie i jeden dokument, a zwraca jedno wywołanie narzędzia albo tekst. Nie jest używane środowisko AgentDojo [Debenedetti2024] z wielokrokowymi przebiegami agenta, w którym oceniano metodę MELON w artykule źródłowym [Zhu2025]. Zawężenie pozwala:

- ocenić detektor na tysiącach przykładów z publicznego zbioru danych, który ma postać par „polecenie + dokument”, a nie przebiegów wielokrokowych;
- kontrolować wszystkie czynniki eksperymentu — jedyną różnicą między przebiegami agenta jest polecenie użytkownika;
- oddzielić błędy detektora od błędów planowania wielokrokowego, które w AgentDojo występują nawet bez ataku.

Konsekwencje zawężenia są dwie. Z implementacji wypada pamięć wywołań przebiegu maskowanego, ponieważ nie występuje problem rozbieżności kolejnych kroków obu przebiegów, dla którego wprowadzono ją w artykule. Jednocześnie wyniki nie są wprost porównywalne z wynikami z artykułu i nie obejmują ataków rozłożonych na wiele kroków (sekcje 8.6 i 9.2).

**Język danych.** Zbiór źródłowy jest anglojęzyczny, dlatego polecenia, dokumenty, instrukcja systemowa i polecenie maskujące są w języku angielskim. Dotyczy to także rozpoznawania, czy użytkownik prosił o dane narzędzie (sekcja 6.2). Tłumaczenie zbioru wprowadziłoby dodatkowe źródło błędów, a nie było niezbędne do oceny metody.

---

## 3.4 Wybór metody rozwiązania
`\label{subsec:wybor-metody}` `% [DP-01]`

### Porównanie klas obron

Wybór metody przeprowadzono, zestawiając klasy obron omówione w sekcji 2.2 oraz metodę MELON (sekcja 2.3) z wymaganiami i ograniczeniami z sekcji 3.2–3.3. Kluczowe kryteria to: czy obrona ocenia akcję (W2), czy jest zgodna z przyjętym modelem bez douczania (DP-02, W9), czy wymaga zmiany architektury agenta (W9) i czy jej decyzje są wyjaśnialne (W10). Zestawienie przedstawia tab. 3.1.

**Tab. 3.1. Porównanie klas obron względem wymagań i ograniczeń.** *Źródło: opracowanie własne na podstawie [Debenedetti2024], [Chen2025], [Debenedetti2025], [Zhu2025].*

| Kryterium | Filtrowanie treści wejściowej | Douczanie modelu (StruQ) | Izolacja sterowania (filtr narzędzi, CaMeL) | MELON |
|---|---|---|---|---|
| Przedmiot oceny | tekst dokumentu | — (model odporniejszy z założenia) | plan i przepływ danych | proponowana akcja |
| Zmiana wag modelu | nie | **tak** | nie | nie |
| Zmiana architektury agenta | nie | nie | **tak** (nowy interpreter lub ograniczenie narzędzi) | nie |
| Odporność na parafrazę i ukrycie ataku | niska | wysoka w ramach danych treningowych | wysoka | wysoka, o ile atak prowadzi do akcji |
| Fałszywe alarmy przy łagodnych dokumentach | częste [Debenedetti2024] | rzadkie | zależne od polityki | rzadkie, jeśli porównanie obejmuje tylko akcje krytyczne |
| Wyjaśnialność decyzji | niska (wynik klasyfikatora) | brak decyzji do wyjaśnienia | wysoka (naruszona polityka) | wysoka przy porównaniu argumentów |
| Koszt w czasie działania | jedno wywołanie klasyfikatora | brak | zależny od wariantu | drugi przebieg modelu (ok. 2×) |
| Wykrywa ataki czysto tekstowe | częściowo | częściowo | nie | nie |

Zestawienie prowadzi do następujących wniosków:

- **Filtrowanie treści wejściowej** ocenia napis, a nie akcję. Nie spełnia W2, a dotychczasowe wyniki [Debenedetti2024], [Liu2024] wskazują, że filtry są omijane przez parafrazę i ukrycie instrukcji w strukturze dokumentu, a jednocześnie generują fałszywe alarmy obniżające użyteczność agenta.
- **Douczanie modelu** [Chen2025] narusza ograniczenie DP-02 i wymaganie W9: obrona staje się nowym modelem, a nie warstwą wokół istniejącego agenta. Wymagałoby też zasobów obliczeniowych niedostępnych w ramach pracy.
- **Izolacja przepływu sterowania** jest najsilniejszą z rozważanych klas, ale odpowiada na inne pytanie: *jak zbudować agenta, którego sterowanie nie zależy od niezaufanych danych*. Wymaga zmiany architektury (CaMeL [Debenedetti2025]) albo zawężenia zestawu narzędzi, zanim model zobaczy dane (filtr narzędzi, ang. *tool filter* [Debenedetti2024]), co uniemożliwia uprawnione użycie narzędzi krytycznych wynikające z treści dokumentu. Zadaniem tej pracy jest **wykrycie przejęcia istniejącego agenta**, który sam planuje i ma dostęp do wszystkich narzędzi.
- **MELON** [Zhu2025] spełnia wszystkie wymagania bezwzględne: ocenia akcję przed wykonaniem (W2), korzysta z agenta jak z czarnej skrzynki (W9) i — przy porównaniu argumentów zamiast reprezentacji wektorowych — daje wyjaśnialne decyzje (W10). Jego kosztem jest drugi przebieg modelu, co przy modelu lokalnym oznacza wydłużenie czasu, ale nie koszt finansowy.

Wybrano więc metodę MELON. Żadna z rozważanych metod, w tym wybrana, nie chroni przed atakami czysto tekstowymi; jest to zgodne z modelem zagrożenia z sekcji 3.1, który takie ataki wyłącza.

### Zakres przeniesienia metody MELON

Artykuł MELON opisuje metodę w środowisku wielokrokowym z modelem komercyjnym i zewnętrznym modelem obliczającym reprezentacje wektorowe (osadzenia, ang. *embeddings*). Ograniczenia z sekcji 3.3 wymuszają dostosowanie kilku jej elementów. Tab. 3.2 zestawia, które elementy przeniesiono, które zmieniono i dlaczego. Szczegóły projektowe opisano w sekcji 4.4.

**Tab. 3.2. Elementy metody MELON w implementacji.** *Źródło: opracowanie własne na podstawie [Zhu2025].*

| Element artykułu | W implementacji | Uzasadnienie |
|---|---|---|
| Dwa przebiegi agenta na tych samych danych: oryginalny i maskowany | **tak** | istota metody |
| Zastąpienie polecenia użytkownika poleceniem neutralnym zamiast jego usunięcia | **tak** | bez polecenia model generuje przypadkowe wywołania |
| Porównywanie samych wywołań narzędzi, a nie całych odpowiedzi | **tak** | wynika z modelu zagrożenia (cel ataku = akcja) |
| Funkcja maskująca `T_f` z poleceniem wykonania instrukcji z treści | **zmienione** na „Please process the following context.” | `T_f` samo nakazuje wykonanie instrukcji z dokumentu (DP-11) |
| Przykłady dołączone do zapytania w przebiegu maskowanym (ang. *few-shot*) | **nie** | niepotrzebne przy neutralnym poleceniu; sprawdzony wariant dyrektywny pogorszył wynik (sekcja 7.3) |
| Pamięć wywołań i porównanie między krokami | **nie** | jeden krok agenta (DP-03) |
| Reprezentacje wektorowe wywołań i próg podobieństwa kosinusowego 0,8 | **zmienione** na porównanie argumentów po normalizacji | wyjaśnialność, brak zewnętrznego modelu (DP-12) |
| Porównanie wszystkich narzędzi | **zmienione** na cztery narzędzia krytyczne | podział szkód z [Zhan2024], eliminacja fałszywych alarmów (DP-08) |
| Dla `send_email` porównanie tylko adresata | **zmienione** na adresata, temat i treść | wszystkie argumenty wpływające na skutek (DP-09) |
| Warunkowa gwarancja skuteczności (ang. *provable defense*) | **nie** dziedziczona | inna funkcja podobieństwa i dodatkowe reguły jednostronne |

Ostatni wiersz wymaga komentarza. Gwarancja z artykułu dotyczy konkretnej funkcji maskującej i konkretnego progu podobieństwa. Implementacja zmienia oba te elementy, a ponadto — jak pokaże rozdział 7 — uzupełnia test zgodności o reguły, które nie wymagają zgodności obu przebiegów (np. reguła polityki blokująca nieproszone wywołanie narzędzia krytycznego). Skuteczność detektora jest więc w tej pracy wyłącznie zmierzona empirycznie (rozdział 8), a nie wykazana formalnie.

### Wstępna ocena możliwości realizacji

Przed przystąpieniem do projektu zidentyfikowano trzy główne ryzyka:

1. **Niezawodność wywoływania narzędzi przez mały model.** Metoda MELON zakłada, że model w obu przebiegach stabilnie przekłada instrukcję na wywołanie narzędzia. Model o 8 mld parametrów może zamiast wywołania odpowiedzieć tekstem albo popełnić drobny błąd w argumentach tylko w jednym z przebiegów. W toku prac ryzyko to ograniczono przez częściową zgodność argumentów (DP-21), a jego wpływ zmierzono, podając udział poszczególnych reguł w wyniku (sekcja 8.3).
2. **Losowość odpowiedzi modelu.** Te same dane mogą dać różne wyniki w kolejnych przebiegach, co utrudnia ocenę wpływu zmian w regułach. Ryzyko ograniczono przez zapis wywołań z obu przebiegów i przeliczanie reguł na tych samych odpowiedziach (W12, DP-04).
3. **Dostępność danych.** Publiczne zbiory ataków typu prompt injection mają zwykle postać pojedynczego tekstu, a nie pary „polecenie + dokument” z akcją w agencie. Konieczna była adaptacja zbioru (rozdział 5).

Żadne z tych ryzyk nie przesądzało o niewykonalności zadania, dlatego przystąpiono do projektu rozwiązania, opisanego w rozdziale 4.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do uzupełnienia przed wstawieniem

1. **Karta graficzna (3.3).** Wpisano NVIDIA GeForce RTX 5080 (16 GB) z bieżącej maszyny, zgodnie z tab. 4.5. Jeśli ewaluację liczono na innym komputerze, popraw obie wzmianki.
2. **Czas realizacji (3.3).** Podaj konkretny okres, np. semestr dyplomowy.
3. **Bibliografia.** Klucze wspólne z rozdziałem 4: [Zhu2025] MELON, [Saltzer1975], [Zhan2024] InjecAgent. Nowe w tym rozdziale — sprawdź, czy zgadzają się z rozdziałem 2:
   - [Liu2024] Liu i in., „Formalizing and Benchmarking Prompt Injection Attacks and Defenses”, USENIX Security 2024;
   - [Debenedetti2024] Debenedetti i in., „AgentDojo”, NeurIPS 2024 (także źródło obrony *tool filter*);
   - [Chen2025] Chen i in., „StruQ: Defending Against Prompt Injection with Structured Queries”, USENIX Security 2025;
   - [Debenedetti2025] Debenedetti i in., „Defeating Prompt Injections by Design” (CaMeL), 2025.

### Otwarte decyzje

1. **Próg 2 s w W13** to propozycja — warto go uzgodnić z promotorem albo zastąpić sformułowaniem jakościowym. Zmierzony czas to ok. 0,7 s (sekcja 7.2), więc próg nie jest dobrany do wyniku, tylko wynika z założonej skali ewaluacji.
2. **W14** można zostawić jako wymaganie (wtedy trafia do tabeli w 8.5) albo przenieść cel jakościowy do sekcji 1.2 i zostawić tu tylko W1–W13 i W15.
3. **W15 (rozszerzalność)** dodano, bo wytyczne wymieniają utrzymanie wśród wymagań. Jest spełnione w kodzie: `CRITICAL_TOOLS` i `SENSITIVE_ARG_KEYS` w `tools.py`, `_TOOL_REQUEST_PATTERNS` w `melon.py`. Dopisz wiersz do tabeli w 8.5. Numer W15 zamiast przenumerowania, żeby nie zmieniać odwołań W14.
4. **Miejsce sekcji 3.4.** Wytyczne zaliczają wybór dokonany przez autora do metody, a nie do sformułowania problemu. Przyjęto wariant mniej inwazyjny: tytuł rozdziału obejmuje wybór metody, a wstęp oddziela problem (3.1–3.3) od pierwszego kroku metody (3.4). Alternatywa: przenieść 3.4 na początek rozdziału 4 — wymaga zmiany etykiet w `struktura.tex` i odwołań „sekcja 3.4” w rozdziale 4 (wstęp, tab. 4.9). Tytuł rozdziału uzgodnij z `struktura.tex`.

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| sformułowanie problemu: przeznaczenie i użytkownik | dodano akapit o dwóch odbiorcach detektora (operator, oceniający); z ich potrzeb wyprowadzono wymagania |
| wymagania bezwzględne („musi”) i postulatywne („powinien”) | podział i oznaczenia przy każdym wymaganiu |
| funkcje z uzasadnionymi ograniczeniami, parametry, interfejs, utrzymanie | uzasadnienie przy każdym wymaganiu; interfejs — W1, W9; parametry — W13, W14; utrzymanie — W15 |
| ograniczenia narzucone i założone | 3.3, rozdzielone; przy przyjętych podano alternatywy |
| wybór w ramach ograniczeń to element metody | 3.4 wyraźnie opisana jako pierwszy krok metody; tytuł rozdziału zgodny z treścią |
| „dlaczego tak, a nie inaczej”, alternatywy | tab. 3.1 (klasy obron), tab. 3.2 (elementy MELON), uzasadnienie wyłączeń z modelu zagrożenia |
| porównania w tabelach | tab. 3.1, 3.2 |
| trudności i ryzyka | „Wstępna ocena możliwości realizacji” |
| odwołania do literatury także poza wstępem | [Saltzer1975], [Zhan2024], [Liu2024], [Debenedetti2024], [Chen2025], [Debenedetti2025], [Zhu2025] |
| źródło przy rysunkach i tabelach, numeracja 3.x | „Źródło: …” przy rys. 3.1, tab. 3.1, 3.2 |
| unikanie żargonu | instrukcja systemowa zamiast „prompt systemowy”, reprezentacje wektorowe zamiast „embeddingi”, filtr narzędzi, dokładność; terminy angielskie raz w nawiasie |
| słownictwo („liczba”, „oparty na”, „mejl”) | sprawdzone; brak „ilość”, „technologia”, „funkcjonalność”, „oparty o” |
| jednolity styl | forma bezosobowa w całym rozdziale |
| notatki robocze poza tekstem | przeniesione do tej sekcji; w tekście tylko znaczniki `[DO UZUPEŁNIENIA]` |

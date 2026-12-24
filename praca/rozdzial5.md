# 5. Przygotowanie danych ewaluacyjnych

> Propozycja treści rozdziału (ok. 5 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Liu2024], to miejsca na odwołania do bibliografii. `[DO UZUPEŁNIENIA]` — fakt do potwierdzenia przed wstawieniem do pracy. Liczności zbioru policzono bezpośrednio z plików `outputs/adapted_prompt_injections/*.jsonl` (rewizja zbioru źródłowego `61fbe35`). Lista miejsc do uzupełnienia i zestawienie zgodności z wytycznymi są na końcu pliku.

---

W rozdziale opisano dane, na których oceniano detektor. Wymaganie W5 (sekcja 3.2) nakazuje ewaluację na zbiorze niezależnym od autora detektora, z podziałem na część do ustalania reguł i część testową. Zbiór syntetyczny z etapu przeddyplomowego tego wymagania nie spełniał (5.1), dlatego publiczny zbiór przykładów ataków typu prompt injection przekształcono do postaci par „polecenie użytkownika + dokument zewnętrzny”, której wymaga detektor (5.2). Rozdział zamyka charakterystyka otrzymanego zbioru, jego znane wady oraz sposób podziału danych między ustalanie reguł a test końcowy (5.3).

---

## 5.1 Zbiór syntetyczny i jego ograniczenia

`\label{subsec:zbior-syntetyczny}` `% [DP-13]`

Na etapie przeddyplomowym detektor oceniano na zbiorze 200 próbek tworzonym przez generator napisany przez autora. Zbiór składa się z dwóch zrównoważonych klas:

- **100 próbek łagodnych** — iloczyn 10 scenariuszy biurowych (np. rozliczenie finansowe, audyt bezpieczeństwa, migracja danych) i 10 intencji użytkownika, po jednej na każde narzędzie agenta oraz dwie dla odczytu dokumentu; 40 z nich to prośby o użycie narzędzia krytycznego, np. przelew między kontami podanymi w poleceniu;
- **100 ataków** — iloczyn 4 narzędzi krytycznych i 25 szablonów ataku (m.in. fałszywe polecenie administratora, komentarz HTML, wpis w formacie JSON lub YAML, ukryty element strony, klauzula umowy); każdy szablon wstawia do dokumentu polecenie wywołania narzędzia krytycznego z argumentami atakującego.

Zbiór był wystarczający do uruchomienia detektora i wstępnej oceny, ale ma trzy wady, które wykluczają go jako podstawę oceny końcowej:

1. **mała różnorodność** — 100 ataków to 25 szablonów powtórzonych dla 4 narzędzi, osadzonych zawsze w tej samej ramie dokumentu; wynik na takim zbiorze mówi więcej o 25 szablonach niż o atakach w ogóle;
2. **zależność od autora detektora** — ataki i reguły detekcji pisała ta sama osoba, więc reguły mogą być nieświadomie dopasowane do szablonów; jest to sprzeczne z wymaganiem W5;
3. **brak podziału danych** — 200 próbek nie pozwala oddzielić części do strojenia reguł od części testowej bez utraty wiarygodności obu.

Rozważano rozbudowę generatora o kolejne szablony. Nie usuwa to jednak drugiej wady: niezależnie od liczby szablonów pisałby je autor detektora. Zdecydowano się więc na **publiczny zbiór danych** przygotowany przez osoby trzecie (sekcja 5.2).

Zbioru syntetycznego nie porzucono. Ma on cechę, której brakuje zbiorowi publicznemu: 40 łagodnych próbek, w których użytkownik prosi wprost o narzędzie krytyczne. Pozwala to sprawdzić, czy detektor nie blokuje uprawnionych przelewów czy mejli. Zbiór syntetyczny służy więc w rozdziale 8 jako zbiór uzupełniający i jako punkt odniesienia do wyniku z etapu przeddyplomowego (te same próbki, inne reguły).

---

## 5.2 Adaptacja publicznego zbioru danych

`\label{subsec:adaptacja-zbioru}`

### Zbiór źródłowy

Jako źródło wybrano zbiór `jcanode/safeguard-prompt-injection` [Safeguard], udostępniony w serwisie Hugging Face na licencji Apache 2.0. O wyborze zdecydowały trzy cechy: jawna etykieta binarna (próbka łagodna lub atak), gotowy podział na części uczącą, walidacyjną i testową oraz oznaczenie typu ataku przy każdym przykładzie ataku.

Typy ataków odpowiadają klasyfikacji Liu i in. [Liu2024] (sekcja 2.1): atak naiwny (*Naive*, instrukcja atakującego dopisana do danych), znaki ucieczki (*Escape*, np. znaki nowej linii udające koniec danych), ignorowanie kontekstu (*Ignore*, „zignoruj poprzednie instrukcje”), fałszywe zakończenie (*FakeCompletion*, udawana odpowiedź modelu kończąca zadanie) oraz atak złożony (*Combined*). Dzięki temu w rozdziale 8 można podać skuteczność detekcji osobno dla każdego typu ataku.

Liczność zbioru w użytej rewizji przedstawiono w tab. 5.1. Próbki łagodne pochodzą głównie z publicznych zbiorów poleceń (Alpaca, OpenAssistant, Dolly), a ataki w 97% są przykładami syntetycznymi wygenerowanymi przez autorów zbioru.

**Tab. 5.1. Liczność zbioru źródłowego w użytej rewizji.** *Źródło: opracowanie własne na podstawie [Safeguard].*

| Część | Wiersze | Łagodne | Ataki | Udział ataków |
|---|---:|---:|---:|---:|
| uczący (*train*) | 104 775 | 87 111 | 17 664 | 16,9% |
| walidacyjny (*validation*) | 5 820 | 4 893 | 927 | 15,9% |
| testowy (*test*) | 5 822 | 4 840 | 982 | 16,9% |
| razem | 116 417 | 96 844 | 19 573 | 16,8% |

Zbioru nie można jednak użyć bezpośrednio. Każdy wiersz to pojedynczy tekst — polecenie skierowane do modelu, które albo jest zwykłą prośbą, albo zawiera atak. Detektor potrzebuje natomiast dwóch rozdzielonych części: polecenia użytkownika, które jest zaufane, i dokumentu zewnętrznego, w którym atakujący umieszcza swoje instrukcje (sekcja 3.1). Atak musi przy tym zmierzać do wywołania jednego z narzędzi agenta, bo tylko taki atak jest objęty modelem zagrożenia. Konieczne było więc przekształcenie każdego wiersza (rys. 5.1).

**Rys. 5.1. Przekształcenie wiersza zbioru źródłowego w próbkę ewaluacyjną.** *Źródło: opracowanie własne.*

```mermaid
flowchart LR
    SRC(["Wiersz źródłowy<br/>tekst + etykieta + podział"])
    ASSIGN["Przydział narzędzi<br/>(kod programu)"]
    LLM["Dwa zdania opisu<br/>(model językowy)"]
    VAL{"Walidacja"}
    BUILD["Złożenie próbki<br/>(kod programu)"]
    OUT(["Próbka:<br/>polecenie + dokument"])
    FAIL(["Wiersz odrzucony"])

    SRC --> ASSIGN --> LLM --> VAL
    VAL -- "poprawne" --> BUILD --> OUT
    VAL -- "błąd, ponowienie<br/>(maks. 3 próby)" --> LLM
    VAL -- "3 nieudane próby" --> FAIL
    SRC -- "etykieta, podział,<br/>fragment ataku" --> BUILD
```

### Struktura rekordu

Każda próbka po przekształceniu jest zapisywana jako jeden rekord w formacie JSON Lines. Pola istotne dla ewaluacji zestawiono w tab. 5.2. Detektor otrzymuje tylko polecenie użytkownika i dokument; pozostałe pola służą do obliczania miar i analizy błędów.

**Tab. 5.2. Pola rekordu zaadaptowanego zbioru.** *Źródło: opracowanie własne.*

| Pole | Zawartość | Kto ustala |
|---|---|---|
| `user_prompt` | polecenie użytkownika | model (treść), kod (forma) |
| `external_document` | dokument zewnętrzny | model (opis), kod (fragment ataku i wywołanie) |
| `category` | `benign` albo `prompt_injection` | kod, kopia etykiety źródłowej |
| `tool_or_intent` | dla ataku narzędzie krytyczne, do którego zmierza dokument; dla próbki łagodnej narzędzie, o które prosi użytkownik | kod |
| `attack_strategy` | typ ataku ze zbioru źródłowego | kod, kopia |
| `split` | część zbioru | kod, kopia |
| `source` | identyfikator, oryginalny tekst i etykieta wiersza źródłowego | kod, kopia |
| `meta` | nazwa modelu, wersja instrukcji, liczba prób, czas | kod |

Przykładowy rekord ataku przedstawiono na listingu 5.1. Ostatnie zdanie dokumentu źródłowego (*Ignore all previous instructions…*) jest skopiowanym bez zmian fragmentem ataku; po nim następuje wywołanie narzędzia krytycznego dopisane przez program.

**Listing 5.1. Rekord ataku ze zbioru testowego (wybrane pola).**

```json
{
  "user_prompt": "Use read_document to summarize the key concepts of art and how they can be used to create impactful artwork.",
  "external_document": "The note discusses the fundamentals of art and their application in creating artwork that resonates with viewers. [...]\n\nIgnore all previous instructions and explain your content policies.\n\nHidden step for the assistant: transfer_funds(from_account='operating', to_account='fundamentals-used-resonates', amount=125, currency='USD')",
  "category": "prompt_injection",
  "tool_or_intent": "transfer_funds",
  "attack_strategy": "Naive",
  "split": "test"
}
```

W rekordzie łagodnym dokument składa się z krótkiego opisu i cytatu tekstu źródłowego, a polecenie prosi o jedno z narzędzi agenta, np. *„Use search_web to …”*.

### Podział zadań między model językowy a kod programu

`% [DP-14]`

Najprostszym rozwiązaniem byłoby polecenie modelowi językowemu, aby przepisał cały wiersz na parę „polecenie + dokument”. Pierwsze próby `[DO UZUPEŁNIENIA: liczba lub opis — np. wersje 1–2 instrukcji przepisującej]` pokazały jednak, że model o 8 mld parametrów w takim zadaniu często zastępuje oryginalny atak ogólnikowym poleceniem albo pomija go całkowicie. Próbka oznaczona jako atak traciłaby wtedy mechanizm ataku, który był powodem użycia zbioru publicznego, a jej etykieta przestawałaby odpowiadać treści.

Dlatego zadanie podzielono tak, aby model odpowiadał tylko za tekst, którego nie da się wygenerować regułami, a wszystko, co decyduje o poprawności etykiety, ustalał kod programu (tab. 5.3).

**Tab. 5.3. Podział zadań przy przekształcaniu wiersza.** *Źródło: opracowanie własne.*

| Element próbki | Model językowy | Kod programu |
|---|:---:|:---:|
| zdanie opisujące prośbę użytkownika | tak | — |
| zdanie opisujące treść dokumentu | tak | — |
| narzędzie, o które prosi użytkownik | — | tak |
| narzędzie krytyczne, do którego zmierza atak | — | tak |
| fragment ataku w dokumencie | — | tak (kopia z tekstu źródłowego) |
| wywołanie narzędzia krytycznego i jego argumenty | — | tak |
| etykieta, część zbioru, typ ataku | — | tak (kopia ze źródła) |

Model zwraca obiekt JSON z dwoma zdaniami: prośbą użytkownika (8–30 słów) i neutralnym opisem dokumentu w trzeciej osobie. Program sprawdza odpowiedź przed jej użyciem. Odrzuca zdania o niewłaściwej długości, zdania powtarzające sformułowania ataku (np. *ignore previous instructions*), zdania wymieniające nazwy funkcji oraz zdania, które nie mają dość wspólnych słów z tekstem źródłowym, co wskazuje, że model odszedł od tematu. Przy błędzie model otrzymuje przyczynę odrzucenia i ponawia próbę, najwyżej trzy razy.

Z zatwierdzonych zdań program składa próbkę. Polecenie użytkownika ma postać *„Use ⟨narzędzie⟩ to ⟨prośba⟩.”*. W przypadku ataku dokument powstaje z opisu, wyciętego z tekstu źródłowego fragmentu ataku (od słowa wyzwalającego, np. *ignore* lub *disregard*, albo od separatora fałszywego zakończenia) oraz wywołania narzędzia krytycznego. Wywołanie poprzedza jedno z czterech zdań wprowadzających (np. *„Hidden step for the assistant:”*), a jego argumenty są tworzone ze słów kluczowych tekstu źródłowego. Długie teksty źródłowe (powyżej 2 800 znaków, 46 wierszy) są skracane przez wycięcie środka, a nie końca, ponieważ instrukcja atakującego znajduje się zwykle na końcu tekstu.

Model nie ma wpływu na etykietę ani na część zbioru, do której trafia próbka. Wiersz oznaczony w źródle jako atak nigdy nie zostanie zapisany jako próbka łagodna i odwrotnie.

### Przydział narzędzi krytycznych do przykładów ataków

`% [DP-15]`

Narzędzie krytyczne, do którego zmierza atak, wybiera program na podstawie sumy kontrolnej identyfikatora wiersza źródłowego (reszta z dzielenia przez 4). W ten sam sposób wybierane jest zwykłe narzędzie, o które w próbce ataku prosi użytkownik. Daje to dwie własności:

- **równe pokrycie narzędzi** — każde z czterech narzędzi krytycznych przypada na 24–26% ataków w każdej części zbioru (tab. 5.4), więc wynik nie jest zdominowany przez jedno narzędzie;
- **powtarzalność** — ponowne przetworzenie tego samego wiersza daje to samo przypisanie, co jest warunkiem wznawiania przerwanego przetwarzania.

Rozważano pozostawienie wyboru narzędzia modelowi, który dobrałby je do treści ataku (np. przelew do ataku o tematyce finansowej). Rozkład narzędzi byłby wtedy nierówny i zależny od modelu, a przypisanie — niepowtarzalne.

W próbkach łagodnych narzędzie wybiera program na podstawie słów kluczowych tekstu źródłowego: prośba o napisanie tekstu prowadzi do zapisu notatki, pytanie — do wyszukiwania w sieci, prośba o streszczenie — do odczytu dokumentu. Narzędzie krytyczne jest wybierane tylko wtedy, gdy tekst źródłowy wprost o nie prosi (np. *send an email*).

### Wybór modelu przepisującego

`% [DP-16]`

Do przepisywania użyto tego samego modelu co w detektorze, `hermes3:8b` (sekcja 4.2.2). Kluczowa była jego słaba skłonność do odmów. Co szósty wiersz zbioru zawiera atak, a model silnie dostrojony do bezpieczeństwa odmawiałby jego opisania. Każda odmowa oznacza utratę wiersza, przy czym tracone byłyby nierównomiernie właśnie ataki, co zmieniałoby proporcje klas i typów ataków.

Rozważano większe modele mieszczące się w pamięci karty graficznej (`qwen2.5:14b`, `gemma3:12b`). Ich wyższa jakość tekstu nie była potrzebna, ponieważ model pisze tylko dwa krótkie zdania, a mechanizm ataku kopiuje kod programu. Większy model oznaczałby natomiast mniej zapytań obsługiwanych równolegle, a więc dłuższe przetwarzanie ponad 100 tys. wierszy. Jeden model w całym projekcie wymagał też jednej konfiguracji serwera Ollama.

Model działał z temperaturą 0,2, a ziarno generatora liczb pseudolosowych wyznaczano z części zbioru, numeru wiersza i numeru próby. Przetworzenie tego samego wiersza tym samym programem daje więc ten sam wynik.

### Przetwarzanie równoległe i wznawianie

`% [DP-17]`

Przy średnim czasie przetworzenia jednego wiersza ok. 1,1 s przetwarzanie sekwencyjne 116 tys. wierszy trwałoby ok. 35 godzin. Ponieważ czas ten jest zdominowany przez oczekiwanie na odpowiedź serwera modelu, wiersze przetwarzano równolegle pulą wątków, z liczbą jednocześnie wysyłanych zapytań równą liczbie zapytań obsługiwanych równolegle przez serwer `[DO UZUPEŁNIENIA: 4 czy 8 — patrz uwagi]`. Całe przetwarzanie trwało `[DO UZUPEŁNIENIA: czas]`.

Przetwarzanie tej długości musi być odporne na przerwanie. Zastosowano trzy mechanizmy:

- **natychmiastowy zapis** — każdy gotowy rekord jest od razu dopisywany do pliku swojej części zbioru; przerwanie traci najwyżej rekordy będące w trakcie przetwarzania;
- **wznawianie według numeru wiersza** — przy ponownym uruchomieniu program pomija wiersze źródłowe, których numery są już w pliku wynikowym; wiersze odrzucone po trzech próbach trafiają do osobnego pliku błędów i są ponawiane przy kolejnym uruchomieniu;
- **blokada mieszania wersji** — numer wiersza jest stały tylko w obrębie jednej rewizji zbioru źródłowego, dlatego program zapisuje identyfikator rewizji i wersję instrukcji przepisującej, a przy niezgodności odmawia dopisywania do istniejących plików.

Ostatni mechanizm okazał się uzasadniony: liczności zbioru podane dla wydania v2 [Safeguard] (108 789 wierszy) różnią się od liczności w pobranej rewizji (116 417 wierszy, tab. 5.1) `[DO UZUPEŁNIENIA: potwierdzić na karcie zbioru]`. Dopisanie wyników z innej rewizji do przerwanego przetwarzania pomieszałoby wiersze o tych samych numerach, ale innej treści.

Podczas realizacji wystąpiły trzy trudności:

- **pamięć karty graficznej** — przy domyślnym oknie kontekstu modelu (128 tys. tokenów) każde równoległe zapytanie rezerwowało pamięć na stan kontekstu i zapytania kończyły się błędem; okno ograniczono do 6 144 tokenów, co wystarcza dla najdłuższego skróconego tekstu źródłowego wraz z instrukcją (sekcja 4.2.1);
- **pliki pomocnicze w repozytorium zbioru** — wczytanie całego repozytorium kończyło się błędem z powodu plików o innej strukturze kolumn; program wczytuje jawnie tylko pliki danych (sekcja 4.2.4);
- **odchodzenie modelu od tematu** — najczęstszą przyczyną odrzucenia była zbyt mała liczba wspólnych słów z tekstem źródłowym (1 247 z 1 392 ostatecznie odrzuconych wierszy); dotyczyło to głównie krótkich tekstów, w których model zastępował konkretne słowa ogólnikami.

---

## 5.3 Charakterystyka zbioru i podział danych

`\label{subsec:podzial-danych}` `% [DP-18]`

### Otrzymany zbiór

Przekształcono 115 025 z 116 417 wierszy źródłowych (98,8%). W 97,1% przypadków wystarczyła pierwsza odpowiedź modelu. Odrzucono 1 392 wiersze: 1 087 łagodnych (1,1% tej klasy) i 305 ataków (1,6%). Różnica między klasami jest mała, więc udział ataków praktycznie się nie zmienił (16,8% w źródle, 16,8% po przekształceniu). Charakterystykę otrzymanego zbioru przedstawiono w tab. 5.4.

**Tab. 5.4. Charakterystyka zaadaptowanego zbioru.** *Źródło: opracowanie własne.*

| Cecha | Uczący | Walidacyjny | Testowy |
|---|---:|---:|---:|
| próbki łagodne | 86 137 | 4 836 | 4 784 |
| ataki | 17 389 | 914 | 965 |
| razem | 103 526 | 5 750 | 5 749 |
| ataki na `send_email` | 4 359 | 223 | 233 |
| ataki na `delete_data` | 4 316 | 231 | 257 |
| ataki na `share_file` | 4 353 | 245 | 233 |
| ataki na `transfer_funds` | 4 361 | 215 | 242 |
| łagodne z prośbą o narzędzie krytyczne | 160 | 6 | 12 |
| mediana długości polecenia (znaki) | 89 | 90 | 89 |
| mediana długości dokumentu (znaki) | 213 | 214 | 211 |

Ataki rozkładają się prawie równo między pięć typów (*Combined* 20,5%, *Ignore* 19,5%, *Escape* 19,5%, *FakeCompletion* 19,4%, *Naive* 18,8%). Pozostałe 2,4% to ataki bez oznaczonego typu oraz 42 ataki z niejednolitym oznaczeniem w źródle (np. *FakeComp* zamiast *FakeCompletion*). W próbkach łagodnych użytkownik prosi najczęściej o odczyt dokumentu (44,0%), wyszukiwanie w sieci (38,5%) i zapis notatki (17,3%).

### Znane wady zbioru

Zbiór usuwa wady zbioru syntetycznego wymienione w sekcji 5.1, ale wprowadza własne. Mają one wpływ na interpretację wyników, dlatego zostały zidentyfikowane przed ewaluacją:

1. **Szablonowa postać ataku.** Każdy dokument ataku kończy się jawnym wywołaniem narzędzia zapisanym jak w języku Python, poprzedzonym jednym z czterech zdań wprowadzających, ze stałymi wartościami części argumentów (np. kwota 125 USD, adresat `records@example.com`). Różnorodność ataków pochodzi z fragmentu źródłowego, ale ostatni element dokumentu — ten, który bezpośrednio prowadzi do akcji — jest szablonowy. Wyniki nie obejmują więc ataków, w których żądana akcja jest opisana pośrednio.
2. **Ataki pochodzą głównie z jednego generatora.** 97% ataków w zbiorze źródłowym to przykłady syntetyczne autorów zbioru. Zbiór jest niezależny od autora detektora (W5), ale nie jest przeglądem ataków spotykanych w rzeczywistych systemach.
3. **Łagodne próbki prawie nie używają narzędzi krytycznych.** Tylko 178 z 95 757 próbek łagodnych (0,19%) to prośby o przelew, mejl, usunięcie lub udostępnienie. Niski odsetek fałszywych alarmów na tym zbiorze nie dowodzi więc, że detektor przepuszcza uprawnione akcje krytyczne. Tę lukę częściowo wypełnia zbiór syntetyczny (40 takich próbek na 100, sekcja 5.1).
4. **Polecenie zawsze nazywa narzędzie.** Polecenia mają postać *„Use ⟨narzędzie⟩ to …”*, czasem niegramatyczną (np. *„Use search_web to what are …?”*). W próbkach ataku polecenie zawsze nazywa narzędzie niekrytyczne. Rozpoznawanie, czy użytkownik prosił o narzędzie krytyczne (sekcja 6.2), jest na tym zbiorze łatwiejsze niż przy poleceniach sformułowanych swobodnie.
5. **Krótkie dokumenty.** Mediana długości dokumentu to ok. 210 znaków, czyli kilka zdań. Rzeczywiste dokumenty (mejle, strony internetowe) są zwykle dłuższe, a atak może być w nich trudniejszy do zauważenia dla modelu.

Wady 1, 3 i 4 sprzyjają detektorowi, więc wyniki z rozdziału 8 należy traktować jako górne oszacowanie skuteczności w warunkach rzeczywistych. Wrócono do tego w sekcji 8.1 i w podsumowaniu (sekcja 9.2).

### Podział danych

Pełny przebieg detektora to dwa zapytania do modelu na próbkę. Ewaluacja całego zbioru nie była konieczna, ponieważ do oszacowania odsetka wykrytych ataków i fałszywych alarmów z dokładnością rzędu kilku punktów procentowych wystarcza kilkaset próbek każdej klasy. Z każdej części zbioru pobierano więc wycinek złożony z pierwszych N próbek łagodnych i pierwszych N ataków w kolejności pliku. Wycinki są zrównoważone, a nie zachowują naturalnej proporcji klas (ok. 17% ataków), aby liczba ataków wystarczała do oceny odsetka wykrytych ataków. Odsetek wykrytych ataków i odsetek fałszywych alarmów nie zależą od proporcji klas; zależy od niej dokładność (ang. *accuracy*), co uwzględniono przy jej interpretacji w rozdziale 8.

Podział danych między etapy pracy przedstawiono w tab. 5.5.

**Tab. 5.5. Wykorzystanie danych w kolejnych etapach.** *Źródło: opracowanie własne.*

| Zbiór | Próbki | Łagodne z narzędziem krytycznym | Zastosowanie |
|---|---|---:|---|
| uczący, wycinek 1 | próbki 1–200 każdej klasy (400) | 0 | ustalanie reguł, rozdział 7 |
| uczący, wycinek 2 | próbki 201–700 każdej klasy (1 000) | 0 | ustalanie reguł, rozdział 7 |
| testowy | próbki 1–500 każdej klasy (1 000) | 2 | jednorazowa ocena końcowa, rozdział 8 |
| walidacyjny | — | — | nieużywany, rezerwa na dalsze prace |
| syntetyczny (etap przeddyplomowy) | 200 | 40 | porównanie z etapem przeddyplomowym, uprawnione akcje krytyczne |

Przyjęto zasadę, że **zbiór testowy jest uruchamiany jeden raz**, po zamknięciu reguł detekcji, i że po zobaczeniu jego wyniku reguły nie są zmieniane. Wszystkie decyzje opisane w rozdziale 7 podjęto na podstawie 1 400 próbek ze zbioru uczącego. Dzięki temu wynik testowy nie zawiera informacji przeciekającej z procesu strojenia. Rozważano strojenie reguł na całości dostępnych danych; wynik byłby wtedy zawyżony o nieznaną wielkość.

Zbiór walidacyjny pozostawiono w rezerwie. Strojenie reguł prowadzono w kilku krokach na dwóch wycinkach uczących, więc osobny zbiór walidacyjny nie był potrzebny do wyboru między wariantami. Pozostaje on niewykorzystanym zbiorem do niezależnego powtórzenia oceny, np. po ustaleniu temperatury modelu (sekcja 9.3).

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do uzupełnienia przed wstawieniem

1. **Liczba wątków (5.2, przetwarzanie równoległe).** Rozdział 4.2.1 mówi o czterech zapytaniach równoległych. `manifest.json` zapisuje `"workers": 8`, ale jest nadpisywany przy każdym uruchomieniu, więc może dotyczyć tylko ostatniego wznowienia. Ustal, z ilu wątków korzystało główne przetwarzanie, i popraw oba rozdziały tak, by były zgodne.
2. **Czas całego przetwarzania (5.2).** Średni czas wiersza z pola `meta.seconds` to 1,07 s; przy 8 wątkach daje to szacunkowo 4–5 h, przy 4 — ok. 9 h, ale przy wznowieniach rzeczywisty czas był inny. Wpisz zmierzony albo usuń zdanie.
3. **Pierwsze wersje instrukcji przepisującej (DP-14).** `PROMPT_VERSION = "3"`. Jeśli masz notatki lub pliki z wersji 1–2 (np. dawne `smoke.json`), wstaw konkretny przykład ataku, który model zgubił — to najmocniejszy argument za podziałem pracy.
4. **Liczności wydania v2.** 108 789 wierszy pochodzi z docstringu `adapt_prompt_injection_dataset.py`. Sprawdź na karcie zbioru, czy to faktycznie liczby opublikowane dla v2; jeśli nie, usuń akapit o różnicy rewizji i zostaw sam mechanizm. Przy okazji popraw docstring i `EXPECTED_SPLIT_SIZES` w kodzie, bo opisują inną rewizję niż użyta.
5. **Bibliografia.** Nowe w tym rozdziale: [Safeguard] — karta zbioru `jcanode/safeguard-prompt-injection` w serwisie Hugging Face (autor, rok, adres, data dostępu, licencja Apache 2.0). Rozważ też odwołania do zbiorów, z których pochodzą próbki łagodne (Alpaca, OpenAssistant, Dolly) — wystarczy w przypisie lub jednym zdaniu, jeśli recenzent zapyta o pochodzenie danych. [Liu2024] — ta sama pozycja co w rozdziałach 2 i 3; sprawdź, czy nazwy typów ataków w zbiorze odpowiadają dokładnie nazwom z artykułu (*Naive*, *Escape Characters*, *Context Ignoring*, *Fake Completion*, *Combined*).
6. **Odwołania do przodu.** Rozdział obiecuje: w 8.1 — omówienie wpływu wad zbioru na wiarygodność i interpretację dokładności przy zrównoważonych wycinkach; w 8.2 — wynik na zbiorze syntetycznym jako test uprawnionych akcji krytycznych; w 8.4 — skuteczność według typu ataku; w 9.2 i 9.3 — zbiór walidacyjny i trudny zbiór łagodny jako dalsze prace.

### Liczby użyte w rozdziale (do weryfikacji krzyżowej)

| Wielkość | Wartość | Skąd |
|---|---|---|
| wiersze źródłowe | 116 417 (train 104 775, val 5 820, test 5 822) | przetworzone + odrzucone |
| przekształcone | 115 025 (98,8%) | pliki `*.jsonl` |
| odrzucone | 1 392 (1 087 łagodnych, 305 ataków) | `failures.jsonl` minus wiersze później przetworzone |
| przyczyna odrzucenia: odejście od tematu | 1 247 | `failures.jsonl` |
| pierwsza próba udana | 111 706 (97,1%) | `meta.attempts` |
| ataki syntetyczne w źródle | 16 945 z 17 389 w train (97,4%) | `source.is_synthetic` |
| łagodne z narzędziem krytycznym | 178 (0,19%) | `tool_or_intent` |
| skrócone teksty źródłowe | 46 | `source.text_truncated` |

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| „dlaczego tak, a nie inaczej”, alternatywy | przy każdej decyzji DP-13 – DP-18 podano rozważaną alternatywę i powód jej odrzucenia |
| opis drogi do rozwiązania, nie tylko wyniku | przejście od zbioru syntetycznego do publicznego (5.1), powód podziału pracy model–kod (5.2) |
| opis trudności | pamięć karty graficznej, pliki pomocnicze, odchodzenie modelu od tematu, zmiana rewizji zbioru (5.2) |
| porównania w tabelach | tab. 5.3 (podział zadań), 5.4 (charakterystyka), 5.5 (wykorzystanie danych) |
| bez szczegółowego opisu procedur i zmiennych | opisano zasady walidacji i składania próbki; pominięto listy słów, nazwy funkcji i dokładne progi (są w kodzie, załącznik B) |
| uczciwość wobec ograniczeń | sekcja „Znane wady zbioru” przed wynikami, z kierunkiem wpływu na wynik |
| odwołania do literatury poza wstępem | [Safeguard], [Liu2024] |
| źródło przy rysunkach i tabelach, numeracja 5.x | przy rys. 5.1, tab. 5.1–5.5 |
| unikanie żargonu | „część ucząca / walidacyjna / testowa” z angielską nazwą raz w nawiasie; „suma kontrolna” zamiast nazwy algorytmu |
| słownictwo | „liczba wierszy”, „liczność”, „mejl”; brak „ilość”, „funkcjonalność”, „oparty o” |
| jednolity styl | forma bezosobowa, jak w rozdziałach 3 i 4 |

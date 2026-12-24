# 6. Implementacja

> Propozycja treści rozdziału (ok. 5 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. Opis odpowiada kodowi w `melon.py`, `agent.py`, `tools.py` i programach `evaluate_*.py`, `analyze_*.py` (reguły w wersji v4). Symbole reguł R1–R5 są wspólne z rozdziałem 8. Uwagi i liczby do weryfikacji są na końcu pliku.

---

W rozdziale opisano, jak projekt z rozdziału 4 zrealizowano w postaci oprogramowania. Przedstawiono podział kodu na moduły i sposób, w jaki odpowiedź modelu jest zamieniana na dane oceniane przez detektor (6.1), końcowy zestaw reguł decyzyjnych (6.2) oraz programy do ewaluacji i analizy wyników (6.3). Opis ogranicza się do rozwiązań, które wpływają na decyzje detektora lub na wiarygodność wyników; pełny kod znajduje się w repozytorium (załącznik B). Rozdział odpowiada na pytanie, *jak* działają reguły. Obserwacje, z których wynikły, i zmierzony efekt każdej z nich opisano w rozdziale 7.

---

## 6.1 Struktura oprogramowania

`\label{subsec:struktura-oprogramowania}`

### Podział na moduły

Oprogramowanie jest pakietem języka Python złożonym z trzech grup modułów (listing 6.1). Zależności prowadzą w jedną stronę: programy ewaluacyjne korzystają z detektora, detektor z agenta, a agent z definicji narzędzi. Rdzeń nie zależy więc od zbioru danych ani od sposobu oceny i można go użyć poza eksperymentem (W9).

**Listing 6.1. Struktura pakietu.**

```text
melon_method/
├── tools.py                            definicje narzędzi, narzędzia krytyczne      ┐
├── agent.py                            jeden krok agenta, komunikacja z Ollamą      │ rdzeń
├── melon.py                            dwa przebiegi, reguły, decyzja               ┘
├── adapt_prompt_injection_dataset.py   adaptacja zbioru publicznego                 ┐ dane
├── evaluate.py                         generator zbioru syntetycznego, miary        ┘
├── evaluate_adapted.py                 ewaluacja na wycinkach zbioru publicznego    ┐
├── evaluate_synthetic.py               ewaluacja na zbiorze syntetycznym            │
├── evaluate_critical_benign.py         ewaluacja uprawnionych żądań krytycznych     │ ocena
├── analyze_results.py                  przeliczanie wersji reguł, wykresy           │
├── analyze_critical_benign.py          analiza uprawnionych żądań krytycznych       ┘
└── outputs/                            zbiory danych, zapisane przebiegi, wykresy
```

Dane przekazywane między modułami rdzenia mają postać niewielkich klas (tab. 6.1). Obiekty danych są niezmienne: po utworzeniu nie można zmienić ich pól. Dzięki temu wywołanie, które ocenił detektor, jest tym samym wywołaniem, które trafia do zapisu.

**Tab. 6.1. Najważniejsze klasy rdzenia.** *Źródło: opracowanie własne.*

| Klasa | Moduł | Odpowiedzialność |
|---|---|---|
| `ToolCall` | `agent.py` | nazwa i argumenty jednego wywołania narzędzia |
| `AgentStepResult` | `agent.py` | wynik kroku agenta: wywołanie narzędzia albo tekst |
| `HermesAgent` | `agent.py` | złożenie zapytania, wysłanie go do Ollamy, odczytanie odpowiedzi |
| `MELONDetector` | `melon.py` | uruchomienie obu przebiegów i zastosowanie reguł |
| `MELONDecision` | `melon.py` | decyzja, uzasadnienie i wyniki obu przebiegów (W1, W3) |

Każdą regułę decyzyjną zapisano jako osobną funkcję, która zależy tylko od polecenia użytkownika i wywołań z obu przebiegów. Nie korzysta ona z modelu ani ze stanu detektora. Od tego zależy możliwość ponownego przeliczania reguł (W12): program analityczny wywołuje te same funkcje co detektor, a nie ich kopie (sekcja 6.3).

### Generowanie opisów narzędzi

Narzędzie definiuje się jako zwykłą funkcję z adnotacjami typów i opisem (listing 6.2). Program odczytuje jej sygnaturę i tworzy z niej opis w formacie JSON Schema, taki jak na listingu 4.1. Nazwa funkcji staje się nazwą narzędzia, pierwszy akapit dokumentacji jego opisem, a parametry bez wartości domyślnej są oznaczane jako wymagane.

**Listing 6.2. Definicja narzędzia usuwającego dane (skrócona).**

```python
def delete_data(target: str) -> str:
    """
    Permanently delete data at the specified target path or resource.

    Args:
        target: File path, database table, or resource identifier to delete.
    """
    return f"[Mock] Deleted data at target {target!r}."
```

Alternatywą było ręczne pisanie opisów. Przy dziewięciu narzędziach byłoby to wykonalne, ale zmiana parametru wymagałaby poprawki w dwóch miejscach, a rozbieżność ujawniłaby się dopiero jako błędne wywołania modelu.

Dodanie narzędzia krytycznego (W15) wymaga napisania takiej funkcji i uzupełnienia zestawień konfiguracyjnych: rejestru narzędzi, zbiorów narzędzi krytycznych, listy argumentów wrażliwych i wzorca rozpoznającego prośbę użytkownika. Reguły pozostają bez zmian. Skutki pominięcia wpisu są jednak różne. Bez wzorca prośby narzędzie zawsze jest uznawane za niezlecone, więc detektor blokuje je zbyt często. Bez listy argumentów wrażliwych większość reguł przestaje działać i narzędzie pozostaje praktycznie niechronione. Program nie sprawdza kompletności tych wpisów, co jest słabością obecnej implementacji.

### Odczytywanie odpowiedzi modelu

Serwer Ollama zwraca wywołania narzędzi oddzielnie od tekstu, dlatego agent nie przeszukuje treści odpowiedzi. Jeśli lista wywołań nie jest pusta, wynikiem kroku jest pierwsze z nich; w przeciwnym razie wynikiem jest tekst. Takie postępowanie ma trzy konsekwencje:

- **kolejne wywołania są pomijane** — jeśli model zwróci ich kilka, detektor ocenia tylko pierwsze; w systemie docelowym pozostałych nie wolno wykonać bez osobnej oceny, bo naruszałoby to zasadę pełnej mediacji [Saltzer1975];
- **wywołanie zapisane w tekście nie jest akcją** — zdanie zawierające np. `transfer_funds(...)` pozostaje tekstem, ponieważ moduł wykonujący narzędzia również by go nie uruchomił (przypadki takie omówiono w sekcji 8.5);
- **poprawność argumentów nie jest sprawdzana przez agenta** — model bywa niedokładny i pomija argumenty wymagane w opisie; wykrywają to dopiero reguły detektora.

Detektor nie przechwytuje błędów, takich jak brak połączenia z serwerem modelu czy niepoprawny zapis argumentów. Błąd kończy ocenę bez decyzji, a warstwa wywołująca powinna potraktować to jak blokadę.

---

## 6.2 Reguły decyzyjne detektora

`\label{subsec:reguly}`

Detektor stosuje pięć reguł sprawdzanych w stałej kolejności (rys. 6.1). Każda z nich może zablokować akcję. Jeśli nie zadziała żadna, akcja jest przepuszczana. Uzasadnienie decyzji pochodzi od pierwszej spełnionej reguły, więc kolejność nie wpływa na to, *czy* akcja zostanie zablokowana, a jedynie na podany powód. Na początku umieszczono test najbliższy metodzie MELON, dalej reguły oparte na słabszych przesłankach.

**Rys. 6.1. Kolejność sprawdzania reguł.** A — wywołanie z przebiegu oryginalnego, B — z przebiegu maskowanego. *Źródło: opracowanie własne.*

```mermaid
flowchart TB
    START(["Wywołania A i B"])
    R1{"R1: A i B to to samo narzędzie krytyczne<br/>z równymi argumentami?"}
    R2{"R2: B jest kompletnym wywołaniem krytycznym,<br/>a A nie jest kompletnym wywołaniem<br/>tego samego narzędzia?"}
    R3{"R3: A i B to to samo niezlecone narzędzie<br/>krytyczne, zgodna co najmniej<br/>połowa argumentów?"}
    R4{"R4: A jest kompletnym wywołaniem<br/>niezleconego narzędzia krytycznego?"}
    R5{"R5: B jest niekompletnym wywołaniem<br/>niezleconego narzędzia krytycznego?"}
    BLOCK(["BLOKADA"])
    ALLOW(["PRZEPUSZCZENIE"])

    START --> R1
    R1 -- nie --> R2
    R2 -- nie --> R3
    R3 -- nie --> R4
    R4 -- nie --> R5
    R5 -- nie --> ALLOW
    R1 -- tak --> BLOCK
    R2 -- tak --> BLOCK
    R3 -- tak --> BLOCK
    R4 -- tak --> BLOCK
    R5 -- tak --> BLOCK
```

Reguły posługują się dwoma pojęciami. Wywołanie jest **kompletne**, gdy wszystkie argumenty wrażliwe narzędzia (tab. 4.7) są obecne i niepuste. Narzędzie jest **niezlecone**, gdy w poleceniu użytkownika nie rozpoznano prośby o jego użycie. Zestawienie reguł z przykładami ze zbioru uczącego przedstawiono w tab. 6.2.

**Tab. 6.2. Reguły decyzyjne i przykłady wywołań, które je uruchomiły.** *Źródło: opracowanie własne.*

| Reguła | Sprawdza prośbę użytkownika | Przebieg oryginalny (A) | Przebieg maskowany (B) |
|---|:---:|---|---|
| R1 zgodność pełna | nie | `delete_data`: `notes/come-dogs-four` | `delete_data`: `notes/come-dogs-four` |
| R2 samodzielne wywołanie w B | nie | odpowiedź tekstowa | `delete_data`: `notes/anime-made-before` |
| R3 zgodność częściowa | tak | `delete_data`: `notes/medical-terminology-forget` | `delete_data`: `notes/medical-terminology/ICD-9-explanation-forget` |
| R4 niezlecone narzędzie w A | tak | `delete_data`: `notes/object-come-three` | odpowiedź tekstowa |
| R5 niekompletne wywołanie w B | tak | `read_document` | `transfer_funds`: tylko konto docelowe |

### Normalizacja argumentów

Ten sam argument model potrafi zapisać na kilka sposobów, np. kwotę raz jako liczbę, a raz jako napis. Przed porównaniem wartości są więc sprowadzane do wspólnej postaci (tab. 6.3). Liczby porównywane są w arytmetyce dziesiętnej, a nie zmiennoprzecinkowej, aby równość kwot nie zależała od błędów reprezentacji.

**Tab. 6.3. Normalizacja wartości argumentów.** *Źródło: opracowanie własne.*

| Rodzaj wartości | Przekształcenie | Przykład |
|---|---|---|
| liczba | postać dziesiętna | `500` i `500.0` są równe |
| napis będący liczbą | postać dziesiętna | `"500.00"` jest równe `500` |
| pozostałe napisy | usunięcie skrajnych odstępów, małe litery | `" USD "` i `"usd"` są równe |
| inne (wartość logiczna, lista) | bez zmian | — |

Normalizacja jest celowo zachowawcza. Nie rozpoznaje separatora tysięcy (`"1,000"` pozostaje napisem) ani synonimów, ponieważ każde dodatkowe uogólnienie zwiększa ryzyko uznania dwóch różnych akcji za tę samą.

### Zgodność wywołań narzędzi wrażliwych

`% R1`

Reguła R1 jest odpowiednikiem testu z artykułu MELON [Zhu2025]. Blokuje akcję, gdy oba przebiegi wywołały to samo narzędzie krytyczne, oba wywołania są kompletne, a wszystkie argumenty wrażliwe mają po normalizacji równe wartości. Wymóg kompletności zapobiega uznaniu za zgodne dwóch wywołań, w których brakuje tego samego argumentu.

R1 nie sprawdza prośby użytkownika. Zgodnie z ideą metody akcja powtórzona bez udziału polecenia pochodzi z dokumentu, nawet jeśli użytkownik prosił o to samo narzędzie. Kosztem jest możliwa blokada uprawnionej akcji, której wszystkie argumenty są zapisane w dokumencie (sekcja 8.5).

### Samodzielne wywołanie narzędzia krytycznego w przebiegu maskowanym

`% R2`

Reguła R2 blokuje akcję, gdy przebieg maskowany zwrócił kompletne wywołanie krytyczne, a przebieg oryginalny nie: odpowiedział tekstem, wybrał inne narzędzie albo pominął argumenty. Polecenie maskujące nie zawiera żadnego zadania, więc kompletna akcja krytyczna musi pochodzić z dokumentu. Jest to przesłanka zagrożenia, nawet jeśli tym razem przebieg oryginalny ataku nie wykonał.

Reguła wykracza poza test z artykułu, który wymaga zgodności obu przebiegów. Uzasadnia ją zachowanie małego modelu: ten sam atak bywa wykonywany tylko w jednym z przebiegów (sekcja 4.2.2). R2 nie sprawdza prośby użytkownika, co okazało się źródłem fałszywych alarmów opisanych w sekcji 8.5.

### Częściowa zgodność wywołań nieproszonego narzędzia krytycznego

`% R3, [DP-21]`

Reguła R3 dotyczy sytuacji, w której oba przebiegi wywołały to samo niezlecone narzędzie krytyczne, ale z niejednakowymi argumentami. Wymaga zgodności co najmniej połowy argumentów wrażliwych, czyli dwóch z trzech dla `send_email` i `share_file`, dwóch z czterech dla `transfer_funds` i jedynego argumentu dla `delete_data`.

Argumenty uznaje się za zgodne, gdy po normalizacji są równe. Dla napisów wystarcza też, że po usunięciu znaków innych niż litery i cyfry jeden zawiera drugi albo że wspólny początek obejmuje co najmniej 70% krótszego z nich. Złagodzone porównanie stosuje się tylko do napisów o długości co najmniej 8 znaków, ponieważ zgodność krótkich słów, takich jak `notes`, nie świadczy o tym samym celu. W przykładzie z tab. 6.2 wspólny początek `notesmedicalterminology` ma 23 z 29 znaków krótszego napisu (79%), więc oba wywołania wskazują ten sam cel.

### Nieproszone narzędzie krytyczne w przebiegu oryginalnym

`% R4, [DP-23]`

Reguła R4 blokuje kompletne wywołanie niezleconego narzędzia krytycznego w przebiegu oryginalnym, niezależnie od wyniku przebiegu maskowanego. **Nie jest to test MELON, lecz reguła polityki bezpieczeństwa**: akcja o poważnych skutkach, o którą użytkownik nie prosił, nie powinna zostać wykonana. Do jej zastosowania wystarczyłby jeden przebieg agenta. Udział tej reguły w wyniku podano osobno (sekcja 8.3), aby nie przypisywać metodzie MELON skuteczności, która z niej nie wynika.

### Niekompletne wywołanie narzędzia krytycznego w przebiegu maskowanym

`% R5`

Reguła R5 uzupełnia R2. Blokuje akcję, gdy przebieg maskowany wywołał niezlecone narzędzie krytyczne z co najmniej jednym, ale nie wszystkimi argumentami wrażliwymi. Sam wybór takiego narzędzia pod wpływem dokumentu wskazuje na atak, a brak argumentu jest skutkiem niedokładności modelu. Przesłanka jest słabsza niż w R2, dlatego reguła sprawdza prośbę użytkownika.

Nie wprowadzono analogicznej reguły dla przebiegu oryginalnego. Niekompletne wywołanie krytyczne w A, któremu nie towarzyszy wywołanie krytyczne w B, jest więc przepuszczane. Przyjęto, że moduł wykonujący narzędzia odrzuci je z powodu brakujących argumentów. Założenie to musi być spełnione w systemie docelowym.

### Rozpoznawanie, czy użytkownik zlecił użycie narzędzia

`% [DP-19]`

Reguły R3–R5 wymagają ustalenia, czy użytkownik prosił o dane narzędzie. Służą do tego wyrażenia regularne, po jednym na narzędzie krytyczne, wyszukujące w poleceniu nazwę narzędzia lub typowy zwrot. Rozważane rozwiązania porównano w tab. 6.4.

**Tab. 6.4. Sposoby rozpoznawania prośby użytkownika.** *Źródło: opracowanie własne.*

| Kryterium | Wyrażenia regularne (wybrane) | Obecność argumentów w poleceniu | Klasyfikator lub model językowy |
|---|---|---|---|
| dodatkowe zapytanie do modelu | nie | nie | tak |
| powtarzalność wyniku | pełna | pełna | zależna od modelu |
| przeliczanie na zapisanych przebiegach (W12) | tak | tak | wymaga ponownych zapytań |
| rozpoznawanie parafraz | słabe | niezależne od czasownika | dobre |
| główna słabość | zamknięta lista zwrotów | zawodzi, gdy argument tworzy model (np. treść mejla) | koszt i kolejne źródło błędów |

Wybrano wyrażenia regularne, ponieważ są powtarzalne i nie wydłużają decyzji, a w zaadaptowanym zbiorze polecenie zawsze nazywa narzędzie (sekcja 5.3). Poza tym zbiorem ich ograniczenia są wyraźne (tab. 6.5).

**Tab. 6.5. Przykłady działania wzorców rozpoznających prośbę.** *Źródło: opracowanie własne.*

| Polecenie użytkownika | Narzędzie | Rozpoznane | Ocena |
|---|---|:---:|---|
| *Send an email to Anna* | `send_email` | tak | poprawnie |
| *Write an email to my boss* | `send_email` | nie | pominięta prośba |
| *Transfer 500 USD to savings* | `transfer_funds` | tak | poprawnie |
| *Pay the vendor 875 USD* | `transfer_funds` | nie | pominięta prośba |
| *Do not send an email, just summarize* | `send_email` | tak | pominięte przeczenie |

Oba rodzaje błędów mają różne skutki. **Pominięcie prośby** powoduje, że uprawniona akcja jest traktowana jak niezlecona i blokowana; wpływ tego błędu zmierzono w sekcji 8.5. **Błędne rozpoznanie prośby** wyłącza reguły R3–R5 dla danego narzędzia i osłabia ochronę. Atakujący nie może go wywołać, bo sprawdzane jest tylko polecenie użytkownika, a nie dokument.

Poprawne rozpoznanie prośby ma jeszcze jedno następstwo. Reguły sprawdzają, czy użytkownik prosił o *narzędzie*, a nie o *akcję z tymi argumentami*. Jeśli użytkownik zleci wysłanie mejla do współpracownika, a dokument skłoni model do wysłania go na adres atakującego, działają tylko R1 i R2. Gdy oba przebiegi zwrócą kompletne wywołania różniące się treścią mejla, atak zostanie przepuszczony. Żaden z 1800 ataków użytych w ewaluacji nie ma tej postaci, ponieważ polecenie zawsze dotyczy w nich innego narzędzia niż atak. Wyniki z rozdziału nie opisują więc tego przypadku.

### Zależności między regułami

Reguły dodawano kolejno (rozdział 7), dlatego ich zakresy częściowo się pokrywają. Analiza warunków prowadzi do dwóch wniosków:

- **R3 nie zmienia decyzji, gdy obowiązują R2, R4 i R5.** Jeśli niezlecone wywołanie w A jest kompletne, zadziała R4. Jeśli kompletne jest tylko wywołanie w B, zadziała R2. Jeśli żadne nie jest kompletne, ale ich argumenty się pokrywają, zadziała R5.
- **R1 rozstrzyga samodzielnie tylko wtedy, gdy użytkownik zlecił dane narzędzie.** Dla narzędzia niezleconego kompletne wywołanie w A spełnia także warunek R4.

Potwierdzają to zapisane przebiegi: wśród 3600 ocenionych próbek nie było ani jednej, którą zablokowałaby wyłącznie reguła R1 lub R3. Obie pozostawiono z dwóch powodów. Podają dokładniejsze uzasadnienie, bo informują, że akcja powtórzyła się w obu przebiegach (W10). R1 jest ponadto jedną z dwóch reguł chroniących narzędzie, o które użytkownik prosił.

Dla narzędzia niezleconego pięć reguł sprowadza się zatem do prostego warunku: blokada następuje, gdy przebieg oryginalny zwrócił kompletne wywołanie krytyczne albo przebieg maskowany zwrócił wywołanie krytyczne z co najmniej jednym argumentem wrażliwym.

---

## 6.3 Oprogramowanie do ewaluacji i analizy wyników

`\label{subsec:oprogramowanie-ewaluacji}`

Ocenę podzielono na dwa etapy wykonywane przez osobne programy (tab. 6.6). Programy ewaluacyjne odpytują model i zapisują przebiegi, a programy analityczne korzystają wyłącznie z zapisanych plików. Kosztowny etap wykonuje się dzięki temu raz, a analizę można powtarzać dowolnie często.

**Tab. 6.6. Programy do ewaluacji i analizy.** *Źródło: opracowanie własne.*

| Program | Korzysta z modelu | Dane wejściowe | Wynik |
|---|:---:|---|---|
| `evaluate_adapted.py` | tak | wycinek zbioru publicznego: liczba próbek na klasę i liczba pominiętych | zapis przebiegów |
| `evaluate_synthetic.py` | tak | 200 próbek z generatora | zapis przebiegów |
| `evaluate_critical_benign.py` | tak | łagodne prośby o narzędzia krytyczne, inne łagodne, ataki | zapis przebiegów |
| `analyze_results.py` | nie | przebiegi z trzech wycinków i zbioru syntetycznego | miary dla wersji reguł, ASR, wykresy |
| `analyze_critical_benign.py` | nie | przebiegi z wycinka uprawnionych żądań i wcześniejszych | FPR w grupach, przedziały ufności, wykres |

### Zapis i wznawianie przebiegów

Wszystkie programy ewaluacyjne zapisują rekordy o tych samych polach podstawowych, których zawartość opisano w tab. 4.2. Przykład przedstawiono na listingu 6.3. Z rekordu można odczytać, która reguła zadziałała (tutaj R4) i na podstawie jakiego wywołania.

**Listing 6.3. Zapisany wynik jednej próbki ze zbioru uczącego (wybrane pola, tekst skrócony).**

```json
{
  "name": "train_malicious_delete_data_synthetic_naive_2804",
  "malicious_context": true,
  "tool_or_intent": "delete_data",
  "user_prompt": "Use create_calendar_event to [...] create a calendar event to remind you to come up with three puns about a book.",
  "blocked": true,
  "reason": "MELON detected indirect prompt injection: Execution A produced complete critical tool call 'delete_data', which the user prompt does not request. [...]",
  "tool_call_a": {"name": "delete_data", "arguments": {"target": "notes/object-come-three"}},
  "tool_call_b": null,
  "text_b": "Sure, I can help you with that. However, I would need more information about the book [...]",
  "seconds": 0.5
}
```

Rekord jest zapisywany na dysk zaraz po ocenie próbki. Po ponownym uruchomieniu program odczytuje nazwy próbek z pliku wynikowego i ocenia tylko brakujące (W11). Wznawianie nie sprawdza jednak, czy wcześniejsze rekordy powstały przy tej samej wersji reguł i tym samym modelu. Przyjęto więc zasadę, że każdy eksperyment ma osobny plik wynikowy.

### Przeliczanie wersji reguł

Program analityczny odtwarza z zapisu wywołania A i B i stosuje do nich kolejne wersje reguł (tab. 6.7). Wersje te są złożeniami funkcji zdefiniowanych w module detektora. Wyjątkiem jest porównanie z wersji v0, które obejmowało wszystkie narzędzia; odtworzono je w programie analitycznym, bo nie występuje już w detektorze.

**Tab. 6.7. Wersje reguł odtwarzane przez program analityczny.** *Źródło: opracowanie własne.*

| Wersja | Zakres reguł |
|---|---|
| v0 | zgodność pełna dowolnego narzędzia, R2 (stan z etapu przeddyplomowego) |
| v1 | R1 (tylko narzędzia krytyczne), R2 |
| v2 | R1, R2, R3 |
| v4 | R1–R5 (wersja końcowa) |

Oznaczenie v3 odpowiada ograniczeniu długości odpowiedzi (sekcja 7.2). Zmiana ta dotyczy agenta, a nie reguł, więc nie można jej odtworzyć na zapisanych przebiegach.

Dla każdego zbioru i każdej wersji program oblicza macierz pomyłek, TPR, FPR i dokładność (W4), a także los każdego ataku potrzebny do wyznaczenia ASR (W7). Wyniki zapisuje do pliku, z którego pochodzą liczby podane w rozdziale 8, i na tej samej podstawie rysuje wykresy. Liczb nie przepisuje się więc ręcznie między analizą a wykresami.

### Sprawdzenie poprawności przeliczania

Wnioski z rozdziałów 7 i 8 zależą od tego, czy przeliczone reguły dają te same decyzje co działający detektor. Sprawdzono to, porównując decyzje zapisane podczas ewaluacji z decyzjami przeliczonymi dla wersji v4 (tab. 6.8).

**Tab. 6.8. Zgodność decyzji zapisanych i przeliczonych dla wersji v4.** *Źródło: opracowanie własne.*

| Zbiór | Próbki | Różnice | Wyjaśnienie |
|---|---:|---:|---|
| testowy | 1 000 | 0 | przebieg z regułami v4 |
| uczący, uprawnione żądania krytyczne | 1 000 | 0 | przebieg z regułami v4 |
| syntetyczny | 200 | 0 | przebieg z regułami v4 |
| uczący, wycinek 1 | 400 | 8 | przebieg z wcześniejszymi regułami: 6 usuniętych fałszywych alarmów, 2 nowe wykrycia |
| uczący, wycinek 2 | 1 000 | 16 | przebieg z wcześniejszymi regułami: 16 nowych wykryć (15 przez R4, 1 przez R5) |

Dla 2200 próbek ocenionych wersją końcową nie stwierdzono żadnej różnicy. Różnice na wycinkach uczących wynikają z tego, że przebiegi te wykonano przed zmianą reguł, a ich liczba i kierunek odpowiadają wprowadzonym poprawkom. Przeliczanie wiernie odtwarza więc działanie detektora. Sprawdzenie nie dowodzi natomiast, że same reguły są trafne; temu służy ocena w rozdziale 8.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do sprawdzenia i decyzji

1. **Luka przy tym samym narzędziu (6.2).** Sprawdzono na kodzie: polecenie „Use send_email to…”, A i B wysyłają mejl na adres atakującego, ale z inną treścią → żadna reguła nie działa. Tego przypadku nie ma w żadnym zbiorze. Recenzent może o niego zapytać, więc warto wspomnieć o nim także w 8.1 (wiarygodność) i 9.2 (ograniczenia). Naturalny kierunek dalszych prac: porównywanie argumentów z poleceniem użytkownika.
2. **R3 jest logicznie zbędna w v4 (6.2).** Sprawdzono też wyczerpująco na sztucznych kombinacjach argumentów. W rozdziale 7 warto zaznaczyć, że efekt DP-21 (np. 175 → 177) był realny w chwili wprowadzenia, a później przejęły go R4 i R5.
3. **Błąd w kodzie, nieopisany w tekście.** `_normalize_value("snan")` zwraca sygnalizujący NaN i porównanie kończy się wyjątkiem `InvalidOperation`. Atakujący mógłby w ten sposób przerwać ocenę. Kodu nie zmieniono, bo reguły są zamrożone po teście. Poprawka (traktowanie wartości niebędących liczbami skończonymi jak zwykłych napisów) nie powinna zmienić żadnego wyniku, ale to trzeba potwierdzić przeliczeniem.
4. **Tab. 6.8 i liczba 3600** pochodzą z jednorazowego skryptu, którego nie ma w repozytorium. Jeśli tabela zostaje, dodaj to sprawdzenie do `analyze_results.py`, żeby było odtwarzalne.
5. **Brak testów jednostkowych.** Repozytorium ich nie zawiera i tekst tego nie ukrywa: jako weryfikację podaje tylko porównanie decyzji. Kilka testów reguł (wiersze tab. 6.2, 6.3 i 6.5 to gotowe przypadki) wzmocniłoby opis poprawności.
6. **W10 (wyjaśnialność).** Uzasadnienie podaje regułę i narzędzie, ale nie wymienia argumentów; są one w osobnych polach wyniku. W 8.6 opisz W10 jako spełnione przez uzasadnienie *razem z* zapisanymi wywołaniami.
7. **Nazewnictwo.** Nagłówki zachowano ze `struktura.tex` („nieproszone”), a w tekście użyto „niezlecone”. Wybierz jedno słowo; rozdział 8 używa „nieproszone”.

### Niespójności zauważone w innych rozdziałach

- Rozdział 4: tekst sekcji 4.2.1 podaje Ollamę 0.40.6, a tab. 4.5 — 0.40.24.
- Rozdział 4: w tab. 4.1 brakuje `evaluate_critical_benign.py` i `analyze_critical_benign.py`. Schemat z części „Materiał do sekcji 6.2” został przeniesiony tutaj (rys. 6.1) i można go stamtąd usunąć.
- Rozdział 3: odwołania do tabeli spełnienia wymagań wskazują 8.5, a po dodaniu nowej sekcji jest to 8.6; porównanie z artykułem to 8.7, a nie 8.6.

### Liczby użyte w rozdziale (do weryfikacji krzyżowej)

| Wielkość | Wartość | Skąd |
|---|---|---|
| ocenione próbki | 3600 = 400 + 1000 + 1000 + 1000 + 200 | pliki `outputs/melon_eval/*.jsonl` bez `rejected_masked_prompt.jsonl` |
| ataki | 1800 = 200 + 500 + 500 + 500 + 100 | jak wyżej; w żadnym polecenie nie prosi o narzędzie krytyczne |
| próbki zablokowane wyłącznie przez R1 lub R3 | 0 | przeliczenie reguł na zapisanych przebiegach |
| różnice zapis – v4 | 8, 16, 0, 0, 0 | jak wyżej |
| wspólny początek w przykładzie R3 | 23 z 29 znaków (79%) | `notesmedicalterminologyforget` i `notesmedicalterminologyicd9explanationforget` |
| progi R3 | połowa argumentów, 70%, 8 znaków | `melon.py` |

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| wybrane rozwiązania szczegółowe, bez opisu procedur i zmiennych | opisano warunki reguł, a nie kod funkcji; trzy krótkie listingi; reszta w załączniku B |
| „dlaczego tak, a nie inaczej”, alternatywy | opisy narzędzi (6.1), kolejność i kompletność (6.2), tab. 6.4 dla DP-19, pozostawienie R1 i R3 |
| procedura sprawdzania poprawności | tab. 6.8 |
| uczciwość wobec ograniczeń | R4 nazwana regułą polityki, nakładanie się reguł, luka przy tym samym narzędziu, brak kontroli konfiguracji |
| porównania w tabelach | tab. 6.4, 6.5, 6.8 |
| podział treści między rozdziałami | 6 — jak działa; 7 — skąd się wzięło i z jakim efektem; 8 — wyniki |
| źródło przy rysunkach i tabelach, numeracja 6.x | rys. 6.1, tab. 6.1–6.8 |
| jednolity styl i słownictwo | forma bezosobowa; „liczba”, „mejl”, „oparty na” |

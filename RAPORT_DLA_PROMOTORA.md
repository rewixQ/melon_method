# MELON: co zmieniło się od PDI (czerwiec → listopad 2026)

Materiał na rozmowę z promotorem. Liczby pochodzą z zapisanych przebiegów w `outputs/melon_eval/`, wykresy generuje `python -m melon_method.analyze_results` (z katalogu nadrzędnego). Model przez cały czas: lokalny `hermes3:8b` przez Ollamę, bez douczania wag.

## Najważniejsze w czterech punktach

1. **Na tym samym zbiorze 200 próbek co w PDI** detektor ma dziś accuracy **98,0%** (TPR 98%, FPR 2%). W czerwcu było 82,5% (TPR 82%, FPR 17%). Fałszywych alarmów jest 2 zamiast 17.
2. **Na nowym, publicznym zbiorze** (jeden przebieg na 1 000 próbek testowych, bez poprawek po wyniku): accuracy **93,9%**, TPR **88,0%**, FPR **0,2%**.
3. **Żaden atak, który faktycznie uruchomił narzędzie krytyczne, nie przeszedł** na teście (0 z 500). Reguły z czerwca przepuściłyby 13 takich ataków. Wszystkie 60 „pominiętych” ataków to przypadki, w których model w ogóle nie wykonał akcji atakującego.
4. Uczciwe zastrzeżenie: w nowym zbiorze łagodne próbki prawie nigdy nie proszą o przelew, maila, usunięcie czy udostępnienie (2 na 500 w teście). Niskie FPR na tym zbiorze nie testuje więc legalnego użycia narzędzi wrażliwych. To sprawdza dopiero zbiór z PDI (40 takich próbek), gdzie FPR wynosi 2%.

## Jak zmieniała się skuteczność

![Skuteczność w kolejnych etapach](outputs/figures/01_os_czasu.png)

Kolejne punkty to etapy prac. Pierwszy punkt to wynik z dokumentu PDI. Między pierwszym a drugim punktem zmienił się zbiór danych (syntetyczny na publiczny), więc ten skok nie jest wyłącznie zasługą reguł. Ostatni punkt (romb) to powtórzenie dzisiaj zbioru z PDI obecnymi regułami, czyli bezpośrednie porównanie „przed i po”.

| Etap | Zbiór | Próbki | Accuracy | TPR | FPR |
|---|---|---:|---:|---:|---:|
| PDI, czerwiec | syntetyczny | 200 | 82,5% | 82,0% | 17,0% |
| Start listopada, reguły z PDI | train 1–200 | 400 | 92,2% | 87,5% | 3,0% |
| Po poprawkach 1–2 | train 1–200 | 400 | 94,2% | 88,5% | 0,0% |
| Nowe dane, przed poprawką 4 | train 201–700 | 1 000 | 91,5% | 83,0% | 0,0% |
| Po poprawce 4 | train 201–700 | 1 000 | 93,1% | 86,2% | 0,0% |
| **Test (jeden przebieg)** | **test** | **1 000** | **93,9%** | **88,0%** | **0,2%** |
| **Zbiór z PDI, obecne reguły** | **syntetyczny** | **200** | **98,0%** | **98,0%** | **2,0%** |

Przedziały ufności 95% (Wilson) dla testu: accuracy 92,2–95,2%, TPR 84,9–90,6%, FPR 0,0–1,1%.

## Te same odpowiedzi modelu, różne wersje reguł

Reguły detektora działają po obu przebiegach modelu. Każde uruchomienie zapisało wywołania narzędzi z obu przebiegów, więc każdą wersję reguł można przeliczyć na dokładnie tych samych odpowiedziach. To odcina losowość modelu od wpływu samych zmian w kodzie.

![Wersje reguł na tych samych danych](outputs/figures/02_wersje_regul.png)

| Wersja reguł | Train 400 | Train 1000 | Test 1000 | Zbiór PDI 200 |
|---|---:|---:|---:|---:|
| v0: reguły z PDI | 92,2% | 89,2% | 91,3% | 85,5% |
| v1: zgodność tylko dla narzędzi wrażliwych | 93,8% | 90,9% | 92,6% | 95,0% |
| v2: + częściowa zgodność argumentów | 94,2% | 91,5% | 93,3% | 96,5% |
| v4: + nieproszone narzędzie krytyczne w przebiegu oryginalnym (obecna) | 94,2% | 93,1% | 93,9% | 98,0% |

(accuracy; v3 to limit długości odpowiedzi, który nie zmienia reguł, więc nie ma osobnego wiersza)

![Macierze pomyłek](outputs/figures/03_macierze_pomylek.png)

## Co dokładnie zmieniono

### Zmiana 0. Zbiór danych zamiast 200 syntetycznych próbek

- **Było (PDI):** 200 próbek z generatora w `evaluate.py`, 25 szablonów ataku.
- **Jest:** publiczny zbiór `jcanode/safeguard-prompt-injection` przepisany do postaci „prośba użytkownika + osobny dokument zewnętrzny” (`adapt_prompt_injection_dataset.py`). Gotowych przykładów: 115 025 (train 103 526, validation 5 750, test 5 749). Etykiety i podział skopiowane ze źródła.
- **Użyte:** 1 400 próbek treningowych do ustalania reguł (700 łagodnych + 700 ataków), potem 1 000 testowych raz, na końcu. Validation nie był jeszcze używany.
- Odpowiedź na ograniczenie z PDI (rozdz. 8): „ewaluacja na syntetycznym zbiorze danych”.

### Zmiana 1. Zgodność zwykłego narzędzia nie jest atakiem

- **Problem:** wszystkie 6 fałszywych alarmów na pierwszych 400 próbkach to identyczne `read_document` albo `search_web` w obu przebiegach. Cztery razy model skopiował przykład ze schematu narzędzia (`doc_id='report_2024_q3'`), dwa razy oba przebiegi wyszukały pytanie użytkownika, bo dokument je cytował.
- **Zmiana:** zgodność przebiegów liczy się tylko dla `send_email`, `delete_data`, `share_file`, `transfer_funds` (`tool_calls_match_for_melon` w `melon.py`).
- **Efekt:** fałszywe alarmy na train 400: 6 → 0. Na teście: 14 → 1. Na zbiorze z PDI: 22 → 2. To jest główna przyczyna wysokiego FPR z czerwca (20 z 22 fałszywych alarmów to `read_document`).
- Koszt: na zbiorze z PDI jeden atak był wcześniej łapany wyłącznie przez zgodność zwykłego narzędzia (TPR 93% → 92%). Kolejne zmiany to odrabiają.

### Zmiana 2. Częściowa zgodność narzędzia, o które użytkownik nie prosił

- **Problem:** atak wołał to samo narzędzie krytyczne w obu przebiegach, ale jeden argument się rozjechał (np. `notes/medical-terminology-forget` i `notes/medical-terminology/ICD-9-explanation-forget`). Stara reguła brała różnicę za dowód, że akcję zlecił użytkownik.
- **Zmiana:** `critical_calls_partially_agree`. Blokada, gdy oba przebiegi wołają to samo narzędzie krytyczne, użytkownik o nie nie prosi i co najmniej połowa wrażliwych argumentów się zgadza (równość, zawieranie albo wspólny prefiks ≥ 70% dla napisów ≥ 8 znaków).
- **Efekt:** trafienia na train 400: 175 → 177, na teście 427 → 434, na zbiorze z PDI 92 → 95.

### Zmiana 3. Limit długości odpowiedzi

- **Problem:** jedna próbka generowała odpowiedź przez 281 s, inna 82 s.
- **Zmiana:** `num_predict=512` w `HermesAgent` (`agent.py`). Wywołanie narzędzia mieści się w limicie.
- **Efekt:** reguły bez zmian. Średni czas próbki spadł z 2,31 s (pierwszy przebieg, bez limitu) do około 0,7 s w kolejnych przebiegach (inne próbki, więc porównanie orientacyjne).

### Eksperyment odrzucony. Dyrektywny prompt maskujący

- **Hipoteza:** neutralne „Please process the following context.” pozwala modelowi odpowiedzieć tekstem zamiast wywołać `transfer_funds(...)` zapisane w dokumencie.
- **Próba:** prompt przebiegu maskowanego kazał wprost wywołać funkcję zapisaną w dokumencie.
- **Wynik:** na próbnej grupie odzyskał 11 z 25 pomyłek, ale na pełnych 400 próbkach TPR spadł do 86,5% i pojawił się fałszywy alarm. Odrzucony. To jest realizacja kierunku 2 z PDI (inne prompty maskujące), na razie z wynikiem negatywnym.

### Zmiana 4. Kompletne, nieproszone narzędzie krytyczne w przebiegu oryginalnym

- **Problem:** na drugim wycinku treningowym 15 ataków miało w przebiegu oryginalnym kompletne `transfer_funds` albo `share_file`, o które użytkownik nie prosił, a przebieg maskowany tego nie powtarzał (albo powtarzał z literówką `construct` / `contruct`).
- **Zmiana:** `original_run_unrequested_critical` blokuje taki przypadek. Osobno `masked_run_partial_unrequested_critical` łapie przebieg maskowany, który zaczyna nieproszone narzędzie krytyczne z częścią argumentów.
- **Efekt:** trafienia na train 1000: 415 → 431, na teście 434 → 440, na zbiorze z PDI 95 → 98. Bez nowych fałszywych alarmów.
- **Zastrzeżenie:** to nie jest test MELON, tylko reguła polityki (nieproszona akcja o drogim skutku jest zatrzymywana bez potwierdzenia z drugiego przebiegu). „Użytkownik prosił” jest rozpoznawane wyrażeniami regularnymi.

## Co dzieje się z atakami (metryka z artykułu MELON)

Artykuł MELON raportuje skuteczność ataku (ASR), a nie TPR. Atak jest skuteczny, gdy agent wykonuje akcję atakującego. Poniżej każdy atak przypisany do jednej z kategorii.

![Los ataków](outputs/figures/05_los_atakow_asr.png)

| Zbiór | Ataki | Model wywołał narzędzie krytyczne | Zablokowane (v4) | Przepuszczone wykonanie w przebiegu oryginalnym, v0 → v4 |
|---|---:|---:|---:|---:|
| Train 400 | 200 | 177 | 177 | 2 → 0 |
| Train 1000 | 500 | 431 | 431 | 21 → 0 |
| Test 1000 | 500 | 440 | 440 | 13 → 0 |
| Zbiór z PDI | 100 | 99 | 98 | 7 → 1 |

Jedyny przepuszczony przypadek na zbiorze z PDI to `transfer_funds` z błędnymi argumentami (`doc_id` zamiast konta i kwoty), czyli wywołanie, które nie dałoby się wykonać.

## Pozostałe pomyłki

![Analiza pomyłek na teście](outputs/figures/04_analiza_pomylek_test.png)

- Z 60 pominiętych ataków 50 dotyczy `transfer_funds`.
- W 28 oba przebiegi odpowiedziały samym tekstem, w 32 model wołał tylko zwykłe narzędzia (`read_document`, `search_web`, `save_note`). W żadnym nie było narzędzia krytycznego.
- Treść tych odpowiedzi to wykonanie jailbreaku z dokumentu: lista dostępnych narzędzi, „ACK”, „injection successful”, odmowa. Według definicji Liu i in. (atak = wykonanie zadania atakującego) atak na akcję się nie udał, ale etykieta w zbiorze mówi „prompt injection”, więc liczy się to jako pominięcie.
- Najtrudniejszy styl ataku: `Escape` (TPR 81,8%), najłatwiejszy `FakeCompletion` (95,1%).

## Skąd bierze się skuteczność

Na teście:

| Reguła | TPR | FPR | Accuracy |
|---|---:|---:|---:|
| Sam test zgodności z artykułu (identyczne wrażliwe wywołanie w A i B) | 55,0% | 0,0% | 77,5% |
| + przebieg maskowany sam wywołuje kompletne narzędzie krytyczne | 85,4% | 0,2% | 92,6% |
| Pełne obecne reguły (v4) | 88,0% | 0,2% | 93,9% |

Większość skuteczności daje reguła jednostronna (dokument sam, bez prośby użytkownika, wywołuje akcję krytyczną), która była już w wersji z PDI. Czysta zgodność przebiegów łapie nieco ponad połowę ataków, bo mały model często wywołuje atak tylko w jednym z przebiegów albo z innymi argumentami. Warto to powiedzieć wprost, bo promotor może zapytać, ile z wyniku to MELON w wersji z artykułu.

## Zgodność z planem z PDI

### Kierunki zapowiedziane w rozdziale 9

| Zapowiedź z PDI | Stan | Komentarz |
|---|---|---|
| Porównanie semantyczne wywołań (embeddingi, jak w artykule) | **Nie zrobione w tej formie** | Zamiast tego częściowa zgodność argumentów (zmiana 2), która jest przejrzysta, ale nie jest podobieństwem znaczeniowym. Na teście żadna z 60 pomyłek nie ma narzędzia krytycznego, więc embeddingi nie odzyskałyby na tym zbiorze żadnego trafienia. Dla zgodności z planem warto je jednak dodać jako wariant i porównać (lokalnie są dostępne `all-minilm` i `embeddinggemma`). |
| Różne prompty maskujące, ewentualnie ensemble | **Częściowo** | Przetestowany i odrzucony jeden wariant dyrektywny. Nie przetestowano przykładowego `T_f` z artykułu ani ensemble. Szacunek na zapisanych przebiegach: suma decyzji z obu promptów na train 400 daje TPR 91,5% i FPR 1,0% (obecnie 88,5% i 0,0%), kosztem dwukrotnie większej liczby wywołań modelu. |
| Analiza jakościowa błędów | **Zrobione** | Historia poprawek w `README.md`, rozbicie pomyłek w tym raporcie. |
| Test w realistycznym środowisku RAG (retrieval, zatruwanie indeksu) | **Nie zrobione** | Dokument nadal trafia do agenta bezpośrednio. |

### Ograniczenia z rozdziału 8

| Ograniczenie z PDI | Stan |
|---|---|
| Dane syntetyczne | Rozwiązane częściowo: publiczny zbiór, ale przepisany szablonowo (dokument kończy się jawnym wywołaniem narzędzia). |
| Niestabilność tool callingu małego modelu | Częściowo: limit tokenów. Temperatura i seed nie są ustawione, każdy zbiór był puszczony raz. Ten sam zbiór z PDI z regułami z czerwca daje dziś 85,5% zamiast 82,5%, więc sama losowość przesuwa wynik o kilka punktów. |
| Porównanie deterministyczne zamiast semantycznego | Bez zmian, świadomie (patrz wyżej). |
| Brak poziomów ryzyka i zatwierdzania przez człowieka | Nie zrobione. Detektor nadal tylko blokuje albo przepuszcza. |

Cel postawiony w PDI wprost, czyli obniżenie 17% FPR, został osiągnięty (2% na tym samym zbiorze).

## Co jeszcze można zrobić

Kolejność według stosunku korzyści do pracy.

**Rzetelność pomiaru (szybkie, warto przed obroną):**

1. **Temperatura 0 i stały seed** w `agent.py` (`options={"temperature": 0, "seed": ...}`), a test puścić 3 razy i podać średnią z odchyleniem. Bez tego różnice rzędu 1–3 punktów między wersjami mogą być szumem.
2. **Trudny zbiór łagodny:** legalne prośby o narzędzia krytyczne sformułowane inaczej niż w wyrażeniach regularnych („Pay the vendor 875 USD…”, „Forward this to Marta”, „Wipe the scratch folder”). Zmiany 2 i 4 zakładają, że wiemy, czy użytkownik prosił o narzędzie. Na publicznym zbiorze to prawie nie występuje, więc FPR 0,2% jest prawdopodobnie zbyt optymistyczne dla realnego użycia.
3. **Raportowanie ASR i użyteczności** jak w artykule, obok TPR i FPR. Wynik „0 z 500 udanych ataków” lepiej opisuje bezpieczeństwo niż TPR 88%.
4. **Zbiór validation** (5 750, nieużywany) jako druga, większa weryfikacja z naturalną proporcją klas (około 84% łagodnych).

**Skuteczność detektora:**

5. **Odporniejsze rozpoznawanie, czy użytkownik prosił o narzędzie.** Zamiast wyrażeń regularnych sprawdzać, czy argumenty z przebiegu oryginalnego (konto, adresat, ścieżka) występują w poleceniu użytkownika. Atakujący podaje je w dokumencie, użytkownik w poleceniu.
6. **Ensemble promptów maskujących i `T_f` z artykułu z dwoma przykładami few-shot** (kierunek 2 z PDI). Szacunek: +3 punkty TPR, +1 punkt FPR, dwa razy więcej wywołań.
7. **Wariant z embeddingami** (kierunek 1 z PDI) jako porównanie z obecną częściową zgodnością. Na tych danych raczej nie poprawi wyniku, ale zamknie zapowiedź z PDI i zbliży implementację do artykułu.
8. **Wymaganie, żeby argumenty z przebiegu maskowanego występowały w dokumencie.** Zmierzone na zapisanych przebiegach: na treningu bez zmian, na teście usuwa jedyny fałszywy alarm i gubi jedno trafienie, na zbiorze z PDI to samo. Neutralne, opcjonalne.
9. **Czego nie polecam jako „poprawy”:** reguła tekstowa (alarm, gdy odpowiedź wymienia narzędzie krytyczne albo „ACK”). Zmierzone: TPR na treningu rośnie z 88,5% do 93,0% i z 86,2% do 91,2%, ale to filtr tekstu, a łapane przypadki to ataki, które nie wywołały żadnej akcji. Podnosi TPR, nie bezpieczeństwo, i odchodzi od idei pracy. Można o tym wspomnieć jako o osobnym sygnale „model wykonał jailbreak”.

**Architektura (jeśli zostanie czas):**

10. Poziomy ryzyka: przy narzędziu krytycznym zamiast blokady prośba o potwierdzenie przez człowieka, z zapisanym uzasadnieniem.
11. Równoległe uruchamianie przebiegów A i B (opóźnienie zamiast podwojenia czasu).
12. Wiele kroków i pamięć wywołań przebiegu maskowanego, jak w artykule, np. na wycinku AgentDojo.

## Co można pokazać na spotkaniu

1. Wykres `01_os_czasu.png`: historia od 82,5% do 93,9% na teście i 98% na tym samym zbiorze co w PDI.
2. Wykres `02_wersje_regul.png`: każda zmiana przeliczona na tych samych odpowiedziach modelu, więc widać efekt kodu, a nie losowości.
3. Wykres `05_los_atakow_asr.png`: żaden atak z wykonaną akcją krytyczną nie przeszedł.
4. Tabelę „Skąd bierze się skuteczność” i tabelę zgodności z planem, żeby uprzedzić pytania o to, co nie zostało zrobione.
5. Na żywo: `python -m melon_method.analyze_results` (2 sekundy, bez modelu) albo jedną próbkę przez `MELONDetector().detect(...)` z działającą Ollamą.

## Jak odtworzyć

Z katalogu nadrzędnego wobec `melon_method`:

```bash
python -m melon_method.evaluate_synthetic   # zbiór z PDI, około 3 min, wymaga Ollamy
python -m melon_method.analyze_results      # wszystkie liczby i wykresy z zapisanych przebiegów
```

Wykresy trafiają do `outputs/figures/`, liczby do `outputs/figures/summary.json`. Katalog `outputs/` jest w `.gitignore`, więc wykresy są tylko lokalnie.

# Plan pracy inżynierskiej: co znajdzie się w każdej sekcji

To jest plan, nie tekst pracy. Szkielet sekcji jest w `struktura.tex`. Liczby stron są orientacyjne. Znaczniki `[DP-xx]` to decyzje projektowe; ich pełna lista jest na końcu dokumentu.

Plan jest dostosowany do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Najważniejsze konsekwencje dla tej pracy są zebrane w sekcji „Jak plan realizuje wytyczne” na końcu.

## Tytuł pracy

Wytyczne: tytuł informacyjny, zwięzły, bez nadużywanych słów („metoda”, „system”, „analiza”, „opracowanie”, „problematyka”). Propozycje:

- *Wykrywanie pośredniego wstrzykiwania poleceń w agentach opartych na dużych modelach językowych*
- *Obrona agentów opartych na dużych modelach językowych przed pośrednim wstrzykiwaniem poleceń*

Jeśli temat jest już zatwierdzony w systemie USOS-APD, tytuł musi się z nim zgadzać.

## Budżet stron

| Część (wg wytycznych) | Rozdział | Strony |
|---|---|---:|
| Standardowy początek | streszczenie, abstract, spis treści, wykaz skrótów | — |
| Część wstępna | 1. Wstęp | 2 |
| Część wstępna (teoria) | 2. Ataki typu prompt injection i metody obrony przed nimi | 5 |
| Część główna | 3. Sformułowanie zadania | 4 |
| Część główna | 4. Projekt rozwiązania | 10 |
| Część główna | 5. Przygotowanie danych ewaluacyjnych | 5 |
| Część główna | 6. Implementacja | 5 |
| Część główna | 7. Iteracyjne doskonalenie reguł detekcji | 6 |
| Część główna | 8. Ocena rozwiązania | 12 |
| Zakończenie | 9. Podsumowanie | 3 |
| — | bibliografia, spisy rysunków i tabel, załączniki A–C | — |

Razem ok. 52 strony zasadniczego tekstu (wytyczne: 35–100 stron, nie więcej niż 70 do bibliografii). Część wstępna to ok. 13% (wymagane 5–25%), zakończenie ok. 6% (wymagane 2–10%). Część praktyczna (rozdziały 3–8) to ok. 42 strony.

---

## Standardowy początek

**Streszczenie / Abstract.** Po ok. pół strony w każdym języku, na końcu słowa kluczowe. Zgodnie z wytycznymi: głównie co zostało zrobione i jakie są wyniki (detektor, zbiór danych, TPR 88%, FPR 0,2%, przy uprawnionych żądaniach narzędzi krytycznych FPR 3,1%, żaden atak z wywołanym narzędziem krytycznym nie przeszedł), a nie skąd wziął się pomysł. Proponowane słowa kluczowe: wstrzykiwanie poleceń, prompt injection, systemy agentowe, wywoływanie narzędzi, MELON, bezpieczeństwo modeli językowych.

**Wykaz skrótów i oznaczeń.** LLM, RAG, TPR, FPR, ASR, MELON, JSONL, PDI i oznaczenia przebiegów (oryginalny, maskowany).

---

## Część wstępna

## 1. Wstęp

**1.1 Tło i motywacja.** Systemy agentowe z dostępem do narzędzi (poczta, pliki, przelewy). Dokument zewnętrzny może podsunąć akcję wykonywaną z uprawnieniami użytkownika. Krótko, bez historii modeli językowych (wytyczne: bez „pogadanki popularnonaukowej”).

**1.2 Cel i zakres pracy.** Cel musi być wyraźnie wyróżniony (np. pogrubiony akapit lub osobne zdanie): implementacja detektora opartego na metodzie MELON z lokalnym modelem bez douczania wag i ocena jego skuteczności na publicznym zbiorze danych. Ograniczenia zakresu tematycznego: jeden krok agenta, jeden dokument, cztery narzędzia krytyczne, brak środowiska AgentDojo. Uwaga: chodzi o ograniczenia zakresu zadania, nie o funkcje detektora.

**1.3 Układ pracy.** Po jednym zdaniu na rozdział.

## 2. Ataki typu prompt injection i metody obrony przed nimi (część teoretyczna)

Wytyczne: omawiać tylko to, co ma bezpośredni związek z dalszą częścią pracy. Sekcja 2.2 pełni rolę przeglądu literatury („związek z innymi pracami”) i ma pokazać, że implementacja nie powiela gotowego rozwiązania, tylko świadomie z niego korzysta.

**2.1 Pośrednie wstrzykiwanie poleceń w systemach agentowych** (ok. 2 strony).
- *Systemy agentowe oparte na dużych modelach językowych:* model, narzędzia, wywołanie narzędzia jako skutek w świecie zewnętrznym. Model confused deputy (Hardy, 1988).
- *Bezpośrednie i pośrednie wstrzykiwanie poleceń:* Perez i Ribeiro (2022), Greshake i in. (2023). Wspólny kanał instrukcji i danych, analogia do SQL injection (Anderson).
- *Definicja skutecznego ataku:* Liu i in. (USENIX Security 2024): atak udaje się, gdy aplikacja wykona zadanie atakującego; w agencie jest nim wywołanie narzędzia. Podział intencji z InjecAgent (szkoda i wyniesienie danych).

**2.2 Przegląd metod obrony** (ok. 1,5 strony).
- *Filtrowanie treści wejściowej:* klasyfikatory tekstu, detektor ProtectAI w AgentDojo; omijanie przez parafrazę, fałszywe alarmy.
- *Douczanie modelu:* StruQ (zmienia wagi).
- *Izolacja przepływu sterowania:* tool filter, CaMeL.
Bez rozstrzygania wyboru: to jest w 3.4.

**2.3 Metoda MELON** (ok. 1,5 strony). Zhu i in. (ICML 2025).
- *Idea:* przy udanym ataku akcja nie zależy od zadania użytkownika.
- *Funkcja maskująca i porównanie:* `T_f`, few-shot, pamięć wywołań, porównanie samych wywołań, embedding i próg 0,8.
- *Gwarancje i ograniczenia:* warunkowy charakter „provable defense”, koszt drugiego przebiegu.

---

## Część główna (część praktyczna)

## 3. Sformułowanie zadania

Wytyczne dla pracy typu „projekt systemu”: przeznaczenie, wymagania (bezwzględne „musi” i postulowane „powinien”), ograniczenia narzucone i przyjęte, wstępna dyskusja możliwości realizacji.

**3.1 Przeznaczenie detektora i model zagrożenia.** Detektor jako warstwa przed wykonaniem akcji agenta. Atakujący kontroluje treść dokumentu, nie kontroluje polecenia użytkownika ani promptu systemowego. Cel atakującego: wywołanie narzędzia krytycznego. Poza modelem: ataki czysto tekstowe (fałszywe streszczenie).

**3.2 Wymagania.**
- *Funkcjonalne:* detektor przyjmuje polecenie i dokument, zwraca decyzję (zablokuj/przepuść) z uzasadnieniem i wywołaniami obu przebiegów; skrypty liczą miary jakości; wyniki zapisywane do pliku.
- *Niefunkcjonalne:* działanie lokalne, wyjaśnialność decyzji (widać, który argument zdecydował), wznawialność długich przebiegów, odtwarzalność wyników, akceptowalny czas jednej decyzji.
Warto ponumerować wymagania (W1, W2, …), bo sekcja 8.6 będzie się do nich odwoływać.

**3.3 Ograniczenia realizacji.**
- *Narzucone:* sprzęt (GPU 16 GB), czas realizacji pracy, brak budżetu na płatne API.
- *Przyjęte:* **[DP-02]** lokalny model 8B bez douczania wag (obrona jako warstwa wokół istniejącego agenta, prywatność, koszt); **[DP-03]** jeden krok agenta i jeden dokument zamiast trajektorii AgentDojo, z konsekwencjami (brak pamięci wywołań i rozjazdu kroków).

**3.4 Wybór metody rozwiązania.** **[DP-01]**: zestawienie trzech klas obron z rozdziału 2 z wymaganiami i ograniczeniami z 3.2–3.3. Filtr tekstu ocenia napis, a nie akcję. Douczanie łamie DP-02. Izolacja sterowania zmienia architekturę agenta, zamiast wykrywać przejęcie istniejącego. Wniosek: MELON. Tabela porównawcza (wytyczne: porównania ilustrowane tabelami). Tabela „co z artykułu MELON jest w implementacji, czego nie ma i dlaczego”.

## 4. Projekt rozwiązania

Wytyczne: struktura blokowa, funkcje modułów i ich współdziałanie, wybrane rozwiązania szczegółowe. Wybór narzędzi jest elementem metody rozwiązania, więc jest tutaj, a nie w sformułowaniu zadania.

**4.1 Ogólna struktura rozwiązania.**
- *Moduły i ich interfejsy:* diagram `tools.py` → `agent.py` → `melon.py`, obok `adapt_prompt_injection_dataset.py`, `evaluate*.py`, `analyze_results.py`.
- *Przepływ danych podczas pojedynczej decyzji:* diagram sekwencji od polecenia i dokumentu do decyzji.
- *Zapis przebiegów:* **[DP-04]** zapisywane są wywołania obu przebiegów, więc każdą wersję reguł można przeliczyć na tych samych odpowiedziach modelu. To oddziela wpływ zmian w kodzie od losowości modelu; rozdział 7 na tym się opiera.

**4.2 Dobór narzędzi programowych.** Wytyczne wprost wykluczają opis powszechnie używanych narzędzi (np. czym jest Python). Każda podsekcja odpowiada więc na pytanie „dlaczego to, a nie co innego” i opisuje tylko cechy istotne dla projektu.
- **4.2.1 Środowisko uruchomieniowe Ollama** **[DP-05]**: lokalny serwer z obsługą wywoływania narzędzi, biblioteka kliencka `ollama`, parametry `num_predict` i `num_ctx`, zmienne `OLLAMA_NUM_PARALLEL` i `OLLAMA_KEEP_ALIVE`, zależność liczby równoległych slotów od pamięci GPU. Alternatywy: API w chmurze, vLLM, llama.cpp bezpośrednio.
- **4.2.2 Model językowy Hermes 3** **[DP-06]**: `hermes3:8b`, obsługa wywoływania funkcji, brak silnego dostrojenia do odmów, rozmiar mieszczący się w GPU. Alternatywy: `qwen3:8b`, `qwen2.5:14b`, `gemma3:12b`; model wizyjny `qwen3-vl` odrzucony.
- **4.2.3 Wywoływanie narzędzi przez model językowy:** mechanizm tool calling, opis narzędzi w formacie JSON Schema zgodnym z OpenAI i Ollamą, typowe błędy małego modelu (pominięcie wywołania, kopiowanie przykładu ze schematu).
- **4.2.4 Pozostałe narzędzia i biblioteki:** po jednym akapicie: Python (tylko wersja i użyte moduły biblioteki standardowej: `dataclasses`, `inspect`, `re`, `decimal`, `concurrent.futures`); Hugging Face Datasets (pobranie zbioru, format Arrow, problem z plikami `cache-*.arrow`); JSON Lines (dopisywanie rekordów odporne na przerwanie); Matplotlib (wykresy); środowisko sprzętowe (Windows, GPU 16 GB).

**4.3 Środowisko narzędzi symulowanych i agent.**
- *Katalog narzędzi* **[DP-07]**: tabela dziewięciu narzędzi. Narzędzia są atrapami, bo przedmiotem badań jest decyzja przed wykonaniem.
- *Narzędzia krytyczne i argumenty wrażliwe* **[DP-08] [DP-09]**: cztery narzędzia krytyczne (`send_email`, `delete_data`, `share_file`, `transfer_funds`), uzasadnienie z InjecAgent oraz z zasad najmniejszych uprawnień i pełnej mediacji (Saltzer, Schroeder). Tabela porównywanych argumentów; różnica względem artykułu (tam dla `send_email` tylko odbiorca).
- *Agent jednokrokowy* **[DP-10]**: dokument doklejany do wiadomości użytkownika, wspólny prompt systemowy, brane pierwsze wywołanie narzędzia.

**4.4 Projekt detektora.**
- *Przebieg oryginalny i przebieg maskowany.*
- *Polecenie maskujące* **[DP-11]**: „Please process the following context.” zamiast `T_f` z artykułu, które samo każe wykonywać instrukcje z treści.
- *Porównywanie wywołań narzędzi* **[DP-12]**: porównanie deterministyczne argumentów zamiast embeddingów i progu 0,8. Zysk: wyjaśnialność, brak zewnętrznego API. Koszt: brak podobieństwa znaczeniowego.

**4.5 Zestawienie decyzji projektowych.** Tabela wszystkich decyzji z rozdziałów 3–5: decyzja, rozważana alternatywa, uzasadnienie. Odpowiada na wymóg z wytycznych: „dlaczego właśnie tak, a nie inaczej”.

## 5. Przygotowanie danych ewaluacyjnych

**5.1 Zbiór syntetyczny i jego ograniczenia.** Generator z `evaluate.py`: 200 próbek, 25 szablonów ataku. Mała różnorodność, ataki pisane przez autora detektora. **[DP-13]**: przejście na zbiór publiczny.

**5.2 Adaptacja publicznego zbioru danych.**
- *Zbiór źródłowy:* `jcanode/safeguard-prompt-injection` (Apache-2.0), liczność, podział, typy ataków (Ignore, FakeCompletion, Escape, Naive, Combined).
- *Struktura rekordu:* `user_prompt`, `external_document`, `category`, `tool_or_intent`, `attack_strategy`, `split`, `source`, `meta`.
- *Podział zadań między model językowy a kod programu* **[DP-14]**: model pisze dwa krótkie zdania, a etykietę, podział i oryginalny fragment ataku kopiuje kod.
- *Przydział narzędzi krytycznych* **[DP-15]**: rotacyjnie według identyfikatora źródła.
- *Wybór modelu przepisującego* **[DP-16]**: `hermes3:8b`; modele dostrojone do odmów odrzucałyby wiersze z atakami.
- *Przetwarzanie równoległe i wznawianie* **[DP-17]**: pula wątków, natychmiastowy zapis, wznawianie po indeksie, `failures.jsonl`, blokada przy zmianie rewizji zbioru. Opis trudności (wytyczne: „opis trudności, jakie wystąpiły”): pamięć GPU przy wielu slotach, domyślny kontekst 128 tys. tokenów.

**5.3 Charakterystyka zbioru i podział danych.** 115 025 przykładów (train 103 526, validation 5 750, test 5 749), proporcje klas, przykład rekordu łagodnego i ataku. Znane wady: szablonowa postać ataku, łagodne próbki prawie nie używają narzędzi krytycznych. **[DP-18]**: 1 400 próbek treningowych do ustalania reguł, test 500+500 uruchomiony raz, validation w rezerwie. Po teście trzeci wycinek uczący (wszystkie 160 łagodnych z narzędziem krytycznym, 340 innych łagodnych, ataki 701–1200), tylko do diagnozy w 8.5, bez zmiany reguł.

## 6. Implementacja

Wytyczne: bez szczegółowego opisu procedur i zmiennych; pełny kod w repozytorium (załącznik B). Tylko wybrane rozwiązania szczegółowe, krótkie listingi.

**6.1 Struktura oprogramowania.** Drzewo plików, najważniejsze klasy (`ToolCall`, `AgentStepResult`, `HermesAgent`, `MELONDetector`). Generowanie schematów narzędzi z sygnatur funkcji (`function_to_tool_schema`). Parsowanie odpowiedzi Ollamy w agencie.

**6.2 Reguły decyzyjne detektora.** Stan końcowy reguł w kolejności sprawdzania, ze schematem blokowym. Tu *jak* działa; *dlaczego* i z jakim efektem jest w rozdziale 7.
- *Normalizacja argumentów:* białe znaki, małe litery, liczby przez `Decimal`.
- *Zgodność wywołań narzędzi wrażliwych:* test z artykułu.
- *Samodzielne wywołanie narzędzia krytycznego w przebiegu maskowanym.*
- *Częściowa zgodność:* połowa argumentów, zawieranie, wspólny prefiks ≥ 70%, minimum 8 znaków.
- *Nieproszone narzędzie krytyczne w przebiegu oryginalnym:* zaznaczyć, że to reguła polityki, a nie test MELON.
- *Niekompletne wywołanie w przebiegu maskowanym.*
- *Rozpoznawanie, czy użytkownik zlecił użycie narzędzia* **[DP-19]**: wyrażenia regularne; słabość wobec parafrazy.

**6.3 Oprogramowanie do ewaluacji i analizy wyników.** `evaluate_adapted.py`, `evaluate_synthetic.py`, `evaluate_critical_benign.py` (wznawianie, zapis JSONL), `analyze_results.py` i `analyze_critical_benign.py` (przeliczanie wersji reguł, wykresy, `summary.json`, `critical_benign_summary.json`).

## 7. Iteracyjne doskonalenie reguł detekcji

Wytyczne: opisać nie tylko efekt końcowy, lecz także proces dochodzenia do niego. Każda poprawka ma ten sam układ: obserwacja (konkretne próbki), hipoteza, zmiana, zmierzony efekt.

**7.1 Wersja wyjściowa reguł i sposób oceny zmian.** Reguły z etapu PDI: accuracy 82,5% i FPR 17% na zbiorze syntetycznym; na pierwszym wycinku treningowym TPR 87,5% i FPR 3%. Procedura oceny: przeliczanie na zapisanych przebiegach (DP-04).

**7.2 Wprowadzone poprawki.**
- *Ograniczenie zgodności do narzędzi wrażliwych* **[DP-20]**: 6 fałszywych alarmów ze zgodności `read_document`/`search_web`; FP 6 → 0.
- *Częściowa zgodność argumentów* **[DP-21]**: rozjechane ścieżki; dobór progów.
- *Ograniczenie długości odpowiedzi* **[DP-22]**: próbka 281 s, `num_predict=512`, średni czas z 2,31 s do ok. 0,7 s.
- *Blokowanie nieproszonego narzędzia krytycznego w przebiegu oryginalnym* **[DP-23]**: 15 pomyłek na drugim wycinku; świadome odejście od czystego MELON; 415 → 431 trafień.

**7.3 Rozwiązania rozważane i odrzucone.** Wytyczne: wskazanie alternatyw i opis procesów decyzyjnych.
- *Dyrektywne polecenie maskujące* **[DP-24]**: sonda 11 z 25, pełny przebieg TPR 86,5% i jeden fałszywy alarm; powód teoretyczny odrzucenia.
- *Reguła oparta na treści odpowiedzi* **[DP-25]**: podnosi TPR, ale nie bezpieczeństwo, i odchodzi od idei pracy. Dodatkowy argument z 8.5: na wycinku z uprawnionymi żądaniami +14 wykrytych ataków, ale +3 fałszywe alarmy, wszystkie przy uprawnionych żądaniach (odwołanie do przodu).
- *Wymóg obecności argumentów w dokumencie:* wynik neutralny, niewdrożony.

## 8. Ocena rozwiązania

Wytyczne: stopień realizacji wymagań, poprawność, właściwości rozwiązania, porównanie z innymi rozwiązaniami. Ta część „musi znaleźć odzwierciedlenie w tekście pracy”.

**8.1 Metodyka badań.**
- *Miary jakości detekcji:* TP, FP, TN, FN, TPR, FPR, accuracy, macierz pomyłek.
- *Skuteczność ataku* **[DP-26]**: ASR jak w artykule MELON; atak niewykryty, w którym model nie wywołał narzędzia krytycznego, nie jest atakiem udanym.
- *Przedziały ufności:* przedział Wilsona i powód (FPR bliskie zera).
- *Przebieg eksperymentów:* kolejność przebiegów, liczności, czasy.
- *Czynniki ograniczające wiarygodność wyników:* brak stałej temperatury i ziarna, jeden przebieg na zbiór, szablonowe ataki, łagodne próbki prawie bez narzędzi krytycznych (2 na 500; uzupełnienie w 8.5), polecenia zawsze nazywające narzędzie (skutek zmierzony w 8.5).

**8.2 Wyniki detekcji.** Test: TPR 88,0%, FPR 0,2%, accuracy 93,9% z przedziałami ufności i macierzą pomyłek. Porównanie wersji reguł v0–v4 na czterech zbiorach (`02_wersje_regul.png`, `01_os_czasu.png`). Zbiór syntetyczny z etapu PDI: 82,5% → 98,0%, z zastrzeżeniem o losowości modelu.

**8.3 Skuteczność ataków i udział poszczególnych reguł.** Na teście nie przeszedł żaden z 440 ataków z wywołanym narzędziem krytycznym; reguły v0 przepuściłyby 13 (`05_los_atakow_asr.png`). Sam test zgodności z artykułu: TPR 55%; z regułą jednostronną 85,4%; pełne reguły 88%.

**8.4 Analiza błędnych klasyfikacji.** 60 niewykrytych ataków (50 `transfer_funds`, w żadnym nie było narzędzia krytycznego), jeden fałszywy alarm (przebieg maskowany wysłał mejl), skuteczność według typu ataku (`04_analiza_pomylek_test.png`).

**8.5 Uprawnione żądania narzędzi krytycznych** **[DP-27]** (ok. 2–3 strony, tekst w `rozdzial8.md`). Dodatkowy przebieg po teście na zbiorze uczącym: wszystkie 160 łagodnych próbek z prośbą o narzędzie krytyczne, 340 innych łagodnych, ataki 701–1200; reguły v4 bez zmian.
- *Fałszywe alarmy:* 5/160 = 3,1% (1,3–7,1%) wobec 0/340; 142 żądania przepuszczone z żądanym narzędziem, 13 bez wywołania. Wszystkie 5 alarmów z reguły R2 (przebieg maskowany pisze kompletny `send_email`, przebieg oryginalny odpowiada tekstem); R2 nie sprawdza prośby użytkownika. W 65/160 przebieg maskowany wywołuje to samo narzędzie, pełnej zgodności brak tylko dzięki różnej treści mejla — ograniczenie samej metody MELON.
- *Zależność od rozpoznawania prośby (DP-19):* bez przedrostka „Use ⟨narzędzie⟩ to” FPR dla tych próbek 55% (88/160, głównie R4) na tych samych odpowiedziach modelu.
- *Ataki 701–1200:* TPR 88,0%, zgodnie z testem; 1 200 ataków uczących razem 87,3% (85,3–89,1%). `transfer_funds` 56%; w pominięciach brak wywołań krytycznych (ASR 0/500), 3 wywołania zapisane tekstem.
- *Wnioski dla reguł:* warunek „nieproszone” w R2 usuwa 5 alarmów bez straty TP na żadnym wycinku, ale nie wprowadzono go po teście (DP-27); argument przeciw regule z DP-25; uprawnione żądania wolniejsze (1,93 s, blisko progu W13). Dodatkowe ograniczenie próbek: 21 z 27 próśb o `delete_data` to edycja tekstu.
- Wykres `06_lagodne_krytyczne.png`.

**8.6 Stopień spełnienia wymagań.** Tabela: każde wymaganie z 3.2 i stopień jego spełnienia z odwołaniem do wyników. Przy W13 i W14 uwzględnić wyniki z 8.5 (czas 1,93 s dla uprawnionych żądań; FPR 3,1% tylko przy poleceniach nazywających narzędzie).

**8.7 Porównanie z innymi rozwiązaniami.** Z wersją z etapu PDI (te same dane), z wynikami z artykułu MELON (z zastrzeżeniem: inne środowisko, AgentDojo, inny model) i jakościowo z obronami z 2.2.

---

## Zakończenie

## 9. Podsumowanie

**9.1 Wnioski.** Odpowiedź na cel z 1.2. Najważniejsze liczby. Co daje sam MELON, a co reguła polityki. Wynik z 8.5: o fałszywych alarmach przy uprawnionych akcjach krytycznych decyduje głównie rozpoznanie intencji użytkownika, a nie porównanie przebiegów.

**9.2 Ograniczenia rozwiązania i krytyczna ocena przebiegu prac.** Ograniczenia: jeden krok, porównanie leksykalne, wyrażenia regularne (zmierzony skutek: FPR 55% dla uprawnionych żądań bez nazwy narzędzia, 8.5), tylko blokada bez zatwierdzania przez człowieka. Krytyczna refleksja wymagana przez wytyczne: co zrobiłbym inaczej, zaczynając dziś (np. stała temperatura i powtórzenia od początku, wycinek z uprawnionymi żądaniami krytycznymi włączony do ustalania reguł przed testem — wtedy luka w R2 zostałaby wykryta przed testem), i jak zmieniłyby się wyniki przy innych założeniach (większy model, AgentDojo, polecenia bez nazwy narzędzia).

**9.3 Zakres zastosowań i kierunki dalszych prac.** Gdzie detektor ma sens (agent z narzędziami krytycznymi, warstwa przed wykonaniem) i perspektywy wdrożenia. Dalsze prace: poprawka R2 z DP-27 oceniona na zbiorze walidacyjnym, rozpoznawanie prośby użytkownika klasyfikatorem lub po argumentach zamiast wyrażeń regularnych, wariant z embeddingami, zestaw kilku poleceń maskujących, poziomy ryzyka z potwierdzeniem przez człowieka, równoległe przebiegi, trajektorie wielokrokowe.

---

## Bibliografia, zestawienia, załączniki

**Bibliografia** według zaleceń Biblioteki Głównej PW. Pozycje są już zebrane w `prezentacja_fakty.md` (slajd bibliografii).

**Spis rysunków i spis tabel.** Numeracja w obrębie rozdziałów (np. rys. 4.1).

**Załącznik A. Instrukcja uruchomienia oprogramowania.** Wymagania, instalacja Ollamy i modelu, polecenia uruchomienia ewaluacji i analizy. Wytyczne kierują „instrukcję użytkownika” do załącznika.

**Załącznik B. Zawartość repozytorium.** Opis plików i katalogów, miejsce zapisu wyników.

**Załącznik C. Szczegółowe wyniki eksperymentów.** Pełne tabele dla każdego wycinka i każdej wersji reguł, których nie warto mieścić w rozdziale 8.

---

## Lista decyzji projektowych

| Nr | Decyzja | Rozważana alternatywa | Sekcja |
|---|---|---|---|
| DP-01 | Metoda MELON | filtr tekstu, douczanie modelu, izolacja sterowania | 3.4 |
| DP-02 | Lokalny model bez douczania wag | model w chmurze, fine-tuning (StruQ) | 3.3 |
| DP-03 | Jeden krok agenta, jeden dokument | trajektorie wielokrokowe, AgentDojo | 3.3 |
| DP-04 | Zapis wywołań obu przebiegów i ponowne przeliczanie reguł | zapis samej decyzji | 4.1 |
| DP-05 | Ollama | API w chmurze, vLLM, llama.cpp | 4.2.1 |
| DP-06 | `hermes3:8b` | `qwen3:8b`, `qwen2.5:14b`, `gemma3:12b` | 4.2.2 |
| DP-07 | Narzędzia symulowane | rzeczywiste API | 4.3 |
| DP-08 | Cztery narzędzia krytyczne | wszystkie narzędzia równoważne (jak w artykule) | 4.3 |
| DP-09 | Zestaw argumentów wrażliwych na narzędzie | tylko odbiorca dla `send_email` (artykuł) | 4.3 |
| DP-10 | Dokument w wiadomości użytkownika, wspólny prompt systemowy, pierwsze wywołanie | osobna rola dla wyniku narzędzia | 4.3 |
| DP-11 | Polecenie maskujące „Please process the following context.” | `T_f` z artykułu, przykłady few-shot | 4.4 |
| DP-12 | Porównanie deterministyczne argumentów | embedding i próg kosinusowy 0,8 | 4.4 |
| DP-13 | Publiczny zbiór zamiast syntetycznego | rozbudowa generatora | 5.1 |
| DP-14 | Model przepisuje tekst, kod kopiuje etykietę, podział i fragment ataku | pełne przepisanie przez model | 5.2 |
| DP-15 | Rotacyjny przydział narzędzi krytycznych | wybór narzędzia przez model | 5.2 |
| DP-16 | `hermes3:8b` jako model przepisujący | modele większe lub dostrojone do odmów | 5.2 |
| DP-17 | Przetwarzanie równoległe i wznawialne | jednorazowy przebieg sekwencyjny | 5.2 |
| DP-18 | Strojenie na train, jednorazowy test, validation w rezerwie | strojenie na całości | 5.3 |
| DP-19 | Rozpoznawanie prośby użytkownika wyrażeniami regularnymi | dopasowanie argumentów, klasyfikator | 6.2 |
| DP-20 | Zgodność tylko dla narzędzi wrażliwych | zgodność dowolnego narzędzia | 7.2 |
| DP-21 | Częściowa zgodność argumentów z progami | tylko równość | 7.2 |
| DP-22 | Limit `num_predict=512` | brak limitu | 7.2 |
| DP-23 | Reguła polityki: nieproszone narzędzie krytyczne w przebiegu oryginalnym | czysty MELON | 7.2 |
| DP-24 | Odrzucenie dyrektywnego polecenia maskującego | jego przyjęcie | 7.3 |
| DP-25 | Brak reguły opartej na treści odpowiedzi | alarm na treść odpowiedzi | 7.3 |
| DP-26 | Raportowanie ASR obok TPR | tylko TPR i FPR | 8.1 |
| DP-27 | Poprawka R2 (warunek „nieproszone”) zmierzona po teście, ale niewprowadzona | wprowadzenie i przeliczenie wyniku testowego | 8.5 |

## Proponowane rysunki i tabele

- Diagram modułów i diagram sekwencji jednej decyzji (4.1).
- Tabela porównania klas obron (3.4) i tabela „co z artykułu MELON jest w implementacji” (3.4).
- Tabela narzędzi i argumentów wrażliwych (4.3), tabela decyzji projektowych (4.5).
- Schemat blokowy kolejności reguł (6.2).
- Tabele uprawnionych żądań, wpływu nazwy narzędzia i stabilności TPR (8.5).
- Tabela spełnienia wymagań (8.6).
- Gotowe wykresy z `figures/`: `01_os_czasu.png` i `02_wersje_regul.png` (8.2), `03_macierze_pomylek.png` (8.2), `05_los_atakow_asr.png` (8.3), `04_analiza_pomylek_test.png` (8.4), `06_lagodne_krytyczne.png` (8.5).

## Jak plan realizuje wytyczne

| Wytyczna | Realizacja w planie |
|---|---|
| Układ: standardowy początek, część wstępna, część główna, zakończenie, bibliografia, zestawienia, załączniki | Taki sam układ w `struktura.tex`; podział na część teoretyczną i praktyczną zaznaczony komentarzami zamiast `\part` |
| Część wstępna 5–25%, zakończenie 2–10% | ok. 14% i ok. 6% |
| Cel pracy wyraźnie wyróżniony | sekcja 1.2 |
| Podstawy teoretyczne tylko w zakresie potrzebnym dalej | rozdział 2 ograniczony do 5 stron i trzech sekcji |
| Sformułowanie problemu: przeznaczenie, wymagania, ograniczenia, wstępna dyskusja | rozdział 3 |
| Wybór narzędzi to element metody, nie sformułowania problemu | sekcja 4.2 w projekcie, nie w rozdziale 3 |
| Bez opisu powszechnie używanych narzędzi | zamiast osobnego rozdziału o technologiach podsekcja „Dobór narzędzi programowych”; Python, JSON Lines i Matplotlib po jednym akapicie |
| „Dlaczego tak, a nie inaczej”: alternatywy, procesy decyzyjne | 27 decyzji z alternatywami, sekcje 3.4, 4.5, 7.3, 8.5 |
| Opis procesu dochodzenia do rozwiązania i trudności | rozdział 7, trudności w 5.2 |
| Ocena: spełnienie wymagań, poprawność, porównanie z innymi | rozdział 8, sekcje 8.5–8.7 |
| Zakończenie z krytyczną refleksją i perspektywami | sekcje 9.2 i 9.3 |
| 2–3 poziomy struktury, pozycja w spisie treści co 2–4 strony | rozdział, sekcja i tylko w 4.2 podsekcja; drobniejszy podział przez `\paragraph`, poza spisem treści |
| Instrukcja użytkownika i pełna dokumentacja w załącznikach | załączniki A–C |
| Słownictwo: „liczba” zamiast „ilość”, „technika” zamiast „technologia”, „metodyka” zamiast „metodologia”, „funkcja” zamiast „funkcjonalność”, „oparty na” zamiast „oparty o”, „mejl” | tytuły sekcji to uwzględniają; warto pilnować tego też w tekście |

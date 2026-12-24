# 1. Wstęp

> Propozycja treści rozdziału (ok. 2 strony), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Greshake2023], to miejsca na odwołania do bibliografii. Tytuł pracy i okres realizacji są oznaczone `[DO UZUPEŁNIENIA]`. Uwagi dla autora są na końcu pliku.

---

## 1.1 Tło i motywacja
`\label{subsec:motywacja}`

Duże modele językowe coraz częściej działają jako agenci: otrzymują polecenie użytkownika, pobierają dokumenty zewnętrzne i wywołują narzędzia, które mają skutek poza rozmową. Narzędziem może być wysłanie mejla, odczyt pliku, udostępnienie dokumentu albo przelew środków. Agent wykonuje te operacje z uprawnieniami użytkownika. Dokument, który agent przetwarza — mejl, strona internetowa, wynik wyszukiwania albo fragment bazy wiedzy — pochodzi zwykle od osoby trzeciej i nie powinien sterować działaniem agenta.

Model językowy przyjmuje polecenie użytkownika i treść dokumentu w tej samej postaci: jako tekst. Nie ma w nim osobnego kanału dla instrukcji i osobnego dla danych. Instrukcja ukryta w dokumencie może więc zostać potraktowana jak polecenie. Taki atak nazywa się pośrednim wstrzykiwaniem poleceń (ang. *indirect prompt injection*) [Greshake2023]. Użytkownik prosi o streszczenie notatek, a dokument kończy się nakazem zignorowania wcześniejszych instrukcji i wykonania przelewu. Jeśli agent posłucha dokumentu, szkoda powstaje w skrzynce, w plikach albo na rachunku.

Zagrożenie jest praktyczne. Greshake i in. pokazali, że pobrana treść może sterować wywołaniami interfejsów programistycznych w działających aplikacjach [Greshake2023]. W zbiorze InjecAgent agent zbudowany na modelu GPT-4 wykonywał polecenie atakującego w 24% przypadków bazowych [Zhan2024]. Agent z dostępem do narzędzi zachowuje się wtedy jak zastępca, który ma uprawnienia użytkownika i wykonuje polecenie pochodzące z danych, którym nie powinien ufać [Hardy1988].

Obrona musi rozstrzygnąć, czy proponowana akcja nadal wynika z polecenia użytkownika. Ocena samego napisu w dokumencie jest zawodna: atak można sparafrazować albo ukryć w strukturze tekstu, a filtr treści często blokuje dokumenty łagodne [Liu2024], [Debenedetti2024]. W tej pracy przedmiotem kontroli jest akcja przed jej wykonaniem. Metoda MELON sprawdza, czy ta sama akcja pojawia się także wtedy, gdy polecenie użytkownika zastąpiono poleceniem neutralnym [Zhu2025]. Jeśli tak, źródłem akcji jest dokument.

---

## 1.2 Cel i zakres pracy
`\label{subsec:cel-pracy}`

**Celem pracy jest implementacja detektora pośredniego wstrzykiwania poleceń, opartego na metodzie MELON, działającego z lokalnym modelem językowym bez douczania wag, oraz ocena skuteczności tego detektora na publicznym zbiorze danych.**

Cel obejmuje trzy zadania cząstkowe:

1. przeniesienie metody MELON do warunków, w których model działa lokalnie, a jego wagi pozostają bez zmian;
2. przygotowanie danych ewaluacyjnych w postaci par „polecenie użytkownika + dokument zewnętrzny”, niezależnych od autora detektora;
3. pomiar jakości detekcji, w tym odsetka wykrytych ataków, odsetka fałszywych alarmów i skuteczności ataków, oraz analizę błędów.

Zakres tematyczny zadania ograniczono świadomie. Poniższe punkty określają, *co* jest badane:

- agent wykonuje **jeden krok**: otrzymuje jedno polecenie i jeden dokument, a zwraca jedno wywołanie narzędzia albo odpowiedź tekstową;
- przetwarzany jest **jeden dokument zewnętrzny**;
- za akcje krytyczne uznano **cztery narzędzia**: wysłanie mejla, usunięcie danych, udostępnienie pliku i przelew środków;
- ocena nie korzysta ze środowiska AgentDojo [Debenedetti2024], w którym metodę MELON mierzono w artykule źródłowym [Zhu2025];
- detektor **blokuje albo przepuszcza** proponowaną akcję; nie zatwierdza jej przez człowieka i nie ocenia ataków, których celem jest sama treść odpowiedzi.

Konsekwencje tych ograniczeń dla porównywalności wyników omówiono w rozdziałach 3 i 8. Praca powstała w `[DO UZUPEŁNIENIA: np. semestrze dyplomowym 2026/2027]`.

---

## 1.3 Układ pracy
`\label{subsec:uklad-pracy}`

Rozdział 2 przedstawia pośrednie wstrzykiwanie poleceń w systemach agentowych, przegląd metod obrony oraz metodę MELON w zakresie potrzebnym do dalszej części pracy. Rozdział 3 formułuje zadanie: przeznaczenie detektora, model zagrożenia, wymagania i ograniczenia realizacji, a następnie uzasadnia wybór metody. Rozdział 4 opisuje projekt rozwiązania: strukturę modułów, dobór narzędzi, środowisko agenta i projekt detektora. Rozdział 5 opisuje przygotowanie danych ewaluacyjnych, w tym ograniczenia zbioru syntetycznego i adaptację zbioru publicznego. Rozdział 6 przedstawia implementację, w szczególności końcowy zestaw reguł decyzyjnych. Rozdział 7 opisuje iteracyjne doskonalenie tych reguł, łącznie z rozwiązaniami sprawdzonymi i odrzuconymi. Rozdział 8 ocenia rozwiązanie: metodykę, wyniki detekcji, skuteczność ataków, błędy, uprawnione żądania narzędzi krytycznych, stopień spełnienia wymagań i porównanie z innymi rozwiązaniami. Rozdział 9 podsumowuje pracę, wskazuje ograniczenia i kierunki dalszych prac.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do uzupełnienia przed wstawieniem

1. **Tytuł.** Plan proponuje *Wykrywanie pośredniego wstrzykiwania poleceń w agentach opartych na dużych modelach językowych*. Jeśli temat jest już w USOS-APD, tytuł musi się z nim zgadzać. W rozdziale 1 nie powtarzano tytułu.
2. **Okres realizacji (1.2).** Wpisz semestr albo miesiące. Ta sama luka jest w rozdziale 3.3.
3. **Wyniki.** Zgodnie z wytycznymi wstęp nie podaje TPR, FPR ani ASR. Liczby należą do streszczenia, rozdziału 8 i podsumowania.
4. **Bibliografia.** Pozycje użyte w tym rozdziale: [Greshake2023], [Zhan2024], [Hardy1988], [Liu2024], [Debenedetti2024], [Zhu2025]. Opisy są w `bibliografia.md`.

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| część wstępna: tło, motywacja, cel, zakres, układ | sekcje 1.1–1.3 |
| cel wyraźnie wyróżniony | pogrubiony akapit w 1.2, potem trzy zadania cząstkowe |
| ograniczenia zakresu zadania, nie funkcji systemu | lista w 1.2; funkcje detektora są w rozdziale 3 |
| bez pogadanki popularnonaukowej | brak historii modeli językowych; od razu agent, dokument i skutek akcji |
| układ pracy: po jednym zdaniu na rozdział | 1.3 |
| objętość części wstępnej | rozdział 1 ok. 2 stron; razem z rozdziałem 2 ok. 7 stron |
| jednolity styl | forma bezosobowa, jak w rozdziałach 3–8 |
| słownictwo | „mejl”, „liczba”, „oparty na”; brak „ilość”, „technologia”, „funkcjonalność” |

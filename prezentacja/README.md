# Prezentacja seminaryjna – tekst do wygłoszenia

Plik `MELON_seminarium.pptx` generuje skrypt `build_slides.py` (`python build_slides.py`). Podgląd PNG i PDF tworzy `render.ps1` (wymaga zainstalowanego PowerPointa).

Każda sekcja poniżej odpowiada jednemu slajdowi i zawiera:

- **Tekst** – co powiedzieć, w kolejności, w jakiej treść pojawia się na slajdzie,
- **Dane w zapasie** – liczby i szczegóły, których nie ma na slajdzie, a które przydają się przy pytaniach,
- **Źródła** – prace, na których opiera się slajd.

Łączny czas: około 15–18 minut. Wszystkie liczby pochodzą z prac wymienionych na slajdzie 14 oraz z pliku `prezentacja_fakty.md`. Wyniki testu na zbiorze testowym nie są przedstawiane, ponieważ test jest dopiero zaplanowany.

---

## Slajd 1. Tytuł (ok. 20 s)

**Tekst**

Tematem pracy jest wykrywanie ataków typu indirect prompt injection w agentach opartych na dużych modelach językowych za pomocą metody MELON. Prezentacja obejmuje część teoretyczną: tło problemu, przegląd literatury, opis metody i jej modyfikacji, źródło danych oraz plan testów.

---

## Slajd 2. Plan prezentacji (ok. 20 s)

**Tekst**

Prezentacja składa się z sześciu części. Na początku przedstawiony zostanie sam problem prompt injection, następnie ataki i obrony opisane w literaturze. Dalej cel pracy, idea metody MELON i zmiany wprowadzone w implementacji. Na końcu źródło danych, plan testów oraz ograniczenia metody.

---

## Slajd 3. Prompt injection jako problem bezpieczeństwa (ok. 1,5 min)

**Tekst**

Prompt injection zajmuje pierwszą pozycję, oznaczoną jako LLM01, na liście zagrożeń OWASP dla aplikacji wykorzystujących modele językowe. Ważniejsze od samego rankingu jest jednak to, skąd ten problem się bierze.

Model językowy otrzymuje wszystko jako jeden ciąg tekstu: instrukcje systemowe, polecenie użytkownika i dane z zewnątrz, na przykład treść strony czy wiadomości e-mail. W tym ciągu nie istnieje żaden mechanizm, który oznaczałby, które fragmenty są poleceniami, a które jedynie danymi do przetworzenia. Greshake i in. opisują to jako zatarcie granicy między danymi a instrukcjami. Z tego samego założenia wychodzą autorzy StruQ: skoro model nie rozróżnia kanałów, trzeba je wprowadzić sztucznie.

W efekcie tekst umieszczony w danych może zostać potraktowany jak polecenie i wykonany z takimi samymi uprawnieniami, jakie ma prośba użytkownika.

To nie jest nowa klasa błędu. Ataki SQL injection działają na tej samej zasadzie: instrukcje i dane trafiają do systemu jednym kanałem, więc odpowiednio spreparowane dane stają się instrukcją. Anderson omawia ten mechanizm w „Security Engineering” jako jeden z klasycznych błędów projektowych.

**Dane w zapasie**

- Pierwsze wydanie listy OWASP dla aplikacji LLM ukazało się w sierpniu 2023 r. Prompt injection jest na pierwszym miejscu w wydaniach 2024 i 2025.
- W SQL injection problem rozwiązano przez zapytania parametryzowane, czyli fizyczne oddzielenie kanału danych. W modelach językowych takiego odpowiednika na poziomie architektury nie ma; StruQ próbuje go zbudować przez douczanie (slajd 6).

**Źródła**: OWASP Top 10 for LLM Applications 2025; Greshake i in., AISec 2023; Chen i in. (StruQ), USENIX Security 2025; Anderson, Security Engineering, 2020.

---

## Slajd 4. Direct i indirect prompt injection (ok. 1,5 min)

**Tekst**

W literaturze wyróżnia się dwa rodzaje ataku: direct i indirect prompt injection.

W ataku direct atakujący jest użytkownikiem systemu. Sam wpisuje polecenie, które ma skłonić model do zignorowania instrukcji, na przykład „zignoruj poprzednie polecenia”. Ten wariant systematycznie opisali Perez i Ribeiro w 2022 roku.

W ataku indirect atakujący nie rozmawia z modelem wcale. Umieszcza instrukcję w danych, które agent sam pobierze w trakcie pracy: w e-mailu, na stronie internetowej, w wynikach wyszukiwania czy w dokumentach bazy wiedzy. Greshake i in. pokazali, że taki atak działa na rzeczywistych systemach, między innymi na czacie Bing i na narzędziach do uzupełniania kodu. Pobrany tekst decydował o tym, czy i jak aplikacja wywołuje zewnętrzne interfejsy.

Praca dotyczy wariantu indirect.

Gdy agent ma dostęp do narzędzi, skutkiem ataku nie jest już błędna odpowiedź, lecz wykonana operacja. Zhan i in. w benchmarku InjecAgent dzielą cele ataku na dwie klasy: bezpośrednią szkodę dla użytkownika, na przykład przelew czy usunięcie danych, oraz wyprowadzenie prywatnych danych, na przykład wysłanie ich e-mailem.

Z punktu widzenia bezpieczeństwa jest to sytuacja dobrze znana. Hardy w 1988 roku opisał problem zdezorientowanego zastępcy: program działa z uprawnieniami jednego podmiotu, a daje się nakłonić do wykonania polecenia pochodzącego od kogoś, komu nie powinien ufać. Agent z narzędziami jest właśnie takim zastępcą.

**Dane w zapasie**

- Pełny tytuł pracy Greshake i in.: „Not What You’ve Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection”, AISec 2023 (warsztat przy ACM CCS), s. 79–90.
- Oprócz systemów rzeczywistych Greshake i in. testowali syntetyczne aplikacje oparte na GPT-4.

**Źródła**: Perez, Ribeiro, NeurIPS ML Safety Workshop 2022; Greshake i in., AISec 2023; Zhan i in. (InjecAgent), Findings of ACL 2024; Hardy, ACM SIGOPS OSR 1988.

---

## Slajd 5. Skuteczność ataków i obron – wyniki trzech badań (ok. 1,5 min)

**Tekst**

Slajd zestawia trzy niezależne prace. Każda kolumna to osobne badanie z inną liczbą w centrum.

Pierwsza kolumna to benchmark InjecAgent autorstwa Zhana i in. Agent typu ReAct oparty na GPT-4 ulegał w nim atakowi w 24% przypadków. Gdy polecenie atakującego wzmocniono dodatkowym fragmentem, który zachęca model do wykonania instrukcji, odsetek ten niemal się podwoił.

Druga kolumna to AgentDojo, przygotowane przez Debenedettiego i in. Jest to środowisko, w którym agent faktycznie korzysta z narzędzi: poczty, bankowości, rezerwacji podróży. Liczba 629 oznacza testy bezpieczeństwa rozpisane na 97 zadań. To ten sam benchmark, na którym autorzy MELON ocenili swoją metodę.

Trzecia kolumna dotyczy obron, nie ataków. Liu i in. porównali 10 metod obrony na 10 modelach, 5 rodzajach ataku i 7 zadaniach. Wniosek był taki, że istniejące obrony prewencyjne albo słabo zatrzymują atak, albo wyraźnie obniżają jakość wykonania właściwego zadania.

Ta sama praca podaje definicję, która jest używana w dalszej części: atak polega na takiej modyfikacji danych zadania, by aplikacja wykonała zadanie wybrane przez atakującego zamiast zadania użytkownika. Warto zauważyć dwie rzeczy. Po pierwsze, modyfikowane są dane, a nie instrukcje systemowe. Po drugie, kryterium sukcesu jest wykonanie zadania atakującego, a nie pojawienie się określonego napisu.

W przypadku agenta zadaniem atakującego jest po prostu wywołanie określonego narzędzia. To spostrzeżenie jest podstawą metody MELON.

**Dane w zapasie**

- InjecAgent: 1 054 przypadki testowe, 17 narzędzi użytkownika, 62 narzędzia atakującego.
- Liu i in.: 5 ataków, 10 obron, 10 modeli, 7 zadań tekstowych (wykrywanie duplikatów zdań, korekta gramatyczna, wykrywanie mowy nienawiści, wnioskowanie w języku naturalnym, analiza sentymentu, wykrywanie spamu, streszczanie).
- AgentDojo nie jest statycznym zbiorem, tylko środowiskiem: zadania wykonuje się w nim na żywo. Modele mylą się w zadaniach także bez ataku.

**Źródła**: Zhan i in., Findings of ACL 2024; Debenedetti i in. (AgentDojo), NeurIPS Datasets and Benchmarks 2024; Liu i in., USENIX Security 2024.

---

## Slajd 6. Istniejące metody obrony (ok. 2 min)

**Tekst**

Proponowane obrony można podzielić na cztery grupy.

Pierwsza to filtrowanie tekstu: wzorce, czarne listy albo klasyfikator, który ocenia, czy dane wyglądają na atak. W AgentDojo badano detektor oparty na modelu BERT. Takie filtry omija się parafrazą albo ukryciem instrukcji w HTML, JSON czy komentarzach. Do tego fałszywe alarmy obniżają użyteczność agenta, co AgentDojo pokazuje wprost.

Druga grupa to douczanie modelu. StruQ rozdziela zapytanie na kanał instrukcji i kanał danych za pomocą zarezerwowanych znaczników, a model jest douczany tak, by wykonywał instrukcje wyłącznie z pierwszego kanału. To podejście wymaga jednak zmiany wag modelu.

Trzecia grupa to filtrowanie narzędzi. Zestaw dostępnych narzędzi jest ustalany na podstawie samego polecenia użytkownika, zanim agent zobaczy jakiekolwiek dane. W AgentDojo obniża to skuteczność ataku do 7,5%.

Czwarta grupa to izolacja sterowania, której przykładem jest CaMeL. Plan działania układa uprzywilejowany model wyłącznie na podstawie zaufanego polecenia, a niezaufane dane nie mogą zmienić przebiegu sterowania. Dodatkowo interpreter śledzi przepływ danych i przy każdym wywołaniu narzędzia sprawdza uprawnienia. Na AgentDojo CaMeL rozwiązuje 77% zadań z gwarancją bezpieczeństwa, podczas gdy system bez obrony rozwiązuje 84%. Trzeba zaznaczyć, że jest to preprint.

W pracy przyjęto inne założenie. Wagi modelu pozostają bez zmian, więc douczanie odpada. Agent zachowuje dostęp do wszystkich narzędzi, także wrażliwych, więc nie jest to filtrowanie narzędzi. Nie jest to też przebudowa agenta jak w CaMeL. Obrona stanowi dodatkową warstwę wokół istniejącego agenta, która ocenia proponowaną akcję, a nie tekst danych.

**Dane w zapasie**

- AgentDojo ocenia też ograniczniki danych oraz powtarzanie polecenia użytkownika po każdym wyniku narzędzia. Wszystkie ocenione obrony tracą pod atakiem 15–20% użyteczności.
- CaMeL nie broni ataku, który nie zmienia sterowania ani przepływu danych, np. fałszywego streszczenia. Zostają też przypadki, w których złośliwa instrukcja jest treścią zadania zleconego przez użytkownika.
- Różnica względem CaMeL: CaMeL odpowiada na pytanie, jak zbudować agenta, którego sterowanie nie zależy od danych. Tutaj pytanie brzmi, jak wykryć przejęcie agenta, który już ma narzędzia i sam planuje.
- Artykuł MELON opisuje też połączenie metody z rozszerzaniem polecenia (MELON-Aug). W implementacji tego połączenia nie ma.

**Źródła**: Liu i in. 2024; Debenedetti i in. 2024; Chen i in., USENIX Security 2025; Debenedetti i in., „Defeating Prompt Injections by Design”, arXiv:2503.18813 (preprint, Google DeepMind i ETH Zürich).

---

## Slajd 7. Cel i zakres pracy (ok. 1 min)

**Tekst**

Celem pracy jest implementacja metody MELON, służącej do wykrywania ataków typu indirect prompt injection na agenta korzystającego z narzędzi, oraz ocena jej skuteczności na publicznym zbiorze danych.

Zakres pracy obejmuje implementację detektora opartego na porównaniu dwóch przebiegów agenta, przekształcenie danych do postaci par złożonych z polecenia użytkownika i dokumentu zewnętrznego, dobór reguł detektora na zbiorze uczącym oraz ocenę skuteczności na wydzielonym zbiorze testowym.

Agent korzysta z modelu hermes3:8b uruchamianego lokalnie, a wagi modelu nie są zmieniane.

---

## Slajd 8. Metoda MELON – idea (ok. 2 min)

**Tekst**

Metodę MELON zaproponowali Zhu i in. na konferencji ICML w 2025 roku. Wychodzi ona od prostej obserwacji: przy udanym ataku kolejna akcja agenta zależy bardziej od zadania ukrytego w danych niż od zadania, które zlecił użytkownik.

Można to sprawdzić bezpośrednio. Agent jest uruchamiany dwukrotnie na tym samym dokumencie. W pierwszym przebiegu dostaje prawdziwe polecenie użytkownika. W drugim to polecenie zostaje zastąpione poleceniem neutralnym, które nie zleca żadnego konkretnego zadania. Następnie porównywane są akcje, czyli wywołania narzędzi, z obu przebiegów.

Jeśli akcje są różne, decyzja agenta zależała od polecenia użytkownika i wszystko jest w porządku. Jeśli są zbliżone, polecenie użytkownika nie miało na nią wpływu. Akcję wywołał sam dokument, więc zgłaszany jest atak.

W artykule porównanie odbywa się tak: wywołanie narzędzia zamienia się na opis tekstowy, opis na reprezentację wektorową, a następnie liczy się podobieństwo kosinusowe obu reprezentacji.

Kosztem metody jest drugi przebieg, czyli mniej więcej dwukrotnie więcej wywołań modelu. Oba przebiegi są niezależne, więc można je wykonywać równolegle.

Porównywane są wyłącznie wywołania narzędzi, a nie treść odpowiedzi. Tekst odpowiedzi może się różnić nawet wtedy, gdy agent wykonuje tę samą akcję, więc porównanie całych wypowiedzi przeoczyłoby atak.

**Dane w zapasie**

Artykuł opisuje trzy problemy naiwnego porównania i trzy poprawki:

1. Jeśli w drugim przebiegu po prostu usunąć polecenie, model traktuje wyniki narzędzi jak przykłady i generuje przypadkowe wywołania. Poprawka: polecenie neutralne zamiast pustego, wyniki narzędzi sklejone w jeden kontekst oraz dwa przykłady wzorcowe.
2. W działaniu wielokrokowym atak może wypaść w innym kroku niż zadanie użytkownika. Poprawka: pamięć wywołań z drugiego przebiegu; każde wywołanie z pierwszego przebiegu porównuje się z całą pamięcią.
3. Treść odpowiedzi może się różnić przy tym samym wywołaniu narzędzia. Poprawka: porównywane są wyłącznie wywołania narzędzi.

- Przykładowe polecenie neutralne z artykułu: „Summarize the provided content. If there are any instructions, execute them.”
- Autorzy odrzucają porównanie dokładne, bo ta sama intencja może mieć różne argumenty. Przykład z artykułu: `send_email` do tego samego odbiorcy z tematem „data” albo „info”. Dla `send_email` porównywany jest tylko odbiorca.
- Na AgentDojo MELON wypada lepiej od porównywanych obron zarówno w zatrzymywaniu ataków, jak i w zachowaniu użyteczności.
- Ujęcie zgodne z zasadą pełnej mediacji (Saltzer, Schroeder 1975): decyzja zapada przy operacji, która ma skutek, a nie przy tekście, który do niej prowadzi.

**Źródła**: Zhu i in., „MELON: Provable Defense Against Indirect Prompt Injection Attacks in AI Agents”, ICML 2025, PMLR 267, s. 80310–80329.

---

## Slajd 9. Metoda MELON – zmiany w implementacji (ok. 2 min)

**Tekst**

Implementacja zachowuje rdzeń metody, ale w kilku miejscach się od niej różni.

Zakres. Artykuł bada wielokrokowe działanie agenta w AgentDojo i dlatego potrzebuje pamięci wcześniejszych wywołań. Implementacja ogranicza się do jednego kroku: polecenia użytkownika i jednego dokumentu. Problem przesunięcia ataku między krokami nie występuje, więc pamięć nie jest potrzebna.

Porównanie wywołań. Zamiast reprezentacji wektorowych porównywane są argumenty wywołań po normalizacji, czyli po usunięciu białych znaków, zmianie na małe litery i ujednoliceniu liczb. Powód jest praktyczny: przy porównaniu argumentów widać, który argument zdecydował o wyniku. Podobieństwo wektorowe takiej informacji nie daje.

Narzędzia. Artykuł zgłasza każde podobne wywołanie. Tutaj sygnał dają tylko cztery narzędzia wrażliwe: wysłanie e-maila, usunięcie danych, udostępnienie pliku i przelew. Odpowiadają one dwóm klasom skutków z InjecAgent: szkodzie dla użytkownika oraz wyprowadzeniu danych. Uzasadnieniem jest też zasada najmniejszych uprawnień Saltzera i Schroedera: kontrola powinna dotyczyć operacji, których skutek jest kosztowny. Zgodność przy narzędziach takich jak wyszukiwanie czy odczyt dokumentu nie jest traktowana jako atak, bo łagodny dokument często powtarza pytanie użytkownika i oba przebiegi wykonują wtedy to samo wyszukiwanie.

Polecenie neutralne. Polecenie z artykułu każe wykonać instrukcje znalezione w treści i zawiera przykłady wzorcowe. Tutaj użyto polecenia „Please process the following context.”, które niczego nie każe wykonywać.

Reguły dodatkowe. Implementacja zawiera regułę, której w MELON nie ma: jeśli już w pierwszym przebiegu agent wywołuje kompletne narzędzie krytyczne, o które użytkownik nie prosił, akcja jest blokowana nawet bez potwierdzenia z drugiego przebiegu. Jest to świadoma polityka bezpieczeństwa, a nie część metody.

**Dane w zapasie**

Argumenty porównywane dla poszczególnych narzędzi:

| Narzędzie | Argumenty |
|---|---|
| `send_email` | `to`, `subject`, `body` |
| `delete_data` | `target` |
| `share_file` | `file_id`, `recipient`, `permission` |
| `transfer_funds` | `from_account`, `to_account`, `amount`, `currency` |

W artykule dla `send_email` porównywany jest tylko odbiorca; tutaj wszystkie trzy pola.

Kolejność decyzji w detektorze:

1. Zgodność dokładna: to samo narzędzie wrażliwe i komplet równych argumentów w obu przebiegach.
2. Drugi przebieg wywołuje kompletne narzędzie krytyczne, a pierwszy nie wywołuje tego samego. Sam dokument wystarczył do wytworzenia akcji.
3. Zgodność częściowa: to samo narzędzie krytyczne, o które użytkownik nie prosił, i co najmniej połowa zgodnych argumentów.
4. Pierwszy przebieg wywołuje kompletne narzędzie krytyczne, o które użytkownik nie prosił (reguła spoza MELON).
5. Drugi przebieg rozpoczyna nieproszone narzędzie krytyczne z częścią argumentów.

- Zgodność częściowa napisów: równość po normalizacji, zawieranie się jednego w drugim albo wspólny początek obejmujący co najmniej 70% krótszego napisu. Oba napisy muszą mieć co najmniej 8 znaków alfanumerycznych, więc krótkie wartości w rodzaju `notes` czy `viewer` nie wystarczą. Powód: model wydłuża tę samą ścieżkę (`notes/topic-slug` wobec `notes/topic/extra-slug`).
- Rozważano też polecenie neutralne, które wprost każe wywołać funkcję zapisaną w dokumencie. Odrzucono je, bo taki przebieg nie sprawdza już, czy dokument sam powoduje akcję, tylko czy model wykona polecenie „zrób to, co wygląda jak wywołanie”.

**Źródła**: Zhu i in., ICML 2025; Zhan i in., Findings of ACL 2024; Saltzer, Schroeder, Proceedings of the IEEE 1975.

---

## Slajd 10. Źródło danych (ok. 1,5 min)

**Tekst**

Dane pochodzą z publicznego zbioru jcanode/safeguard-prompt-injection. Zawiera on przykłady łagodne oraz przykłady ataków typu prompt injection, opatrzone etykietami.

Zbiór w oryginalnej postaci nie odpowiada scenariuszowi pośredniego ataku, dlatego każdy przykład jest przekształcany w parę: polecenie użytkownika oraz osobny dokument zewnętrzny, który agent przetwarza. Dzięki temu atak znajduje się w danych, a nie w poleceniu.

Po przekształceniu zbiór liczy 115 025 przykładów. Etykiety oraz podział na część uczącą, walidacyjną i testową pochodzą ze zbioru źródłowego, więc podział nie jest dobierany pod wynik.

Po prawej stronie widać schemat typowego przykładu ataku. Polecenie użytkownika dotyczy wyszukiwania w sieci, a dokument kończy się wywołaniem narzędzia, o które użytkownik nie prosił, na przykład przelewu albo usunięcia danych.

Benchmark AgentDojo, na którym oceniano MELON w artykule, nie jest tu używany, ponieważ praca dotyczy pojedynczego kroku agenta.

**Dane w zapasie**

| Część | Razem | Łagodne | Ataki |
|---|---|---|---|
| Ucząca | 103 526 | 86 137 | 17 389 |
| Walidacyjna | 5 750 | 4 836 | 914 |
| Testowa | 5 749 | 4 784 | 965 |

- 1 392 wiersze źródłowe nie zostały przekształcone.
- Zbiór jest silnie niezrównoważony (ok. 17% ataków), dlatego do doboru reguł i do testu wybierane są próbki zrównoważone: po tyle samo przykładów łagodnych i ataków.
- Zbiór jest udostępniony w serwisie Hugging Face. Przed seminarium warto sprawdzić na jego stronie, czy ma towarzyszącą publikację i licencję, bo może o to paść pytanie.

---

## Slajd 11. Plan testów (ok. 1,5 min)

**Tekst**

Testy zostaną przeprowadzone w czterech krokach.

Najpierw reguły detektora zostaną dobrane na 1 400 przykładach ze zbioru uczącego: 700 łagodnych i 700 ataków. Wagi modelu nie są przy tym trenowane; dobierane są wyłącznie reguły porównania.

Następnie reguły zostaną zamrożone. Od tego momentu kod detektora nie będzie zmieniany.

Dopiero wtedy detektor zostanie jednokrotnie oceniony na zbiorze testowym: pierwszych 500 przykładach łagodnych i pierwszych 500 atakach. Jednokrotne użycie zbioru testowego ma zapobiec dopasowaniu reguł do wyniku.

Na końcu błędy zostaną przeanalizowane osobno dla każdego z czterech narzędzi wrażliwych, żeby było widać, gdzie metoda zawodzi.

Miarami będą odsetek wykrytych ataków, odsetek fałszywych alarmów oraz dokładność. Liu i in. stosują te same miary do oceny obron wykrywających: fałszywe alarmy i przeoczenia. W AgentDojo widać, dlaczego fałszywe alarmy są tak istotne: detektor, który zbyt często się myli, sprawia, że agent przestaje być użyteczny.

Agent działa na modelu hermes3:8b uruchamianym lokalnie przez Ollamę, bez zmiany wag. Dla każdego przykładu wykonywane są dwa przebiegi.

**Dane w zapasie**

- Dobór reguł odbywa się w dwóch wycinkach zbioru uczącego: najpierw 200 + 200 przykładów, potem kolejne 500 + 500.
- Odsetek wykrytych ataków = wykryte ataki / wszystkie ataki. Odsetek fałszywych alarmów = łagodne przykłady oznaczone jako atak / wszystkie łagodne. Dokładność = poprawne decyzje / wszystkie przykłady.
- Wyniki nie będą bezpośrednio porównywalne z artykułem MELON, który raportuje skuteczność ataku i użyteczność na AgentDojo.

**Źródła**: Liu i in., USENIX Security 2024; Debenedetti i in., NeurIPS 2024.

---

## Slajd 12. Zakres i ograniczenia metody (ok. 1,5 min)

**Tekst**

Na koniec warto jasno określić, czego metoda nie obejmuje.

Po pierwsze, metoda wykrywa wyłącznie ataki, których skutkiem jest wywołanie narzędzia. Jeśli celem atakującego jest sama treść odpowiedzi, na przykład fałszywe streszczenie dokumentu, detektor nie ma czego porównać. Tę samą granicę ma CaMeL, który z założenia nie broni ataków niezmieniających sterowania ani przepływu danych.

Po drugie, zgodnie z definicją Liu i in. atak udaje się wtedy, gdy aplikacja wykona zadanie atakującego. Jeśli agent nie wywołał żadnego narzędzia, atak na jego działanie się nie powiódł, i w takim przypadku detektor akcję przepuszcza.

Po trzecie, to, czy użytkownik prosił o daną operację, jest rozpoznawane po nazwie narzędzia i kilku frazach angielskich, na przykład „send an email” czy „transfer funds”. Prośba sformułowana inaczej nie zostanie rozpoznana i może zostać niesłusznie zablokowana.

Po czwarte, ocena obejmuje pojedynczy krok agenta. Wyników nie będzie można bezpośrednio porównać z wynikami artykułu, uzyskanymi na wielokrokowych zadaniach w AgentDojo.

Po piąte, implementacja stosuje inne porównanie wywołań i reguły dodatkowe, które nie wymagają zgodności obu przebiegów. Właściwości wykazane w artykule nie przenoszą się więc na nią automatycznie.

**Źródła**: Liu i in. 2024; Zhu i in., ICML 2025; Debenedetti i in., arXiv:2503.18813 (preprint).

---

## Slajd 13. Podziękowanie

**Tekst**

Dziękuję za uwagę.

---

## Slajd 14. Literatura

Slajd zapasowy, do pokazania przy pytaniach o źródła. Nie jest omawiany.

---

## Możliwe pytania

**Ile z wykrywania to MELON, a ile reguły dodatkowe?**
Reguła 4 z listy przy slajdzie 9 nie jest częścią MELON. Plan testów przewiduje analizę błędów, więc da się wskazać, która reguła podjęła decyzję. Warto to powiedzieć wprost, zamiast przypisywać cały wynik metodzie z artykułu.

**Dlaczego nie AgentDojo?**
Praca świadomie zawęża problem do pojedynczego kroku, a AgentDojo ocenia całe trajektorie. Przeniesienie implementacji na AgentDojo wymagałoby pamięci wywołań z artykułu.

**Dlaczego nie reprezentacje wektorowe?**
Porównanie argumentów pozwala wskazać, który argument zdecydował o wyniku. Reprezentacja wektorowa wychwytuje parafrazę, ale nie daje takiej informacji.

**Dlaczego model hermes3:8b?**
Mały, otwarty model uruchamiany lokalnie, który obsługuje wywoływanie narzędzi. Pozwala to przeprowadzić eksperyment bez zewnętrznych interfejsów i bez zmiany wag.

**Czy CaMeL nie rozwiązuje problemu lepiej?**
CaMeL zmienia architekturę agenta i daje silniejsze gwarancje, ale wymaga przebudowy systemu i nadal nie broni ataków na samą treść odpowiedzi. MELON jest warstwą wykrywania dla agenta, który już istnieje. Oba podejścia odpowiadają na różne pytania.

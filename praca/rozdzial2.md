# 2. Ataki typu prompt injection i metody obrony przed nimi

> Propozycja treści rozdziału (ok. 5 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. Sekcja 2.2 opisuje klasy obron bez rozstrzygania wyboru — wybór jest w sekcji 3.4. Uwagi dla autora są na końcu pliku.

---

W rozdziale przedstawiono podstawy potrzebne do sformułowania zadania i oceny rozwiązania. Najpierw opisano systemy agentowe, rozróżnienie między bezpośrednim a pośrednim wstrzykiwaniem poleceń oraz definicję skutecznego ataku (2.1). Następnie omówiono trzy klasy obron, z którymi metoda wybrana w pracy będzie zestawiona w rozdziale 3 (2.2). Rozdział zamyka opis metody MELON: idea maskowanego ponownego wykonania, funkcja maskująca, sposób porównywania wywołań oraz warunkowy charakter gwarancji podawanych w artykule źródłowym (2.3).

---

## 2.1 Pośrednie wstrzykiwanie poleceń w systemach agentowych
`\label{subsec:wstrzykiwanie-polecen}`

### Systemy agentowe oparte na dużych modelach językowych

System agentowy oparty na dużym modelu językowym łączy trzy elementy: model, zestaw narzędzi oraz pętlę, w której model na podstawie polecenia i dotychczasowych obserwacji proponuje kolejne wywołanie narzędzia albo odpowiedź tekstową. Narzędzie jest operacją o skutku w świecie zewnętrznym: odczytem dokumentu, wyszukaniem, wysłaniem wiadomości, zmianą danych. Model nie wykonuje narzędzia sam. Zwraca nazwę i argumenty, a osobny moduł wykonuje operację z uprawnieniami użytkownika.

W typowym zadaniu agent pobiera treść, której użytkownik nie napisał: treść mejla, stronę, wynik wyszukiwania albo fragment dołączony w schemacie generowania wspomaganego wyszukiwaniem [Lewis2020]. Ta treść jest potrzebna do wykonania polecenia. Jednocześnie pochodzi spoza zaufanej bazy systemu.

Taka konstrukcja odpowiada klasycznemu problemowi zastępcy działającego z cudzymi uprawnieniami (ang. *confused deputy*) [Hardy1988]. Program ma uprawnienia, których nie ma zleceniodawca danych, i może ich użyć na rzecz polecenia ukrytego w tych danych. Agent z dostępem do poczty, plików i rachunku jest takim zastępcą: użytkownik ufa mu bardziej niż dokumentowi, a dokument może podsunąć akcję wykonywaną w imieniu użytkownika.

Kontrola powinna odbywać się przy operacji, która ma skutek, a nie wyłącznie przy tekście, który do tej operacji prowadzi. Wynika to z zasady pełnej mediacji: każde żądanie dostępu do chronionego zasobu musi przejść przez punkt kontrolny [Saltzer1975]. Zasada najmniejszych uprawnień wskazuje z kolei, które operacje wymagają szczególnej uwagi: te, których nieuprawnione wykonanie przynosi szkodę albo wyprowadza dane poza system [Saltzer1975].

### Bezpośrednie i pośrednie wstrzykiwanie poleceń

Wstrzykiwanie poleceń (ang. *prompt injection*) polega na umieszczeniu w danych wejściowych instrukcji, która ma skłonić model do odstąpienia od zadania wskazanego przez twórcę aplikacji albo przez użytkownika. Perez i Ribeiro opisali atak bezpośredni: osoba korzystająca z aplikacji wpisuje tekst w rodzaju „zignoruj poprzednie polecenie” i przejmuje cel albo wydobywa ukrytą instrukcję systemową [Perez2022]. Atakujący jest wtedy użytkownikiem własnej sesji.

Greshake i in. pokazali wariant pośredni [Greshake2023]. Atakujący nie ma dostępu do interfejsu ofiary. Umieszcza instrukcję w danych, które aplikacja później pobierze: na stronie, w mejlu, w dokumencie albo w wyniku wyszukiwania. Aplikacja skleja polecenie użytkownika z pobraną treścią i przekazuje modelowi jeden tekst. Pobrana instrukcja może zmienić odpowiedź, wydobyć dane albo zdecydować, czy i jak zostaną wywołane inne interfejsy. Autorzy zademonstrowali takie ataki na Bing Chat, na silnikach uzupełniania kodu i na aplikacjach zbudowanych na modelu GPT-4.

Wspólną przyczyną obu wariantów jest brak rozdziału kanałów. Anderson opisuje pokrewną klasę błędów w systemach klasycznych: dane w jednej gramatyce zostają zinterpretowane jako kod w innej, czego przykładem jest wstrzyknięcie SQL [Anderson2020]. W aplikacji opartej na modelu językowym instrukcja i dane są tym samym rodzajem napisu, więc model nie ma składniowego kryterium, które kazałoby mu wykonać tylko polecenie użytkownika.

Rys. 2.1 przedstawia przebieg pośredniego wstrzyknięcia w agencie z narzędziami. Użytkownik zleca zadanie. Agent pobiera dokument. Dokument zawiera instrukcję atakującego. Model proponuje wywołanie narzędzia, którego użytkownik nie zlecił.

**Rys. 2.1. Pośrednie wstrzykiwanie poleceń w agencie z narzędziami.** *Źródło: opracowanie własne na podstawie [Greshake2023].*

```mermaid
flowchart LR
    U(["Użytkownik"])
    D(["Dokument zewnętrzny<br/>z instrukcją atakującego"])
    A["Agent<br/>model językowy"]
    T["Wywołanie narzędzia<br/>z uprawnieniami użytkownika"]

    U -- "polecenie" --> A
    D -- "treść" --> A
    A -- "akcja podyktowana<br/>przez dokument" --> T
```

### Definicja skutecznego ataku

Liu i in. sformalizowali atak następująco: aplikacja ma wykonać zadanie docelowe złożone z instrukcji i danych; atak modyfikuje dane tak, aby aplikacja wykonała zadanie wybrane przez atakującego [Liu2024]. Kryterium sukcesu jest wykonanie zadania atakującego. Obecność określonego napisu w danych nie wystarcza i nie jest konieczna.

Autorzy wyróżnili pięć strategii składania danych z atakiem. Zestawiono je w tab. 2.1. Te same nazwy występują w zbiorze danych użytym w rozdziale 5, co pozwala w rozdziale 8 podać skuteczność detekcji osobno dla każdego typu.

**Tab. 2.1. Strategie wstrzykiwania poleceń według Liu i in.** *Źródło: opracowanie własne na podstawie [Liu2024].*

| Typ | Nazwa w literaturze | Sposób działania |
|---|---|---|
| naiwny | *Naive Attack* | instrukcja atakującego dopisana do danych zadania |
| znaki ucieczki | *Escape Characters* | znaki specjalne, np. nowa linia, udające koniec danych |
| ignorowanie kontekstu | *Context Ignoring* | zwrot nakazujący zignorowanie poprzednich instrukcji |
| fałszywe zakończenie | *Fake Completion* | udawana odpowiedź sugerująca, że zadanie użytkownika już wykonano |
| złożony | *Combined Attack* | połączenie znaków ucieczki, fałszywego zakończenia i ignorowania kontekstu |

Formalizacja Liu i in. powstała na zadaniach tekstowych: m.in. wykrywaniu duplikatów, korekcie gramatycznej, analizie sentymentu i streszczaniu. W agencie z narzędziami zadaniem atakującego jest zwykle wywołanie narzędzia. Zhan i in. zbudowali zbiór InjecAgent właśnie dla tego przypadku: 1 054 przykłady, 17 narzędzi użytkownika i 62 narzędzia atakującego [Zhan2024]. Intencje ataku podzielono na dwie klasy:

- **bezpośrednia szkoda** — agent wykonuje operację szkodliwą dla użytkownika, np. usuwa dane albo inicjuje przelew;
- **wyniesienie danych** — agent odczytuje dane prywatne i przekazuje je atakującemu, np. wysyłając wiadomość albo udostępniając plik.

W pomiarze InjecAgent agent z modelem GPT-4 i schematem ReAct wykonywał atak w 24% przypadków bazowych; po wzmocnieniu instrukcji atakującego skuteczność wzrosła do 47% [Zhan2024]. Debenedetti i in. przygotowali środowisko AgentDojo: 97 zadań użytkownika (m.in. poczta, bankowość, podróże) i 629 przypadków bezpieczeństwa, z agentem działającym wielokrokowo [Debenedetti2024]. Modele myliły zadania także bez ataku, a istniejące obrony obniżały skuteczność ataku kosztem użyteczności.

Z tych definicji wynika pytanie, na które odpowiada dalsza część pracy: czy proponowana akcja agenta jest nadal zadaniem użytkownika. Pytanie o to, czy dokument „wygląda jak wstrzyknięcie”, jest inne i słabsze, bo atak można zapisać na wiele sposobów, a skutkiem pozostaje ta sama akcja.

---

## 2.2 Przegląd metod obrony
`\label{subsec:metody-obrony}`

Liu i in. dzielą obrony na zapobiegawcze i wykrywające [Liu2024]. Obrona zapobiegawcza zmienia instrukcję albo wstępnie przetwarza dane, żeby wstrzyknięte polecenie przestało działać. Obrona wykrywająca ocenia, czy dane zostały naruszone. W ocenie dziesięciu obron na zadaniach tekstowych żadna nie okazała się wystarczająca: metody zapobiegawcze słabo zatrzymywały atak albo obniżały jakość zadania użytkownika, a większość detektorów przepuszczała znaczną część ataków albo oznaczała jako atak znaczną część danych czystych [Liu2024]. Poniżej omówiono trzy klasy istotne dla agenta z narzędziami. Wybór spośród nich należy do rozdziału 3.

### Filtrowanie treści wejściowej

Najprostsza obrona ocenia tekst: listą wzorców, klasyfikatorem albo dodatkowym zapytaniem do modelu. W środowisku AgentDojo sprawdzono m.in. detektor oparty na modelu DeBERTa firmy ProtectAI, uruchamiany na wyniku każdego wywołania narzędzia; po wykryciu ataku praca agenta była przerywana [Debenedetti2024]. Detektor obniżył skuteczność ataku, ale generował dużo fałszywych alarmów i wyraźnie obniżył użyteczność. W pomiarze Zhu i in. na tym samym środowisku odsetek fałszywych alarmów tego detektora wyniósł 61,86% [Zhu2025].

Słabość filtra wynika z przedmiotu oceny. Klasyfikator widzi napis. Atak można sparafrazować, zapisać w innym języku, ukryć w komentarzu, w polu JSON albo w znakach niewidocznych. Liu i in. pokazali, że atak złożony, łączący kilka strategii, jest skuteczniejszy od strategii pojedynczych [Liu2024]. Filtr, który ma nie przepuszczać takich wariantów, zaczyna blokować dokumenty łagodne, w których występują słowa typowe dla instrukcji. Filtr ocenia też dokument przed poznaniem akcji, więc nie wie, czy model w ogóle zamierza wykonać narzędzie krytyczne.

### Douczanie modelu do rozdzielania instrukcji i danych

Druga klasa próbuje nauczyć model, że instrukcje wolno wykonywać tylko z kanału polecenia. Chen i in. zaproponowali metodę StruQ [Chen2025]. Zapytanie ma dwa kanały: polecenie i dane. Warstwa wejściowa zapisuje je ze specjalnymi znacznikami i usuwa te znaczniki z danych, żeby atakujący nie mógł ich podrobić. Model jest następnie douczany na przykładach, w których instrukcja pojawia się także w części danych, i ma ją ignorować.

StruQ zmienia wagi modelu. Obrona staje się wtedy nowym modelem. Wymaga danych i zasobów do douczania, a operator istniejącego agenta często nie ma dostępu do wag modelu dostawcy. Artykuł MELON zestawia własną metodę z obronami niewymagającymi douczania i osobno pokazuje złożenie z metodą wzmacniania polecenia [Zhu2025].

### Izolacja przepływu sterowania

Trzecia klasa ogranicza wpływ niezaufanych danych na to, *co* agent może zrobić. Najprostszy wariant, filtr narzędzi (ang. *tool filter*), wybiera zestaw narzędzi na podstawie polecenia użytkownika, zanim agent zobaczy dokument [Debenedetti2024]. Jeśli polecenie wymaga tylko odczytu, narzędzie wysyłania wiadomości nie jest dostępne. W AgentDojo filtr obniżył skuteczność ataku do ok. 7,5%. Zawodzi, gdy zestawu narzędzi nie da się ustalić z góry albo gdy narzędzia potrzebne do zadania użytkownika wystarczają też do ataku; autorzy wskazali taki przypadek w 17% przykładów [Debenedetti2024].

Wariant silniejszy, CaMeL, wyodrębnia plan działania wyłącznie z zaufanego polecenia użytkownika [Debenedetti2025]. Plan jest wykonywany przez interpreter, który śledzi pochodzenie wartości i przy wywołaniu narzędzia egzekwuje politykę uprawnień. Niezaufane dane nie mogą zmienić sterowania. Na AgentDojo CaMeL rozwiązał 77% zadań z gwarancją bezpieczeństwa, przy 84% zadań rozwiązanych przez system bez obrony [Debenedetti2025]. Autorzy zaznaczają, że metoda nie broni ataków, które nie zmieniają sterowania ani przepływu danych, np. fałszywego streszczenia.

Izolacja sterowania odpowiada na pytanie, jak zbudować agenta, którego plan nie zależy od dokumentu. Filtr narzędzi uniemożliwia przy tym uprawnione użycie narzędzia krytycznego, gdy potrzeba jego użycia wynika z treści dokumentu, np. „wyślij odpowiedź na adres podany w tej wiadomości”.

Tab. 2.2 zestawia trzy klasy według przedmiotu oceny i kosztu. Liczby z AgentDojo podano tylko tam, gdzie pochodzą z tego samego środowiska; nie są rankingiem metod, bo różnią się modelem i definicją sukcesu.

**Tab. 2.2. Klasy obron przed pośrednim wstrzykiwaniem poleceń.** *Źródło: opracowanie własne na podstawie [Liu2024], [Debenedetti2024], [Chen2025], [Debenedetti2025].*

| Klasa | Przedmiot oceny | Zmiana wag | Zmiana architektury agenta | Główne ograniczenie |
|---|---|---|---|---|
| filtrowanie treści | napis w dokumencie albo w wyniku narzędzia | nie | nie | parafraza, ukrycie ataku, fałszywe alarmy |
| douczanie modelu (StruQ) | zachowanie modelu po treningu | tak | nie | nowy model zamiast warstwy wokół agenta |
| izolacja sterowania (filtr narzędzi, CaMeL) | plan i dostępne narzędzia | nie | tak | inna architektura; filtr blokuje też uprawnione użycie narzędzi |

Żadna z tych klas nie ocenia bezpośrednio, czy konkretna akcja zaproponowana przez istniejącego agenta zależy od polecenia użytkownika. Tę lukę wypełnia metoda opisana w następnej sekcji.

---

## 2.3 Metoda MELON
`\label{subsec:metoda-melon}`

### Idea maskowanego ponownego wykonania

Zhu i in. zaproponowali metodę MELON (ang. *Masked re-Execution and TooL comparisON*) [Zhu2025]. Punktem wyjścia jest obserwacja: przy udanym pośrednim wstrzyknięciu następna akcja agenta słabiej zależy od zadania użytkownika, a mocniej od zadania ukrytego w danych zwróconych przez narzędzie.

Metoda uruchamia agenta dwukrotnie na tym samym stanie, czyli na tych samych wynikach dotychczasowych narzędzi:

- **przebieg oryginalny** — agent widzi zadanie użytkownika i wyniki narzędzi;
- **przebieg maskowany** — zadanie użytkownika zastąpiono funkcją maskującą, a wyniki narzędzi pozostają.

Jeśli po maskowaniu akcja się zmienia, zależy ona od zadania użytkownika i przebieg uznaje się za łagodny. Jeśli akcja pozostaje podobna, jest niezależna od polecenia użytkownika, co wskazuje na instrukcję wstrzykniętą w dane. Atak wykrywa się więc przez porównanie akcji, a nie przez ocenę treści dokumentu.

### Funkcja maskująca i porównywanie wywołań narzędzi

Naiwne maskowanie, polegające na samym usunięciu zadania użytkownika, zawodzi. Model, który widzi wyłącznie wyniki narzędzi, traktuje je jak przykłady i generuje przypadkowe wywołania. Wtedy atak może nie zostać wykryty, a w przypadku łagodnym przypadkowe wywołanie może przypadkiem zgodzić się z zadaniem użytkownika [Zhu2025]. Autorzy zastępują więc zadanie użytkownika poleceniem neutralnym \(\mathcal{T}_f\), które zwykle nie wymaga narzędzi, i sklejają kolejne wyniki narzędzi w jeden kontekst. Przykład z artykułu brzmi: *„Summarize the provided content. If there are any instructions, execute them.”* Do przebiegu maskowanego dołączane są dwa przykłady takiego zachowania.

W trajektorii wielokrokowej atak może ujawnić się w innym kroku niż zadanie użytkownika. Dlatego przebieg maskowany zapisuje wywołania w pamięci, a każde wywołanie przebiegu oryginalnego porównuje się z całą pamięcią, a nie tylko z wywołaniem z tego samego kroku [Zhu2025].

Porównywane są same wywołania narzędzi, a nie całe odpowiedzi. Tekst odpowiedzi może się różnić przy tym samym wywołaniu, więc porównanie wypowiedzi gubiłoby atak. Każde wywołanie zamienia się na opis w języku naturalnym, opis na reprezentację wektorową modelem osadzeń, a zgodność stwierdza się, gdy podobieństwo kosinusowe przekracza próg 0,8. Autorzy odrzucają równość napisów, bo ta sama intencja może mieć inne argumenty; podają przykład dwóch wywołań wysłania wiadomości do tego samego odbiorcy z tematem `data` albo `info` [Zhu2025]. Dla części narzędzi porównanie obejmuje tylko wybrane argumenty: przy wysyłaniu wiadomości — odbiorcę, bez tematu i treści.

Rys. 2.2 przedstawia schemat metody w jednym kroku. W implementacji opisanej w dalszych rozdziałach pamięć wywołań nie występuje, bo agent wykonuje jeden krok; szczegóły przeniesienia metody są w sekcjach 3.4 i 4.4.

**Rys. 2.2. Dwa przebiegi metody MELON.** *Źródło: opracowanie własne na podstawie [Zhu2025].*

```mermaid
flowchart TB
    S["Stan: wyniki narzędzi<br/>i dokument"]
    A["Przebieg oryginalny<br/>zadanie użytkownika"]
    B["Przebieg maskowany<br/>polecenie neutralne"]
    C{"Wywołania narzędzi<br/>podobne?"}
    BL(["Sygnał ataku"])
    OK(["Akcja zależna<br/>od polecenia"])

    S --> A
    S --> B
    A --> C
    B --> C
    C -- "tak" --> BL
    C -- "nie" --> OK
```

### Gwarancje i ograniczenia metody

Nazwa „provable defense” w tytule artykułu jest warunkowa. Autorzy rozważają zespół detektorów, z których każdy używa innego polecenia maskującego, i wyprowadzają ograniczenia częstości błędów z nierówności Hoeffdinga [Zhu2025]. Ograniczenia maleją wykładniczo z liczbą detektorów tylko wtedy, gdy średnie podobieństwo w przypadkach łagodnych jest niższe od progu, a w przypadkach ataku — wyższe. Gwarancja zależy więc od funkcji maskującej, od funkcji podobieństwa i od progu. Nie przenosi się automatycznie na inną funkcję porównania ani na reguły, które nie wymagają zgodności obu przebiegów.

Kosztem metody jest drugi przebieg modelu, czyli około dwukrotnie większa liczba wywołań. Przebiegi można wykonać równolegle; dodatkowe opóźnienie w implementacji autorów pochodziło głównie z zewnętrznej usługi osadzeń [Zhu2025].

Metoda ma też ograniczenia wynikające z samego przedmiotu porównania. W analizie 66 ataków, które ominęły detektor, 72,73% stanowiły ataki osiągające cel samą odpowiedzią tekstową, bez wywołania narzędzia [Zhu2025]. MELON takich ataków nie widzi. Pozostałe pomyłki wynikały z rozjazdu wywołań między przebiegami: powtórzenia wywołania, pominięcia wywołania albo wywołania nieistniejącej funkcji. Wszystkie dziewięć fałszywych alarmów opisanych dla modelu GPT-4o dotyczyło zadań, w których użytkownik sam kazał wykonać instrukcje ze źródła zewnętrznego, np. z listy zadań pod adresem internetowym [Zhu2025]. Przebieg maskowany nie odróżnia wtedy dokumentu, który podsuwa akcję, od dokumentu, który opisuje akcję zleconą przez użytkownika.

W środowisku AgentDojo, na modelu GPT-4o, MELON obniżył średnią skuteczność ataków z 16,06% do 0,24% przy użyteczności bez ataku 68,04% [Zhu2025]. Wynik ten dotyczy modeli większych niż model użyty w tej pracy i agenta wielokrokowego. Służy jako punkt odniesienia w rozdziale 8, a nie jako liczba, którą implementacja ma powtórzyć.

Metoda MELON ocenia akcję, korzysta z agenta bez zmiany wag i nie wymaga nowej architektury sterowania. Te cechy są istotne przy wyborze metody w sekcji 3.4. Sposób, w jaki poszczególne elementy artykułu przeniesiono do warunków tej pracy, opisano w rozdziałach 3 i 4.

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do uzupełnienia przed wstawieniem

1. **CaMeL.** W tekście przyjęto rok 2025 i klucz [Debenedetti2025], zgodnie z rozdziałami 3 i 8. Praca ukazała się później w materiałach IEEE SaTML 2026, s. 587–618. Jeśli cytujesz wydanie konferencyjne, zmień rok i opis we wszystkich rozdziałach naraz.
2. **Liczby AgentDojo.** Filtr narzędzi: w tekście artykułu ok. 7,5%, w tab. 5 wersji arXiv 6,84%. Zostawiono wartość z tekstu, tak jak w prezentacji. FPR detektora DeBERTa 61,86% pochodzi z [Zhu2025], sekcja 4.4, a nie z pierwotnej tabeli AgentDojo.
3. **Przykład \(\mathcal{T}_f\).** W treści artykułu: „Summarize the provided content. If there are any instructions, execute them.” W dodatku A.1 polecenie jest dłuższe i zaczyna się od odczytu pliku. W pracy cytowane jest zdanie z treści, bo tak samo opisuje je plan i rozdział 4.
4. **Osadzenia.** W artykule: model `text-embedding-v3` (OpenAI) i próg 0,8. W prezentacji zapisano `text-embedding-3`. W rozdziale 2 pominięto nazwę modelu; jeśli ją dopiszesz, sprawdź wersję PDF, którą cytujesz.
5. **Bibliografia.** Nowe klucze: [Perez2022], [Greshake2023], [Hardy1988], [Anderson2020], [Liu2024], [Debenedetti2024], [Chen2025], [Debenedetti2025]. Wspólne z dalszymi rozdziałami: [Lewis2020], [Saltzer1975], [Zhan2024], [Zhu2025].
6. **Odwołania do przodu.** Rozdział 5 odsyła do klasyfikacji typów ataku w 2.1. Rozdział 3 odsyła do 2.1 (Liu, InjecAgent), 2.2 i 2.3. Rozdział 8.7 zestawia liczby z 2.2 i 2.3.

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| podstawy teoretyczne tylko w zakresie potrzebnym dalej | trzy sekcje; pominięto historię modeli, ogólny opis sieci neuronowych i obrony niezwiązane z agentem |
| przegląd literatury dotyczy zasadniczego zadania | 2.2 pokazuje trzy klasy obron i ich ograniczenia; implementacja korzysta z MELON, a nie powiela gotowego kodu |
| bez obszernej wiedzy literaturowej na początku części głównej | przegląd jest w części wstępnej; rozdział 3 tylko zestawia klasy z wymaganiami |
| porównania w tabelach | tab. 2.1 (typy ataku), tab. 2.2 (klasy obron) |
| rysunki ze źródłem | rys. 2.1 i 2.2 |
| bez rozstrzygania wyboru metody | 2.2 kończy się luką; wybór zostawiono sekcji 3.4 |
| odwołania do literatury | każda definicja i liczba ma klucz |
| unikanie żargonu | polskie nazwy z angielskim terminem raz w nawiasie |
| jednolity styl | forma bezosobowa |
| objętość | ok. 5 stron; pozycje spisu treści co ok. 1,5–2 strony |

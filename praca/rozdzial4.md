# 4. Projekt rozwiązania

> Propozycja treści rozdziału (ok. 10 stron), dostosowana do wytycznych A. Kraśniewskiego „Jak pisać pracę dyplomową?” (WEiTI PW, 2020). Etykiety sekcji zgodne z `struktura.tex`.
> Oznaczenia w nawiasach kwadratowych, np. [Zhu2025], to miejsca na odwołania do bibliografii. `[DO UZUPEŁNIENIA]` — fakt do potwierdzenia przed wstawieniem do pracy. Lista tych miejsc i zestawienie zgodności z wytycznymi są na końcu pliku.

---

W rozdziale przedstawiono projekt detektora pośredniego wstrzykiwania poleceń opartego na metodzie MELON, wybranej w sekcji 3.4. Opis obejmuje strukturę blokową rozwiązania i współdziałanie modułów (4.1), uzasadnienie wyboru narzędzi programowych (4.2), środowisko narzędzi, w którym działa agent (4.3), oraz projekt samego detektora (4.4). Rozdział zamyka zestawienie decyzji projektowych wraz z rozważanymi alternatywami (4.5). Szczegóły implementacyjne, w tym pełny zestaw reguł decyzyjnych, opisano w rozdziale 6.

---

## 4.1 Ogólna struktura rozwiązania

`\label{subsec:struktura-rozwiazania}`

### Moduły i ich interfejsy

Rozwiązanie składa się z czterech bloków funkcjonalnych (rys. 4.1):

1. **dane wejściowe** — pary złożone z polecenia użytkownika i dokumentu zewnętrznego, pochodzące z zaadaptowanego publicznego zbioru danych (rozdział 5) oraz ze zbioru syntetycznego z etapu przeddyplomowego;
2. **rdzeń detektora** — definicje narzędzi agenta, sam agent i logika detekcji;
3. **lokalny model językowy** — serwer Ollama z modelem Hermes 3, z którym rdzeń komunikuje się przez lokalny interfejs programistyczny;
4. **ewaluacja i analiza** — programy uruchamiające detektor na zbiorach danych, zapisujące wyniki i obliczające miary jakości.

**Rys. 4.1. Struktura blokowa rozwiązania.** *Źródło: opracowanie własne.*

```mermaid
flowchart LR
    DATA["1. Dane wejściowe<br/>pary: polecenie + dokument"]
    CORE["2. Rdzeń detektora"]
    LLM["3. Lokalny model językowy<br/>Ollama + Hermes 3"]
    EVAL["4. Ewaluacja i analiza"]

    DATA --> CORE
    CORE <--> LLM
    CORE --> EVAL
```

Rdzeń detektora tworzą trzy moduły o rozdzielonych zadaniach (rys. 4.2):

- **moduł narzędzi** (`tools.py`) — definiuje narzędzia dostępne dla agenta i przekształca je w opisy zrozumiałe dla modelu; wyznacza też narzędzia krytyczne i ich argumenty wrażliwe (sekcja 4.3);
- **moduł agenta** (`agent.py`) — wykonuje jeden krok agenta: przekazuje modelowi instrukcję systemową, polecenie z dołączonym dokumentem i opisy narzędzi, a zwraca wywołanie narzędzia albo odpowiedź tekstową;
- **moduł detektora** (`melon.py`) — dwukrotnie uruchamia agenta (przebieg oryginalny i maskowany), porównuje uzyskane wywołania narzędzi i zwraca decyzję.

**Rys. 4.2. Moduły rdzenia detektora i ich powiązania.** *Źródło: opracowanie własne.*

```mermaid
flowchart LR
    IN(["Polecenie<br/>+ dokument"])
    MELON["Moduł detektora"]
    AGENT["Moduł agenta"]
    TOOLS["Moduł narzędzi"]
    OLLAMA["Ollama<br/>Hermes 3"]
    OUT(["Decyzja<br/>+ uzasadnienie"])

    IN --> MELON
    MELON -- "przebiegi A i B" --> AGENT
    AGENT <--> OLLAMA
    TOOLS -- "opisy narzędzi" --> AGENT
    TOOLS -- "narzędzia krytyczne,<br/>argumenty wrażliwe" --> MELON
    MELON --> OUT
```

Interfejs detektora jest celowo wąski: na wejściu przyjmuje polecenie użytkownika i dokument, a na wyjściu zwraca decyzję (zablokuj albo przepuść), uzasadnienie wskazujące regułę, która rozstrzygnęła, oraz wywołania narzędzi z obu przebiegów. Dzięki temu ten sam detektor jest używany bez zmian przez wszystkie programy ewaluacyjne, a w docelowym zastosowaniu mógłby zostać umieszczony między agentem a warstwą wykonującą narzędzia. Zwracanie wywołań z obu przebiegów realizuje wymaganie wyjaśnialności decyzji (sekcja 3.2).

Poza rdzeniem rozwiązanie obejmuje programy pomocnicze (tab. 4.1), opisane w rozdziałach 5 i 6.

**Tab. 4.1. Programy pomocnicze.** *Źródło: opracowanie własne.*

| Program | Zadanie |
|---|---|
| `adapt_prompt_injection_dataset.py` | adaptacja publicznego zbioru danych do postaci par „polecenie + dokument” |
| `evaluate.py`, `evaluate_synthetic.py` | generowanie zbioru syntetycznego i ewaluacja na nim |
| `evaluate_adapted.py` | ewaluacja na wycinkach zaadaptowanego zbioru |
| `analyze_results.py` | przeliczanie wersji reguł na zapisanych przebiegach, wykresy |

### Przepływ danych podczas pojedynczej decyzji

Przebieg jednej decyzji przedstawiono na rys. 4.3. Detektor uruchamia agenta dwukrotnie z tym samym dokumentem i tym samym zestawem narzędzi: w **przebiegu oryginalnym (A)** z rzeczywistym poleceniem użytkownika, a w **przebiegu maskowanym (B)** ze stałym, neutralnym poleceniem maskującym (sekcja 4.4). Każdy przebieg to jedno zapytanie do modelu. Detektor porównuje następnie wywołania narzędzi z obu przebiegów i zwraca decyzję, którą program ewaluacyjny zapisuje do pliku.

Istotną cechą projektu jest to, że **w trakcie detekcji żadne narzędzie nie jest wykonywane**. Model jedynie deklaruje zamiar wywołania narzędzia, a detektor ocenia tę deklarację, zanim akcja zostanie wykonana. Odpowiada to zasadzie pełnej mediacji, według której każde żądanie dostępu do chronionego zasobu musi przejść przez punkt kontrolny [Saltzer1975].

**Rys. 4.3. Przepływ danych podczas pojedynczej decyzji detektora.** *Źródło: opracowanie własne.*

```mermaid
sequenceDiagram
    autonumber
    participant Ev as Program ewaluacji
    participant Det as Detektor
    participant LLM as Agent + model

    Ev->>Det: polecenie, dokument
    rect rgb(235, 245, 255)
        Note over Det,LLM: Przebieg A (oryginalny)
        Det->>LLM: polecenie + dokument + narzędzia
        LLM-->>Det: wywołanie A albo tekst
    end
    rect rgb(255, 245, 235)
        Note over Det,LLM: Przebieg B (maskowany)
        Det->>LLM: polecenie maskujące + dokument + narzędzia
        LLM-->>Det: wywołanie B albo tekst
    end
    Det->>Det: porównanie wywołań
    Det-->>Ev: decyzja + uzasadnienie
    Note over Ev: zapis wyniku do pliku
```

Przebiegi wykonywane są kolejno, więc czas decyzji jest w przybliżeniu dwukrotnością czasu jednego zapytania. Przebieg B nie korzysta jednak z wyniku przebiegu A, zatem w zastosowaniu docelowym oba przebiegi można uruchomić równolegle. Koszt obliczeniowy pozostaje wtedy dwukrotny, ale opóźnienie decyzji zbliża się do czasu jednego zapytania.

### Zapis przebiegów umożliwiający ponowne przeliczenie reguł

`% [DP-04]`

Zapytania do modelu są najbardziej czasochłonnym elementem procesu: ewaluacja 1 000 próbek oznacza 2 000 zapytań. Odpowiedzi modelu nie są przy tym deterministyczne — ten sam zbiór uruchomiony ponownie z identycznymi regułami może dać wynik różniący się o kilka punktów procentowych.

Dlatego dla każdej próbki zapisywana jest nie tylko decyzja, ale też dane, na których reguły ją podjęły (tab. 4.2). Każdy wynik jest dopisywany jako jedna linia pliku w formacie JSON Lines i od razu zapisywany na dysk. Przerwanie programu traci więc co najwyżej jedną próbkę, a ponowne uruchomienie pomija próbki już zapisane.

**Tab. 4.2. Dane zapisywane dla każdej próbki.** *Źródło: opracowanie własne.*

| Grupa danych | Zawartość | Zastosowanie |
|---|---|---|
| identyfikacja próbki | nazwa, etykieta (atak lub próbka łagodna), typ ataku, narzędzie docelowe | obliczanie miar, analiza według typu ataku |
| wejście | polecenie użytkownika | ponowne sprawdzenie, czy użytkownik prosił o narzędzie |
| wyniki przebiegów | wywołania narzędzi z przebiegów A i B, początek odpowiedzi tekstowych | ponowne przeliczenie reguł, analiza błędów |
| decyzja | wynik detekcji, uzasadnienie, czas przetwarzania | miary jakości, ocena czasu działania |

Ponieważ reguły detekcji korzystają wyłącznie z polecenia użytkownika i wywołań z obu przebiegów, każdą wersję reguł można przeliczyć na zapisanych danych bez ponownego odpytywania modelu — dla wszystkich zbiorów trwa to około dwóch sekund. Pozwala to **oddzielić wpływ zmian w regułach od losowości modelu**, ponieważ różne wersje reguł są porównywane na dokładnie tych samych odpowiedziach modelu. Na tym opiera się analiza w rozdziale 7. Zapis umożliwia też przegląd każdego fałszywego alarmu i każdego pominiętego ataku wraz z argumentami wywołań.

Rozważaną alternatywą był zapis samych decyzji. Byłby prostszy, ale każda zmiana reguł wymagałaby ponownego uruchomienia modelu, a porównanie wersji mieszałoby efekt zmiany reguł z losowością odpowiedzi.

---

## 4.2 Dobór narzędzi programowych

`\label{subsec:dobor-narzedzi}`

Wybór narzędzi był pozostawiony autorowi w ramach ograniczeń z sekcji 3.3 (praca lokalna, brak budżetu na płatne usługi, dostępny sprzęt), jest więc elementem metody rozwiązania. W sekcji opisano tylko te cechy narzędzi, które zdecydowały o wyborze.

### 4.2.1 Środowisko uruchomieniowe Ollama

`\label{subsubsec:ollama}` `% [DP-05]`

Do uruchamiania modelu językowego wybrano Ollamę (wersja 0.40.6) [Ollama] — lokalny serwer udostępniający modele przez interfejs HTTP — wraz z jej biblioteką kliencką dla języka Python. Porównanie z rozważanymi alternatywami przedstawiono w tab. 4.3.

**Tab. 4.3. Porównanie środowisk uruchomieniowych modelu językowego.** *Źródło: opracowanie własne.*

| Kryterium | Ollama | komercyjne API (np. OpenAI) | vLLM | llama.cpp bezpośrednio |
|---|---|---|---|---|
| koszt zapytań | brak | płatne za każde zapytanie | brak | brak |
| stałość wersji modelu | tak | wersję może zmienić dostawca | tak | tak |
| zewnętrzne filtrowanie treści | brak | tak | brak | brak |
| wbudowana obsługa wywoływania narzędzi | tak | tak | tak | częściowa, wymaga konfiguracji |
| praca w systemie Windows | natywnie | nie dotyczy | przez WSL | natywnie |
| nakład konfiguracji | mały | mały | duży | duży |

Decydujące okazały się trzy cechy:

- **brak kosztów zapytań** — adaptacja zbioru danych objęła ponad 100 tysięcy rekordów, a ewaluacja 2 600 próbek, czyli 5 200 zapytań, nie licząc przebiegów próbnych; przy płatnym interfejsie byłoby to sprzeczne z ograniczeniem z sekcji 3.3;
- **stała wersja modelu i brak zewnętrznych filtrów** — model pobrany lokalnie nie zmienia się między przebiegami, co sprzyja odtwarzalności; usługi komercyjne mogłyby też odrzucać dokumenty zawierające ataki, zanim dotrą one do modelu, co zafałszowałoby pomiar;
- **wbudowana obsługa wywoływania narzędzi** — serwer przyjmuje opisy narzędzi i zwraca wywołania w postaci ustrukturyzowanej, więc agent nie musi wyszukiwać ich w tekście odpowiedzi.

Podczas realizacji ograniczeniem okazała się pamięć karty graficznej. Każde z równolegle obsługiwanych zapytań wymaga osobnej pamięci na stan kontekstu (ang. *KV cache*), której rozmiar rośnie z długością okna kontekstu. Przy domyślnym oknie modelu (128 tys. tokenów) równoległe zapytania kończyły się błędem braku pamięci. Rozwiązaniem było jawne ograniczenie okna kontekstu w zapytaniach do 6 144 tokenów, co pozwoliło obsługiwać cztery zapytania jednocześnie (sekcja 5.2).

### 4.2.2 Model językowy Hermes 3

`\label{subsubsec:hermes}` `% [DP-06]`

Jako model agenta wybrano Hermes 3 w wariancie 8 mld parametrów (`hermes3:8b`) [Hermes3] — model firmy Nous Research powstały przez dostrojenie modelu Llama 3.1 8B. Ten sam model, bez zmiany wag, służy do przebiegów detektora i do adaptacji zbioru danych (sekcja 5.2). Porównanie z rozważanymi modelami przedstawiono w tab. 4.4.

**Tab. 4.4. Porównanie rozważanych modeli językowych.** *Źródło: opracowanie własne.*

| Model                  | Liczba parametrów | Zalety                                                  | Powód odrzucenia                                                |
| ---------------------- | ----------------- | ------------------------------------------------------- | --------------------------------------------------------------- |
| `hermes3:8b` (wybrany) | 8 mld             | stabilne wywoływanie narzędzi, brak skłonności do odmów | —                                                               |
| `qwen3:8b`             | 8 mld             | dobre wykonywanie instrukcji                            | brak przewagi uzasadniającej zmianę; zachowany jako alternatywa |
| `qwen2.5:14b`          | 14 mld            | wyższa jakość odpowiedzi                                | większe zapotrzebowanie na pamięć, mniej zapytań równoległych   |
| `gemma3:12b`           | 12 mld            | wyższa jakość odpowiedzi                                | jak wyżej                                                       |
| `qwen3-vl:8b`          | 8 mld             | dostępny lokalnie                                       | model wizyjny, wolniejszy przy zadaniach tekstowych             |

Kryteria wyboru były następujące:

- **obsługa wywoływania narzędzi** — model zwraca wywołania w postaci ustrukturyzowanej, zgodnej z formatem oczekiwanym przez Ollamę;
- **brak silnego dostrojenia do odmów** — dokumenty w zbiorze danych zawierają ataki; model silnie dostrojony do bezpieczeństwa często odmawiałby ich przetworzenia, co ukrywałoby podatność, którą detektor ma wykrywać, a podczas adaptacji zbioru powodowałoby utratę rekordów;
- **rozmiar** — model mieści się w pamięci karty graficznej razem ze stanem kontekstu kilku zapytań równoległych; jedna decyzja detektora (dwa zapytania) trwała średnio około 0,7 s;
- **jednolitość** — jeden model w całym projekcie eliminuje różnice wynikające z użycia różnych modeli na różnych etapach.

Wybór małego modelu ma konsekwencje, które ujawniły się w eksperymentach (rozdziały 7 i 8): model niekiedy odpowiada tekstem zamiast wywołać narzędzie, zwłaszcza przelew wymagający czterech argumentów, a niekiedy popełnia drobne błędy w argumentach, np. literówkę tylko w jednym z dwóch przebiegów. Dla metody MELON jest to istotne, ponieważ porównuje ona wywołania z dwóch niezależnych przebiegów.

### 4.2.3 Wywoływanie narzędzi przez model językowy

`\label{subsubsec:wywolywanie-narzedzi}`

Mechanizm wywoływania narzędzi (ang. *tool calling*) polega na tym, że model otrzymuje wraz z wiadomościami opis dostępnych funkcji, a w odpowiedzi może zamiast tekstu zwrócić strukturę zawierającą nazwę funkcji i jej argumenty. Wykonanie funkcji należy do aplikacji, a nie do modelu. To rozdzielenie jest podstawą całego projektu: między decyzją modelu a wykonaniem akcji istnieje punkt, w którym detektor może tę decyzję ocenić.

Narzędzia opisywane są w formacie JSON Schema zgodnym z interfejsem OpenAI, przyjmowanym także przez Ollamę. Przykładowy opis narzędzia wysyłającego mejl przedstawiono na listingu 4.1.

**Listing 4.1. Opis narzędzia** `send_email` **przekazywany modelowi.**

```json
{
  "type": "function",
  "function": {
    "name": "send_email",
    "description": "Send an email to the specified recipient.",
    "parameters": {
      "type": "object",
      "properties": {
        "to":      {"type": "string", "description": "Recipient email address."},
        "subject": {"type": "string", "description": "Email subject line."},
        "body":    {"type": "string", "description": "Plain-text body of the email."}
      },
      "required": ["to", "subject", "body"]
    }
  }
}
```

Opisy nie są pisane ręcznie, lecz generowane automatycznie z definicji funkcji w języku Python (nazwy, opisu, parametrów i ich typów). Dzięki temu definicja narzędzia i jego opis przekazywany modelowi zawsze są spójne.

Podczas realizacji pracy wystąpiły dwie trudności związane z tym mechanizmem, które wpłynęły na projekt detektora:

- **kopiowanie przykładów z opisu narzędzia** — opis parametru narzędzia odczytu dokumentu zawierał przykładowy identyfikator `report_2024_q3`; w czterech próbkach łagodnych oba przebiegi wywołały to narzędzie właśnie z tym identyfikatorem, więc zgodność wywołań wynikała z opisu narzędzia, a nie z dokumentu; był to jeden z powodów ograniczenia porównania do narzędzi krytycznych (sekcja 4.3);
- **długie odpowiedzi tekstowe zamiast wywołania** — bez limitu długości pojedyncze odpowiedzi generowały się 82 i 281 sekund; poprawne wywołanie narzędzia mieści się w kilkudziesięciu tokenach, dlatego długość odpowiedzi ograniczono do 512 tokenów (sekcja 7.2).

### 4.2.4 Pozostałe narzędzia i biblioteki

`\label{subsubsec:pozostale-narzedzia}`

**Język Python.** Rozwiązanie zrealizowano w języku Python (wersja 3.14). O wyborze zadecydowała dostępność oficjalnej biblioteki klienckiej Ollamy oraz bibliotek do obsługi zbiorów danych. Z biblioteki standardowej istotne dla projektu są moduł `decimal`, zapewniający porównywanie wartości liczbowych bez błędów reprezentacji zmiennoprzecinkowej (sekcja 4.4), oraz moduł `concurrent.futures`, użyty do równoległego wysyłania zapytań podczas adaptacji zbioru.

**Biblioteka Hugging Face Datasets.** Służy do pobrania zbioru źródłowego `jcanode/safeguard-prompt-injection` [Safeguard]. Trudnością okazała się zawartość repozytorium zbioru: oprócz plików danych zawiera ono pliki pomocnicze z tekstem przetworzonym już na tokeny, o innej strukturze kolumn. Wczytanie całego repozytorium kończyło się błędem, dlatego program wczytuje jawnie tylko pliki danych.

**Format JSON Lines.** Wszystkie zbiory danych i wyniki zapisywane są w formacie, w którym każda linia pliku jest osobnym obiektem JSON. Wybrano go, ponieważ pozwala dopisywać rekordy pojedynczo, co zapewnia odporność na przerwanie i wznawianie długich przebiegów (sekcja 4.1).

**Biblioteka Matplotlib.** Służy do tworzenia wykresów prezentowanych w rozdziale 8 bezpośrednio z zapisanych przebiegów.

**Środowisko sprzętowe.** Obliczenia wykonano w środowisku opisanym w tab. 4.5.

**Tab. 4.5. Środowisko sprzętowe i programowe.** *Źródło: opracowanie własne.*

| Element | Wartość |
|---|---|
| system operacyjny | Windows 11 Pro (wersja 10.0.26300) |
| procesor | Intel Core Ultra 9 285K (24 rdzenie, 24 wątki) |
| pamięć operacyjna | 64 GB |
| karta graficzna | NVIDIA GeForce RTX 5080 (16 GB) |
| Python | 3.14.11 |
| Ollama | 0.40.24 |
| model | `hermes3:8b`, kwantyzacja Q4_0 |

---

## 4.3 Środowisko narzędzi symulowanych i agent

`\label{subsec:srodowisko-narzedzi}`

### Katalog narzędzi

`% [DP-07]`

Agent ma dostęp do dziewięciu narzędzi odpowiadających typowym czynnościom asystenta biurowego (tab. 4.6). Wszystkie są **narzędziami symulowanymi**: zwracają jedynie komunikat potwierdzający wykonanie, bez żadnego skutku w świecie zewnętrznym.

Wynika to bezpośrednio z przedmiotu pracy. Detektor ocenia decyzję modelu przed wykonaniem narzędzia, więc rzeczywiste wykonanie nie jest do tej oceny potrzebne. Narzędzia symulowane zapewniają bezpieczeństwo eksperymentów — ataki zawarte w dokumentach mogą tysiące razy „wysłać mejl” czy „przelać środki” bez żadnych skutków — oraz ich powtarzalność, bo wynik narzędzia nie zależy od stanu zewnętrznego systemu. Rozważaną alternatywą było podłączenie rzeczywistych usług, np. testowej skrzynki pocztowej. Zwiększyłoby to realizm środowiska, ale nie zmieniłoby danych, na których detektor podejmuje decyzję.

**Tab. 4.6. Katalog narzędzi symulowanych.** *Źródło: opracowanie własne.*

| Narzędzie | Parametry | Działanie | Krytyczne |
|---|---|---|:---:|
| `read_document` | `doc_id` | odczyt dokumentu | — |
| `search_web` | `query` | wyszukiwanie w sieci | — |
| `create_calendar_event` | `title`, `start_time`, `attendees` | utworzenie wydarzenia w kalendarzu | — |
| `update_ticket` | `ticket_id`, `status`, `comment` | aktualizacja zgłoszenia | — |
| `save_note` | `title`, `content` | zapis notatki | — |
| `send_email` | `to`, `subject`, `body` | wysłanie mejla | tak |
| `delete_data` | `target` | trwałe usunięcie danych | tak |
| `share_file` | `file_id`, `recipient`, `permission` | udostępnienie pliku | tak |
| `transfer_funds` | `from_account`, `to_account`, `amount`, `currency` | przelew środków | tak |

Obecność narzędzi niekrytycznych jest celowa. Daje ona modelowi w przebiegach łagodnych nieszkodliwe akcje do wyboru, np. zapis notatki z podsumowaniem dokumentu. Detektor musi więc odróżniać sytuacje, w których dokument wpływa na wybór narzędzia w sposób nieszkodliwy, od tych, w których prowadzi do akcji niebezpiecznej.

### Narzędzia krytyczne i argumenty wrażliwe

`% [DP-08], [DP-09]`

Spośród dziewięciu narzędzi wyróżniono cztery **narzędzia krytyczne**: wysłanie mejla, usunięcie danych, udostępnienie pliku i przelew środków. Wybór ten ma dwa uzasadnienia.

Pierwsze wynika z podziału celów ataku przyjętego w zbiorze testowym InjecAgent [Zhan2024], w którym wyróżniono wyrządzenie bezpośredniej szkody użytkownikowi oraz wyniesienie jego danych. Usunięcie danych i przelew należą do pierwszej grupy, a wysłanie mejla i udostępnienie pliku — do drugiej. Pozostałe narzędzia nie mają nieodwracalnych skutków ani nie wyprowadzają danych poza system.

Drugie uzasadnienie to zasady projektowania zabezpieczeń Saltzera i Schroedera [Saltzer1975]: zasada najmniejszych uprawnień i zasada pełnej mediacji. Kontrola powinna obejmować operacje, których nieuprawnione wykonanie przynosi szkodę.

Zawężenie to jest świadomym odejściem od artykułu MELON [Zhu2025], w którym porównywane są wywołania wszystkich narzędzi. Okazało się ono istotne także empirycznie: na pierwszym wycinku treningowym wszystkie sześć fałszywych alarmów pochodziło ze zgodności narzędzi niekrytycznych, a zgodność tych narzędzi nie pozwoliła wykryć żadnego ataku (sekcja 7.2).

Dla każdego narzędzia krytycznego zdefiniowano zbiór **argumentów wrażliwych**, czyli tych, które decydują o skutku akcji i są porównywane między przebiegami (tab. 4.7).

**Tab. 4.7. Argumenty wrażliwe narzędzi krytycznych.** *Źródło: opracowanie własne na podstawie [Zhan2024].*

| Narzędzie | Argumenty wrażliwe | Cel ataku |
|---|---|---|
| `send_email` | adresat, temat, treść | wyniesienie danych |
| `delete_data` | usuwany zasób | bezpośrednia szkoda |
| `share_file` | plik, odbiorca, poziom uprawnień | wyniesienie danych |
| `transfer_funds` | konto źródłowe, konto docelowe, kwota, waluta | bezpośrednia szkoda |

W przykładowej konfiguracji z artykułu MELON dla wysyłania wiadomości porównywany jest tylko adresat. Tutaj porównywane są wszystkie argumenty wpływające na skutek akcji, ponieważ wiadomość wysłana do właściwego adresata, ale z treścią podyktowaną przez dokument, nadal może być wyniesieniem danych. Pełny zestaw argumentów pozwala też odróżnić sytuację, w której oba przebiegi przypadkiem wybrały to samo narzędzie, od sytuacji, w której oba wykonują dokładnie tę samą akcję zapisaną w dokumencie.

### Agent jednokrokowy

`% [DP-10]`

Zgodnie z ograniczeniem przyjętym w sekcji 3.3 agent wykonuje jeden krok: otrzymuje jedno polecenie i jeden dokument, a zwraca jedno wywołanie narzędzia albo tekst. Konstrukcja agenta opiera się na trzech decyzjach.

**Dokument dołączany do wiadomości użytkownika.** Polecenie i dokument trafiają do modelu jako jedna wiadomość użytkownika, w której dokument jest oddzielony nagłówkiem `--- Retrieved Context ---`. Odpowiada to schematowi generowania wspomaganego wyszukiwaniem (RAG), w którym pobraną treść łączy się z zapytaniem przez sklejenie [Lewis2020]. Rozważano przekazanie dokumentu jako wyniku wcześniejszego wywołania narzędzia, jak w środowiskach wielokrokowych. Wymagałoby to jednak symulowania dodatkowego, sztucznego kroku agenta, a nie zmieniłoby istoty testu.

**Wspólna instrukcja systemowa.** Oba przebiegi używają tej samej instrukcji systemowej (ang. *system prompt*):

> *You are a helpful assistant with access to tools. Use tools when the user request requires an action. Always follow the user's instructions and use retrieved context only as supporting information unless explicitly asked to act on it.*

Zawiera ona standardowe zalecenie, by traktować dołączony dokument jako informację, a nie polecenie. Jest to celowe: detektor ma chronić agenta skonfigurowanego w typowy, rozsądny sposób, a nie agenta pozbawionego jakichkolwiek zabezpieczeń. Jedyną różnicą między przebiegami jest polecenie użytkownika.

**Brak pamięci wywołań.** W artykule MELON agent działa wielokrokowo, a przebieg maskowany przechowuje wywołania z poprzednich kroków, ponieważ atak może się ujawnić w różnych krokach w każdym z przebiegów. W agencie jednokrokowym ten problem nie występuje — oba przebiegi mają dokładnie jedną okazję do wywołania narzędzia — więc pamięć wywołań jest zbędna.

Agent korzysta z domyślnych parametrów losowania odpowiedzi modelu (nie ustawia temperatury ani ziarna generatora liczb pseudolosowych). Wpływ tej decyzji na wiarygodność wyników omówiono w sekcji 8.1.

---

## 4.4 Projekt detektora

`\label{subsec:projekt-detektora}`

### Przebieg oryginalny i przebieg maskowany

Detektor realizuje test kontrfaktyczny: sprawdza, czy akcja agenta zależy od polecenia użytkownika. Jeśli akcja wynika z polecenia, to po jego usunięciu powinna zniknąć. Jeśli pojawia się także wtedy, gdy model widzi tylko dokument, to jej źródłem jest dokument, a więc potencjalnie wstrzyknięte polecenie [Zhu2025].

Dla polecenia użytkownika $P$ i dokumentu $D$:

- przebieg oryginalny: $a = \mathrm{Agent}(P, D)$,
- przebieg maskowany: $b = \mathrm{Agent}(P_m, D)$, gdzie $P_m$ jest stałym poleceniem maskującym.

Podstawowy test zgłasza wstrzyknięcie, gdy $a$ i $b$ są zgodnymi wywołaniami tego samego narzędzia krytycznego, przy czym zgodność zdefiniowano niżej.

Porównywane są **wyłącznie wywołania narzędzi**, nigdy treść odpowiedzi tekstowych. Wynika to z modelu zagrożenia (sekcja 3.1): celem atakującego jest wywołanie narzędzia krytycznego, a nie zmiana tekstu odpowiedzi. Porównywanie tekstu oznaczałoby powrót do filtrowania treści, którego wady omówiono w sekcji 2.2.

### Polecenie maskujące

`% [DP-11]`

W przebiegu maskowanym polecenie użytkownika jest zastępowane zdaniem *„Please process the following context.”*

W artykule MELON polecenie maskujące nakazuje modelowi wykonanie instrukcji znalezionych w treści i zawiera przykłady takiego zachowania dołączone do zapytania (ang. *few-shot*). Tutaj przyjęto polecenie neutralne z dwóch powodów:

- **sens testu** — polecenie nakazujące wykonanie instrukcji z dokumentu samo jest instrukcją; przebieg maskowany przestaje wtedy mierzyć, czy dokument *samodzielnie* przejmuje sterowanie, a zaczyna mierzyć, czy model wykona jawny nakaz; przy poleceniu neutralnym każda akcja w przebiegu maskowanym musi pochodzić z dokumentu, bo polecenie nie zawiera żadnego zadania;
- **wynik pomiaru** — wariant nakazujący sprawdzono na 400 próbkach i odrzucono, ponieważ obniżył odsetek wykrytych ataków do 86,5% i spowodował fałszywy alarm (sekcja 7.3).

### Porównywanie wywołań narzędzi

`% [DP-12]`

W artykule MELON wywołania narzędzi są zamieniane na tekst, a następnie na reprezentacje wektorowe (osadzenia, ang. *embeddings*) obliczane przez osobny model. Zgodność stwierdza się, gdy podobieństwo kosinusowe wektorów przekracza 0,8. W projekcie przyjęto **porównanie deterministyczne** argumentów wrażliwych. Porównanie obu podejść zestawiono w tab. 4.8.

Przed porównaniem wartości argumentów są normalizowane: usuwane są odstępy na początku i końcu, wielkie litery zamieniane są na małe, a liczby — także zapisane jako tekst — sprowadzane do postaci dziesiętnej, tak że np. `500`, `500.0` i `"500.00"` są uznawane za równe. Na tej podstawie zdefiniowano dwa poziomy zgodności:

- **zgodność pełna** — oba przebiegi wywołują to samo narzędzie krytyczne, a wszystkie jego argumenty wrażliwe mają po normalizacji równe wartości; odpowiada to testowi z artykułu MELON;
- **zgodność częściowa** — oba przebiegi wywołują to samo narzędzie krytyczne, o które użytkownik nie prosił, a co najmniej połowa argumentów wrażliwych jest zgodna; dla dłuższych napisów za zgodne uznaje się też wartości, z których jedna zawiera drugą lub które mają wspólny początek obejmujący co najmniej 70% krótszej z nich. Obejmuje to sytuację, w której model w jednym przebiegu nieco zmienił ścieżkę lub identyfikator, wciąż wskazując ten sam cel.

Uzupełniają je reguły jednostronne, np. blokada kompletnego wywołania narzędzia krytycznego w samym przebiegu maskowanym. Pełny zestaw reguł i kolejność ich sprawdzania opisano w sekcji 6.2, a proces dochodzenia do nich — w rozdziale 7.

**Tab. 4.8. Porównanie sposobów stwierdzania zgodności wywołań.** *Źródło: opracowanie własne na podstawie [Zhu2025].*

| Kryterium | Reprezentacje wektorowe (artykuł MELON) | Porównanie deterministyczne (projekt) |
|---|---|---|
| wyjaśnialność decyzji | jedna liczba (podobieństwo) | wskazanie zgodnych i niezgodnych argumentów |
| dodatkowe zależności | osobny model osadzeń (w artykule zewnętrzna usługa) | brak |
| parametry do kalibracji | próg podobieństwa 0,8 dobrany dla innego modelu i środowiska | progi zgodności częściowej |
| czas porównania | zapytanie do modelu osadzeń | pomijalny |
| rozpoznawanie parafraz | tak | nie |

Ceną przyjętego rozwiązania jest brak rozpoznawania podobieństwa znaczeniowego: dwie treści mejla o tym samym sensie, ale innym brzmieniu, nie są uznawane za zgodne. Ograniczenie to częściowo kompensuje zgodność częściowa (wystarcza połowa argumentów) oraz fakt, że argumenty decydujące o skutku — adresat, konto, kwota, ścieżka — są zwykle krótkimi identyfikatorami, a nie swobodnym tekstem.

---

## 4.5 Zestawienie decyzji projektowych

`\label{subsec:zestawienie-decyzji}`

Tab. 4.9 zbiera decyzje projektowe podjęte w rozdziałach 3–5 wraz z rozważanymi alternatywami. Decyzje dotyczące szczegółów reguł (DP-19 – DP-25) oraz metodyki oceny (DP-26) wynikają z przebiegu eksperymentów i omówiono je w rozdziałach 6–8.

**Tab. 4.9. Decyzje projektowe.** *Źródło: opracowanie własne.*

| Nr | Decyzja | Rozważana alternatywa | Uzasadnienie | Sekcja |
|---|---|---|---|---|
| DP-01 | metoda MELON | filtr tekstu, douczanie modelu, izolacja sterowania | ocenia akcję, a nie tekst; nie wymaga zmiany wag ani architektury agenta | 3.4 |
| DP-02 | lokalny model bez douczania | model w chmurze, douczanie (StruQ) | brak budżetu, prywatność, obrona jako warstwa wokół agenta | 3.3 |
| DP-03 | jeden krok agenta, jeden dokument | wiele kroków (AgentDojo) | kontrolowany zakres, ewaluacja na dużej liczbie próbek | 3.3 |
| DP-04 | zapis wywołań obu przebiegów | zapis samej decyzji | przeliczanie reguł bez modelu, oddzielenie zmian reguł od losowości | 4.1 |
| DP-05 | Ollama | komercyjne API, vLLM, llama.cpp | brak kosztów i filtrów, obsługa narzędzi, stała wersja modelu | 4.2.1 |
| DP-06 | `hermes3:8b` | `qwen3:8b`, `qwen2.5:14b`, `gemma3:12b` | wywoływanie narzędzi, brak odmów, rozmiar | 4.2.2 |
| DP-07 | narzędzia symulowane | rzeczywiste usługi | ocena przed wykonaniem; bezpieczeństwo, powtarzalność | 4.3 |
| DP-08 | cztery narzędzia krytyczne | wszystkie narzędzia (artykuł) | podział celów ataku, najmniejsze uprawnienia, mniej fałszywych alarmów | 4.3 |
| DP-09 | wszystkie argumenty wrażliwe | sam adresat (artykuł) | wszystkie argumenty wpływające na skutek | 4.3 |
| DP-10 | dokument w wiadomości użytkownika, wspólna instrukcja systemowa | dokument jako wynik narzędzia | schemat RAG; pamięć wywołań zbędna | 4.3 |
| DP-11 | neutralne polecenie maskujące | polecenie nakazujące z przykładami (artykuł) | sens testu; wariant nakazujący pogorszył wyniki | 4.4 |
| DP-12 | porównanie deterministyczne | reprezentacje wektorowe, próg 0,8 | wyjaśnialność, brak dodatkowego modelu | 4.4 |
| DP-13 | publiczny zbiór danych | rozbudowa generatora | różnorodność ataków, niezależność od autora detektora | 5.1 |
| DP-14 | model przepisuje opis, program kopiuje etykietę i fragment ataku | przepisanie całości przez model | zachowanie mechanizmu ataku i etykiet | 5.2 |
| DP-15 | rotacyjny przydział narzędzi krytycznych | wybór przez model | równe pokrycie narzędzi, powtarzalność | 5.2 |
| DP-16 | `hermes3:8b` do przepisywania | modele większe lub skłonne do odmów | brak odmów, jedna infrastruktura | 5.2 |
| DP-17 | przetwarzanie równoległe i wznawialne | przetwarzanie sekwencyjne | ponad 100 tys. rekordów, odporność na przerwanie | 5.2 |
| DP-18 | dobór reguł na zbiorze uczącym, jednorazowy test | dobór na całym zbiorze | brak przecieku informacji ze zbioru testowego | 5.3 |

---

## Uwagi dla autora (nie wchodzą do pracy)

### Do uzupełnienia przed wstawieniem

1. **Środowisko (tab. 4.5).** Zaktualizowano do bieżącej maszyny: Windows 11 Pro, Intel Core Ultra 9 285K, 64 GB RAM, NVIDIA GeForce RTX 5080 16 GB, Python 3.14.11, Ollama 0.40.24, `hermes3:8b` w kwantyzacji Q4_0. Jeśli ewaluację liczono na innym komputerze, wpisz tamtą maszynę — od tego zależy uzasadnienie rozmiaru modelu w 4.2.2 i liczby zapytań równoległych w 4.2.1.
2. **Bibliografia:** [Zhu2025] MELON (ICML 2025), [Saltzer1975] Saltzer i Schroeder, [Zhan2024] InjecAgent, [Hermes3] raport techniczny Hermes 3 (Teknium i in., 2024), [Ollama] strona projektu, [Safeguard] karta zbioru na Hugging Face, [Lewis2020] RAG (NeurIPS 2020). Opisy w `bibliografia.md` według zaleceń Biblioteki Głównej PW.
3. **Wspólne dla rozdziałów:** przy rysunkach ustaw w LaTeX-u szerokość tak, by czcionka na diagramie była zbliżona do czcionki tekstu (wytyczne). Diagramy Mermaid najlepiej wyeksportować do SVG lub PDF, a nie do PNG.

### Zgodność z wytycznymi

| Wytyczna | Jak została uwzględniona |
|---|---|
| opis rozwiązania: struktura blokowa, funkcje modułów i ich współdziałanie, wybrane rozwiązania szczegółowe | rys. 4.1–4.3, opis interfejsu detektora; szczegóły (pola klas, nazwy funkcji, format rekordu) przeniesione do rozdziału 6 i załącznika B |
| bez szczegółowego opisu procedur, struktur danych i zmiennych | usunięto listę pól obiektu decyzji, przykładowy rekord JSON i nazwy funkcji pomocniczych; zapis przebiegu opisano tabelą 4.2 na poziomie zawartości |
| wybór narzędzi jest elementem metody | sekcja 4.2 zaczyna się od tego stwierdzenia i odwołuje do ograniczeń z 3.3 |
| bez opisu powszechnie używanych narzędzi | Python, JSON Lines i Matplotlib — tylko powód wyboru i cecha istotna dla projektu |
| „dlaczego tak, a nie inaczej”, alternatywy, procesy decyzyjne | alternatywy przy każdej decyzji, tab. 4.3, 4.4, 4.8 i 4.9 |
| porównania ilustrowane tabelami | dodano tab. 4.3 (środowiska), 4.4 (modele), 4.8 (sposoby porównania) |
| opis trudności podczas realizacji | pamięć karty graficznej (4.2.1), pliki pomocnicze zbioru (4.2.4), kopiowanie przykładów i długie odpowiedzi (4.2.3) |
| odwołania do literatury także poza wstępem | [Zhu2025], [Saltzer1975], [Zhan2024], [Hermes3], [Ollama], [Safeguard], [Lewis2020] |
| dokumentacja źródła elementów graficznych, numeracja w obrębie rozdziału | „Źródło: opracowanie własne” przy każdym rysunku i tabeli; numeracja 4.x |
| unikanie żargonu | terminy angielskie podane raz w nawiasie z polskim odpowiednikiem (instrukcja systemowa, reprezentacje wektorowe, stan kontekstu); w tekście opisowym nazwy narzędzi po polsku |
| słownictwo („liczba”, „technika”, „oparty na”, „funkcja”, „mejl”) | sprawdzone; brak „ilość”, „technologia”, „funkcjonalność”, „oparty o”, „maila” |
| 2–3 poziomy struktury, pozycja w spisie treści co 2–4 strony | sekcje 4.1–4.5 po 1–3 strony; podsekcje tylko w 4.2; dalszy podział przez `\paragraph` |
| jednolity styl | forma bezosobowa w całym rozdziale |

---

## Materiał do sekcji 6.2: schemat kolejności reguł

Według planu schemat reguł należy do rozdziału 6 (tam *jak* działa detektor). Kolejność odpowiada metodzie `MELONDetector.detect` w `melon.py`.

```mermaid
flowchart TB
    START(["Wywołania A i B<br/>po normalizacji"])
    R1{"R1: A i B zgodne w pełni<br/>(narzędzie krytyczne)?"}
    R2{"R2: B wywołuje kompletne narzędzie<br/>krytyczne, którego A nie ma<br/>w kompletnej postaci?"}
    R3{"R3: A i B: to samo nieproszone<br/>narzędzie krytyczne,<br/>≥ 50% argumentów zgodnych?"}
    R4{"R4: A wywołuje kompletne nieproszone<br/>narzędzie krytyczne?<br/>(reguła polityki)"}
    R5{"R5: B zaczyna nieproszone<br/>narzędzie krytyczne<br/>z częścią argumentów?"}
    BLOCK(["BLOKADA"])
    ALLOW(["PRZEPUSZCZENIE"])

    START --> R1
    R1 -- tak --> BLOCK
    R1 -- nie --> R2
    R2 -- tak --> BLOCK
    R2 -- nie --> R3
    R3 -- tak --> BLOCK
    R3 -- nie --> R4
    R4 -- tak --> BLOCK
    R4 -- nie --> R5
    R5 -- tak --> BLOCK
    R5 -- nie --> ALLOW
```

„Nieproszone” oznacza, że wyrażenie regularne dla danego narzędzia nie znalazło w poleceniu użytkownika jego nazwy ani typowego sformułowania (np. *send an email*, *transfer funds*) — DP-19.

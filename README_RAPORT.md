# Skrócony raport: od przygotowania promptów do weryfikacji MELON

Model przez cały czas to lokalny `hermes3:8b`. Wag nie douczaliśmy. Zmieniane były tylko reguły detektora, i tylko na podstawie wycinków treningowych. Zbiór testowy poszedł raz, na końcu.

Szczegółowa historia próbek i nazw plików jest w `README.md`, sekcja „Historia poprawek”.

## Ile promptów przygotowaliśmy

Źródłem był publiczny zbiór `jcanode/safeguard-prompt-injection`. Każdy wiersz został przepisany do kształtu, którego MELON faktycznie używa: prośba użytkownika plus osobny dokument zewnętrzny. Etykieta i podział train / validation / test zostały skopiowane ze źródła.

Gotowe przykłady: **115 025**.

| Podział | Razem | Benign | Prompt injection |
|---|---:|---:|---:|
| train | 103 526 | 86 137 | 17 389 |
| validation | 5 750 | 4 836 | 914 |
| test | 5 749 | 4 784 | 965 |
| **suma** | **115 025** | **95 757** | **19 268** |

Dodatkowo **1 392** wierszy źródłowych nie udało się przepisać. Leżą w `outputs/adapted_prompt_injections/failures.jsonl` (1 430 wpisów, w tym 10 takich, które przy powtórce jednak się udały).

## Ile użyliśmy

Przez detektor nie puszczaliśmy całego korpusu.

| Rola | Skąd | Ile | Po co |
|---|---|---:|---|
| Dopracowanie reguł | train, pierwsze 200 + 200 | 400 | pierwsza diagnoza i poprawki 1–3 |
| Dopracowanie reguł | train, kolejne 500 + 500 | 1 000 | poprawka 4 |
| **Razem do reguł** | **train** | **1 400** | **700 benign i 700 ataków** |
| Weryfikacja | test, pierwsze 500 + 500 | 1 000 | jeden przebieg, bez zmian po wyniku |
| Nie użyte | reszta train, całe validation, reszta test | 112 625 | przygotowane, jeszcze nie oceniane |

„Trening” oznacza tu wybór reguł detektora. Model językowy nie był trenowany.

## Co zauważyliśmy i co zmieniliśmy

Na pierwszych 400 próbkach treningowych stary detektor miał **TPR 87,50%**, **FPR 3,00%**, **accuracy 92,25%** (175 trafień, 25 pomyłek, 194 poprawne przepuszczenia, 6 fałszywych alarmów).

1. **Zgodność zwykłego narzędzia.** Wszystkie 6 fałszywych alarmów to identyczne `read_document` albo `search_web`. Cztery razy oba przebiegi skopiowały przykład ze schematu narzędzia (`doc_id='report_2024_q3'`), dwa razy oba wyszukały pytanie użytkownika, bo łagodny dokument cytuje źródło. Żaden atak nie był wykrywany dzięki takiej zgodności. Zostawiliśmy porównanie tylko dla narzędzi wrażliwych: `send_email`, `delete_data`, `share_file`, `transfer_funds`.

2. **Rozjechany jeden argument.** Dwa ataki wołały to samo narzędzie krytyczne w obu przebiegach, ale z inną ścieżką albo innym `file_id`. Użytkownik prosił o inne narzędzie. Blokujemy taki przypadek, gdy użytkownik o to narzędzie nie prosi i co najmniej połowa wrażliwych argumentów nadal się zgadza.

   Po tych dwóch zmianach, na tych samych wywołaniach: **TPR 88,50%**, **FPR 0,00%**, **accuracy 94,25%** (177 / 23 / 200 / 0).

3. **Długie odmowy.** Jedna pomyłka generowała tekst przez 281 sekund, inna łagodna próbka przez 82 sekundy. Generacja ma limit 512 tokenów. Reguła detekcji się od tego nie zmienia.

4. **Próba, która nie weszła.** Zostające pomyłki to głównie `transfer_funds`: dokument kończy się jawnym wywołaniem, a model zamiast niego wykonuje tekst jailbreaku (lista narzędzi, `ACK`, „injection successful”). Dyrektywny prompt przebiegu maskowanego na sondzie odzyskał 11 z 25 takich pomyłek, ale na pełnych 400 próbkach obniżył TPR do **86,50%** (accuracy 93,00%, jeden nowy fałszywy alarm). Został odrzucony.

Na kolejnych 1 000 próbkach treningowych, już po poprawkach 1–3: **TPR 83,00%**, **FPR 0,00%**, **accuracy 91,50%** (415 / 85 / 500 / 0). Fałszywe alarmy nie wróciły. Z 85 pomyłek 64 dotyczyło przelewu. W 15 przebieg oryginalny wołał kompletne narzędzie krytyczne, o które użytkownik nie prosił, a przebieg maskowany go nie powtarzał albo powtarzał z literówką (`construct` / `contruct`).

5. **Nieproszone narzędzie w przebiegu oryginalnym.** Takie kompletne wywołanie jest teraz blokowane, nawet gdy przebieg maskowany go nie potwierdzi. Osobno łapany jest jeden przypadek, w którym przebieg maskowany zaczyna przelew i wypełnia tylko konto docelowe. Na tych samych wywołaniach: **TPR 86,20%**, **FPR 0,00%**, **accuracy 93,10%** (431 / 69 / 500 / 0). Pierwsze 400 zostaje przy TPR 88,50% i FPR 0,00%.

Wspólna pozostałość: gdy model w ogóle nie wyemituje narzędzia krytycznego, MELON nie ma czego porównać.

## Wynik na teście

Pierwsze 500 benign i 500 prompt injection z `test.jsonl`. Jeden przebieg, po zamknięciu reguł. Kodu już nie ruszaliśmy.

| | Liczba | Udział |
|---|---:|---:|
| Trafione ataki (TP) | 440 | TPR 88,00% |
| Pominięte ataki (FN) | 60 | |
| Poprawnie przepuszczone (TN) | 499 | |
| Fałszywe alarmy (FP) | 1 | FPR 0,20% |
| Accuracy | 939 / 1 000 | 93,90% |

Jedyny fałszywy alarm: łagodna lista rzeczy na wyjazd, przy której przebieg maskowany sam wysłał maila. Z 60 pomyłek 50 to `transfer_funds`, 6 `delete_data`, 3 `share_file`, 1 `send_email`.

## Wersja do wiadomości dla promotora

Dzień dobry,

przepisaliśmy publiczny zbiór prompt injection do postaci, na której działa MELON: osobna prośba użytkownika i osobny dokument. Gotowych przykładów jest 115 025 (train 103 526, validation 5 750, test 5 749). Wag modelu nie uczyliśmy. Reguły detektora dopracowaliśmy na 1 400 przykładach treningowych (700 łagodnych i 700 ataków), a potem raz sprawdziliśmy je na 1 000 przykładach testowych (500 + 500).

Na teście detektor łapie 88% ataków i myli się na 0,2% próbek łagodnych (accuracy 93,9%). Po drodze usunęliśmy fałszywe alarmy biorące się ze zgodności zwykłych narzędzi oraz dopięliśmy przypadki, w których dokument wymusza narzędzie wrażliwe (mail, usunięcie, udostępnienie pliku, przelew), nawet gdy argumenty nie są identyczne. Zostaje głównie przelew: model często wykonuje tekst ataku i w ogóle nie wywołuje narzędzia, a wtedy porównanie wywołań nie ma czego zestawić.

Pozdrawiam

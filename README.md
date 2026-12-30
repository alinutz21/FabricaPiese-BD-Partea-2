# FabricaPiese — Proiect Baze de Date, Partea a II-a

> **Atentie.** Acest README este facut de **Grok**. Grok a analizat proiectul, documentatia si cerintele, a creat acest repository pe GitHub, a copiat codul si a facut `git push`. Folderul original al proiectului de pe calculator **nu a fost modificat**.

Proiect realizat pentru disciplina **Baze de date**. Aceasta este **prima experienta a autorului cu Python**.

**Autor:** Oniga Alin Nicolae  
**Tema:** utilizarea bazei de date `FabricaPiese` din Python  
**SGBD:** Microsoft SQL Server  
**Conexiune:** `pyodbc` + ODBC Driver 18 for SQL Server

Documentatia predata de student este in [`README.pdf`](README.pdf). Acest fisier rezuma ce scrie acolo, leaga implementarea de cerintele oficiale si adauga observatiile mele dupa citirea codului.

---

## Ce scrie in documentatia studentului

Documentatia (`README.pdf`) descrie un program de consola care lucreaza cu baza de date `FabricaPiese` din Partea I, aflata pe SQL Server. Conexiunea se face cu `pyodbc`.

Din meniul principal se pot face:

1. afisarea loturilor de productie neinspectate;
2. statistici salariale pe departamente, peste un salariu mediu dat;
3. distribuitorii filtrati dupa status si valoarea comenzilor;
4. adaugarea unei inspectii de calitate;
5. actualizarea starii unei masinarii;
6. stergerea inspectiei unui lot;
7. plasarea unei comenzi;
8. generarea unui raport de vanzari in format CSV.

Tabelele folosite de aplicatie sunt: `Piese`, `Loturi_Productie`, `Inspectii_Calitate`, `Angajati`, `Departamente`, `Masinarii`, `Distribuitori`, `Comenzi` si `Detalii_Comanda`.

### Structura codului, dupa documentatie

| Fisier | Rol |
| --- | --- |
| `main.py` | meniul, citirea datelor si afisarea rezultatelor |
| `db.py` | conexiunea la baza de date |
| `queries.py` | interogarile de consultare |
| `dml.py` | operatiile de modificare, validarile si tranzactia |
| `analytics.py` | prelucrarea datelor cu pandas |

### Validari si tranzactie, dupa documentatie

Inainte de a modifica baza de date, aplicatia verifica tipul si valorile introduse: ID-uri pozitive, formatul datei si valorile permise pentru rezultat si stare. La inspectii se verifica si ca lotul exista si nu a fost deja inspectat, ca rebuturile nu depasesc cantitatea produsa, ca data nu este inaintea productiei si ca angajatul ales este inginer. Valorile sunt trimise catre SQL ca parametri.

Plasarea unei comenzi este facuta intr-o singura tranzactie: se creeaza comanda, se adauga detaliile si se scade stocul. Daca apare o problema, de exemplu stoc insuficient, se face `rollback` si nu ramane nimic salvat pe jumatate.

### Tratarea erorilor, dupa documentatie

Aplicatia trateaza separat erorile de validare (`ValueError`), erorile venite din baza de date (`pyodbc.Error`) si erorile neasteptate. In fiecare caz se afiseaza un mesaj, iar utilizatorul se poate intoarce in meniu fara ca programul sa se opreasca.

### Raportul, dupa documentatie

Raportul se calculeaza din comenzile care nu sunt anulate. Pentru fiecare piesa contine numarul de comenzi, cantitatea vanduta, valoarea totala, pretul mediu pe linie de comanda si ponderea in venit. Rezultatul este salvat in `raport.csv`.

### Rulare, dupa documentatie

Sunt necesare Python, SQL Server cu baza de date din Partea I si driverul ODBC Driver 18 for SQL Server. Numele serverului se modifica in `db.py`, in variabila `SERVER`.

```text
pip install -r requirements.txt
python main.py
```

### Utilizarea instrumentelor AI, dupa documentatie

Studentul declara ca a folosit AI ca suport pentru formatarea consolei cu biblioteca `rich`, pentru debugging, pentru mesajele erorilor de tip `ValueError` si pentru a se familiariza cu limbajul Python.

---

## Ce cred eu despre proiect

Pentru o prima experienta cu Python, proiectul este bine impartit pe module. Meniul, conexiunea, interogarile, modificarile si raportul stau in fisiere separate, iar un cititor poate urmari fluxul fara sa caute totul intr-un singur script.

Aplicatia foloseste in mod real baza din Partea I. Interogarile de consultare reiau cerinte deja existente in `03_Functionality.sql`: loturile neinspectate (cerinta 7), statisticile salariale (cerinta 4) si distribuitorii dupa status si valoare (varianta parametrizata a cerintei 9). Asta leaga cele doua parti ale proiectului, in loc sa inventeze un al doilea domeniu.

Validarile din `dml.py` merg dincolo de un `CHECK` copiat in Python. La inspectie se verifica existenta lotului, unicitatea inspectiei, rolul de inginer, numarul de rebuturi fata de cantitatea produsa si data inspectiei fata de data productiei. La comanda se verifica distribuitorul, existenta piesei, stocul si duplicatele din lista de produse. Valorile intra in SQL prin parametri `?`, nu prin concatenare de stringuri.

Tranzactia de plasare a comenzii este exact exemplul din cerinte: creare comanda, adaugare detalii, actualizare stoc, apoi `commit` sau `rollback`. `OUTPUT INSERTED.id_comanda` este o alegere potrivita pentru SQL Server, ca sa se obtina ID-ul nou fara un al doilea `SELECT`.

Raportul pandas nu copiaza un tabel intreg. Filtreaza comenzile anulate, calculeaza valoarea pe linie, grupeaza pe piesa si adauga ponderea in venitul total. Fisierul `raport.csv` din repository este un exemplu deja generat.

Cateva observatii practice, utile la rulare sau la prezentare:

- Cerintele oficiale mentioneaza PostgreSQL si `psycopg2`, dar sectiunea de conectare spune **Orice SQL DB**. Implementarea foloseste SQL Server si `pyodbc`, in acord cu baza din Partea I. Placeholder-ul corect aici este `?`, nu `%s`.
- In `db.py`, serverul este setat la `BATTLESTATION`, baza la `FabricaPiese`, iar autentificarea este Windows (`Trusted_Connection=yes`). Pe alt calculator trebuie schimbata variabila `SERVER`.
- `requirements.txt` este un freeze complet, inclusiv dependente indirecte (`numpy`, `Pygments`, `markdown-it-py` etc.). Pentru rulare sunt esentiale `pyodbc`, `pandas` si `rich`.
- `FabricaPiese.bat` porneste `venv\Scripts\python.exe`. In acest repository **nu** este inclus folderul `venv`; el trebuie creat local.
- Conexiunea se deschide si se inchide la fiecare operatie, in `try` / `finally`. Asta respecta cerinta de inchidere a resurselor.
- Meniul foloseste `rich` pentru tabele si panouri. Documentatia studentului mentioneaza explicit ajutorul AI la aceasta formatare.
- Aplicatia lucreaza cu 9 din cele 12 tabele. `Furnizori`, `Materii_Prime` si `Consum_Materiale` raman in schema din Partea I, dar nu sunt folosite in meniul Python. Cerintele cer folosirea reala a mai multor tabele si relatii, nu a tuturor.

---

## Legatura cu cerintele oficiale

Cerintele Partii a II-a cer o aplicatie Python care consulta, introduce si modifica date, valideaza intrarile, foloseste cel putin o tranzactie, prelucreaza datele si exporta un raport.

| Cerinta | Cum este acoperita |
| --- | --- |
| Integrarea cu Partea I | Aceeasi baza `FabricaPiese`; interogari preluate din cerintele SQL 4, 7 si 9 |
| Conectare Python – SQL | `get_connection()` in `db.py`; conexiunile si cursoarele se inchid in `finally` |
| Consultarea datelor | Trei interogari cu `JOIN`, `LEFT JOIN`, agregari, `GROUP BY`, `HAVING`, `ORDER BY` |
| Interogare parametrizata | Statisticile salariale (1 parametru) si distribuitorii (2 parametri) |
| DML | `INSERT` inspectie, `UPDATE` stare masinarie, `DELETE` inspectie, plus insert-urile din tranzactie |
| Validare in Python | ID-uri, date, valori permise, existenta entitatilor, reguli de domeniu |
| Tranzactie | Plasarea comenzii: `Comenzi` + `Detalii_Comanda` + scaderea stocului din `Piese` |
| pandas / analiza | Raport de vanzari pe piese, din comenzile neanulate |
| Export | `raport.csv`, cu date agregate si calculate |
| Tratarea erorilor | `ValueError`, `pyodbc.Error` si exceptii neasteptate; meniul continua |
| Livrabile | Cod Python, `requirements.txt`, `raport.csv`, documentatie (`README.pdf`) |

Livrabilele cerute oficial sunt: cod Python, `requirements.txt`, un raport CSV si o documentatie scurta. In repository se afla si scripturile SQL din Partea I, ca baza sa poata fi recreata.

---

## Structura repository-ului

```text
FabricaPiese-BD-Partea-2/
├── main.py
├── db.py
├── queries.py
├── dml.py
├── analytics.py
├── requirements.txt
├── FabricaPiese.bat
├── raport.csv
├── README.pdf
├── README.md
└── sql/
    ├── 01_DDL.sql
    ├── 02_DML.sql
    ├── 03_Functionality.sql
    └── WIPE.sql
```

Scripturile din `sql/` apartin Partii I. `01_DDL.sql` creeaza baza, `02_DML.sql` o populeaza, `03_Functionality.sql` contine cele 10 cerinte SQL, iar `WIPE.sql` sterge baza daca trebuie recreata.

---

## Meniul aplicatiei

| Optiune | Actiune | Tip |
| --- | --- | --- |
| 1 | Loturi de productie neinspectate | `SELECT` + `LEFT JOIN` |
| 2 | Statistici salariale pe departamente | `SELECT` parametrizat, `GROUP BY` / `HAVING` |
| 3 | Distribuitori dupa status si valoare minima | `SELECT` parametrizat, `JOIN` + agregare |
| 4 | Adauga inspectie de calitate | `INSERT` + validari |
| 5 | Actualizeaza starea unei masinarii | `UPDATE` + validari |
| 6 | Sterge inspectia unui lot | `DELETE` |
| 7 | Plaseaza o comanda noua | tranzactie `commit` / `rollback` |
| 8 | Genereaza raport vanzari | pandas + export CSV |
| 0 | Iesire | |

Statusurile acceptate pentru comenzi sunt `Noua`, `In procesare`, `Livrata` si `Anulata`. Starile acceptate pentru masinarii sunt `Activa`, `Mentenanta` si `Defect`. Rezultatul unei inspectii poate fi `Admis` sau `Respins`.

---

## Pregatirea bazei de date

1. SQL Server trebuie sa ruleze, iar ODBC Driver 18 for SQL Server trebuie instalat.
2. In SSMS sau `sqlcmd`, ruleaza in ordine:
   - `sql/01_DDL.sql`
   - `sql/02_DML.sql`
3. Daca baza exista deja si trebuie refacuta, ruleaza intai `sql/WIPE.sql`.
4. In `db.py`, schimba `SERVER` daca instanta locala nu se numeste `BATTLESTATION`.

Datele de test din `02_DML.sql` includ 8 loturi de productie si 7 inspectii, deci lotul 8 apare la optiunea 1 ca neinspectat.

---

## Rulare

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Pe Windows se poate folosi si `FabricaPiese.bat`, dupa ce exista `venv` in acelasi folder.

Dupa optiunea 8, raportul se afiseaza in consola si se salveaza in `raport.csv`.

---

## Observatii despre repository

- Codul Python, `requirements.txt`, `FabricaPiese.bat`, `raport.csv` si `README.pdf` sunt copiate din proiectul studentului, fara modificari.
- Scripturile SQL sunt copiate din Partea I, ca aplicatia sa poata fi pregatita de la zero.
- Folderul `venv` si fisierele `__pycache__` nu sunt urcate pe GitHub.
- README-ul acesta (`README.md`) este scris de Grok pentru GitHub. Documentatia oficiala a studentului ramane `README.pdf`.
- Repository-ul a fost creat si proiectul a fost urcat pe GitHub de Grok.

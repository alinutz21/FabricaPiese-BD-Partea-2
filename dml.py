from datetime import datetime
from db import get_connection

REZULTATE_PERMISE = ("Admis","Respins")
STARI_MASINARIE = ("Activa","Mentenanta","Defect")

def adauga_inspectie_calitate(
        id_lot, id_inginer, data_inspectie, numar_rebuturi, tip_defect, rezultat
):
    if not isinstance(id_lot,int) or id_lot <= 0:
        raise ValueError("id_lot trebuie sa fie un numar intreg pozitiv (> 0)")
    if not isinstance(id_inginer,int) or id_inginer <= 0:
        raise ValueError("id_inginer trebuie sa fie un numar intreg pozitiv (> 0)")

    try:
        data_obj = datetime.strptime(data_inspectie,"%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise ValueError("Data inspectiei trebuie sa fie valida si in formatul YYYY-MM-DD")



    if not isinstance(numar_rebuturi,int) or numar_rebuturi < 0:
        raise ValueError("numar_rebuturi trebuie sa fie un numar intreg >= 0.")

    if tip_defect is not None:
        tip_defect = tip_defect.strip()
        if tip_defect == "":
            tip_defect = None
        elif len(tip_defect) > 100:
            raise ValueError("Tipul defectului nu poate depasi 100 de caractere")

    if rezultat not in REZULTATE_PERMISE:
        raise ValueError("Rezultatul trebuie sa fie 'Admis' sau 'Respins'.")

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT cantitate_produsa, data_productie FROM Loturi_Productie WHERE id_lot = ?",
            (id_lot,),
        )
        lot = cursor.fetchone()
        if lot is None:
            raise ValueError(f"Lotul cu id_lot={id_lot} nu exista")

        cantitate_produsa, data_productie = lot
        if numar_rebuturi > cantitate_produsa:
            raise ValueError(f"Numarul de rebuturi ({numar_rebuturi}) nu poate depasi cantitatea produsa ({cantitate_produsa}).")
        if data_obj < data_productie:
            raise ValueError(f"Data inspectiei ({data_obj}) nu poate fi anterioara datei productiei ({data_productie}).")

        cursor.execute(
            "SELECT id_inspectie FROM Inspectii_Calitate WHERE id_lot = ?",
            (id_lot,),
        )
        inspectie = cursor.fetchone()
        if inspectie is not None:
            raise ValueError(f"Exista deja o inspectie cu id_lot={id_lot}")

        cursor.execute(
            "SELECT functie FROM Angajati WHERE id_angajat = ?",
            (id_inginer,),
        )

        functie = cursor.fetchone()
        if functie is None:
            raise ValueError(f"Nu exista angajatul cu id-ul {id_inginer}")
        if functie[0] != 'Inginer':
            raise ValueError(f"Angajatul cu id-ul {id_inginer} nu are rolul de inginer")

        cursor.execute(
            "INSERT INTO Inspectii_Calitate (id_lot, id_inginer, data_inspectie, numar_rebuturi, tip_defect, rezultat) VALUES (?, ?, ?, ?, ?, ?)",
            (id_lot, id_inginer, data_obj, numar_rebuturi, tip_defect, rezultat),
        )
        conn.commit()
    except Exception:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

def actualizeaza_stare_masinarie(id_masinarie, stare_noua):
    if not isinstance(id_masinarie, int) or id_masinarie <= 0:
        raise ValueError("id_masinarie trebuie sa fie un numar intreg pozitiv (> 0)")
    if stare_noua not in STARI_MASINARIE:
        raise ValueError("Starea noua trebuie sa fie 'Activa', 'Mentenanta' sau 'Defect'")
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE Masinarii SET stare = ? WHERE id_masinarie = ?", (stare_noua, id_masinarie))
        if cursor.rowcount == 0:
            raise ValueError(f"Masinaria cu id_masinarie={id_masinarie} nu exista.")
        else:
            conn.commit()
    except Exception:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

def sterge_inspectie(id_lot):
    if not isinstance(id_lot,int) or id_lot <= 0:
        raise ValueError("id_lot trebuie sa fie un numar intreg pozitiv (> 0)")
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Inspectii_Calitate WHERE id_lot = ?",(id_lot,))
        if cursor.rowcount == 0:
            raise ValueError(f"Nu exista inspectie pentru lotul cu id_lot={id_lot}")
        else:
            conn.commit()
    except Exception:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

# 4. TRANZACTIE: Plasarea unei comenzi (INSERT Comenzi + INSERT Detalii + UPDATE stoc)
def plaseaza_comanda(id_distribuitor, data_comanda, produse):
    if not isinstance(id_distribuitor, int) or id_distribuitor <= 0:
        raise ValueError("id_distribuitor trebuie sa fie un numar intreg pozitiv (> 0)")
    try:
        data_obj = datetime.strptime(data_comanda,"%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise ValueError("Data comenzii trebuie sa fie valida si in formatul YYYY-MM-DD")

    if not isinstance(produse, list) or len(produse) == 0:
        raise ValueError("Comanda trebuie sa contina o lista nevidă de produse.")

    piese_vazute = set()
    for element in produse:
        if not isinstance(element, tuple) or len(element) != 2:
            raise ValueError("Fiecare produs trebuie sa fie o pereche (id_piesa, cantitate).")
        id_piesa, cantitate = element
        if not isinstance(id_piesa, int) or id_piesa <= 0:
            raise ValueError("id_piesa trebuie sa fie un numar intreg pozitiv (> 0)")
        if not isinstance(cantitate, int) or cantitate <= 0:
            raise ValueError("cantitate trebuie sa fie un numar intreg pozitiv (> 0)")
        if id_piesa in piese_vazute:
            raise ValueError("Duplicat in comanda")
        else:
            piese_vazute.add(id_piesa)

    # --- Tranzactia in baza de date ---
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verificam existenta distribuitorului
        cursor.execute(
            "SELECT id_distribuitor FROM Distribuitori WHERE id_distribuitor = ?",
            (id_distribuitor,),
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Distribuitorul cu id_distribuitor={id_distribuitor} nu exista.")

        # Pasul 1 al tranzactiei: cream comanda si luam noul id_comanda
        cursor.execute("""INSERT INTO Comenzi (id_distribuitor, data_comanda, status_comanda)
                OUTPUT INSERTED.id_comanda
                VALUES (?, ?, 'Noua')""",(id_distribuitor, data_obj))
        id_comanda = int(cursor.fetchone()[0])

        # Pasul 2 si 3: pentru fiecare produs, adaugam detaliul si scadem stocul
        for id_piesa, cantitate in produse:
            cursor.execute(
                "SELECT stoc_disponibil, pret_catalog FROM Piese WHERE id_piesa = ?",
                (id_piesa,),
            )
            piesa = cursor.fetchone()
            if piesa is None:
                raise ValueError(f"Piesa cu id_piesa={id_piesa} nu exista.")

            stoc_disponibil, pret_catalog = piesa

            if cantitate > stoc_disponibil:
                raise ValueError(f"Stoc insuficient pentru piesa {id_piesa}: cerut {cantitate}, disponibil {stoc_disponibil}.")
            cursor.execute("INSERT INTO Detalii_Comanda (id_comanda, id_piesa, cantitate, pret_unitar) VALUES (?,?,?,?)",(id_comanda,id_piesa,cantitate,pret_catalog))
            cursor.execute("UPDATE Piese SET stoc_disponibil = stoc_disponibil - ? WHERE id_piesa = ? AND stoc_disponibil >= ?",(cantitate, id_piesa, cantitate),)
            if cursor.rowcount == 0:
                raise ValueError(f"Stoc insuficient pentru piesa {id_piesa}: cerut {cantitate}, disponibil {stoc_disponibil}.")

        conn.commit()
        return id_comanda
    except Exception:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()
    


    

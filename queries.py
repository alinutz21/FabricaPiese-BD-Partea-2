from db import get_connection

STATUSURI = ("Noua", "In procesare", "Livrata", "Anulata")

# 1. Cerinta 7 (fara parametri): Loturile care nu au fost inca inspectate
def get_loturi_neinspectate():
    sql = """
        SELECT lp.id_lot, lp.data_productie, lp.cantitate_produsa,
               p.cod_piesa, p.nume_piesa
        FROM Loturi_Productie lp
        INNER JOIN Piese p ON p.id_piesa = lp.id_piesa
        LEFT JOIN Inspectii_Calitate ic ON ic.id_lot = lp.id_lot
        WHERE ic.id_inspectie IS NULL
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        return rows
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

# 2. Cerinta 4 (1 parametru): Statistici salariale pe departamente
def get_statistici_salariale(prag_mediu):
    sql = """
        SELECT d.nume_departament, d.hala,
	    COUNT(a.id_angajat) AS numar_angajati, 
	    MIN(a.salariu) AS salariu_minim,
	    AVG(CAST(a.salariu AS DECIMAL(10,2))) AS salariu_mediu, 
	    MAX(a.salariu) AS salariu_maxim 
        FROM Departamente d
        INNER JOIN Angajati a ON d.id_departament = a.id_departament
        GROUP BY d.id_departament, d.nume_departament, d.hala
        HAVING AVG(CAST(a.salariu AS DECIMAL(10,2))) >= ?
        ORDER BY salariu_mediu DESC
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql,(prag_mediu,))
        rows = cursor.fetchall()
        return rows
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

def get_distribuitori_comenzi(status, prag_valoare):
    if status not in STATUSURI:
        raise ValueError(f"Status invalid. Alege din {', '.join(STATUSURI)}")
    sql = """
        SELECT d.nume_distribuitor, d.oras,
            COUNT(DISTINCT c.id_comanda) AS numar_comenzi,
            SUM(dc.cantitate * dc.pret_unitar) AS valoare_totala
        FROM Comenzi c
        INNER JOIN Distribuitori d ON d.id_distribuitor = c.id_distribuitor
        INNER JOIN Detalii_Comanda dc ON dc.id_comanda = c.id_comanda
        WHERE c.status_comanda = ?
        GROUP BY d.id_distribuitor, d.nume_distribuitor, d.oras
        HAVING SUM(dc.cantitate * dc.pret_unitar) >= ?
        ORDER BY valoare_totala DESC
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql,(status, prag_valoare))
        rows = cursor.fetchall()
        return rows
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()
import pandas as pd
from db import get_connection

def incarca_date_vanzari():
    sql = """
        SELECT
            c.id_comanda,
            c.data_comanda,
            c.status_comanda,
            d.nume_distribuitor,
            p.cod_piesa,
            p.nume_piesa,
            dc.cantitate,
            dc.pret_unitar
        FROM Comenzi c
        INNER JOIN Detalii_Comanda dc ON dc.id_comanda = c.id_comanda
        INNER JOIN Piese p ON p.id_piesa = dc.id_piesa
        INNER JOIN Distribuitori d ON d.id_distribuitor = c.id_distribuitor
        """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        # cursor.description contine informatii despre fiecare coloana; col[0] este numele ei
        coloane = [col[0] for col in cursor.description]
        return pd.DataFrame.from_records([tuple(row) for row in rows], columns=coloane)
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

def genereaza_raport_vanzari(fisier_csv="raport.csv"):
    df = incarca_date_vanzari()
    if df.empty:
        raise ValueError("Nu exista date de vanzari in baza de date")

    # Convertim pret_unitar din Decimal in float pentru calcule numerice
    df["pret_unitar"] = df["pret_unitar"].astype(float)
    df_active = df[df["status_comanda"] != 'Anulata'].copy()
    if df_active.empty:
        raise ValueError("Nu exista comenzi active pentru raport")
    
    df_active["valoare_linie"] = df_active["cantitate"] * df_active["pret_unitar"]

    # KPI 
    venit_total = float(df_active["valoare_linie"].sum())
    valoare_medie_comanda = float(df_active.groupby("id_comanda")["valoare_linie"].sum().mean())
    raport = df_active.groupby(["cod_piesa","nume_piesa"], as_index = False).agg(
        numar_comenzi = ("id_comanda","nunique"),
        cantitate_vanduta=("cantitate","sum"),
        valoare_totala=("valoare_linie","sum"),
        pret_mediu=("pret_unitar","mean"),
    )

    # Adaugam ponderea fiecarei piese in venitul total (%) si rotunjim la 2 zecimale
    if venit_total > 0:
        raport["pondere_venit_pct"] = (raport["valoare_totala"] / venit_total * 100).round(2)
    else:
        raport["pondere_venit_pct"] = 0.0

    raport["valoare_totala"] = raport["valoare_totala"].round(2)
    raport["pret_mediu"] = raport["pret_mediu"].round(2)

    raport = raport.sort_values(by="valoare_totala",ascending=False)
    raport.to_csv(fisier_csv,index=False,encoding="utf-8")
    return {
        "raport": raport,
        "venit_total": round(venit_total, 2),
        "valoare_medie_comanda": round(valoare_medie_comanda, 2),
        "nr_comenzi_active": int(df_active["id_comanda"].nunique()),
        "fisier": fisier_csv,
    }

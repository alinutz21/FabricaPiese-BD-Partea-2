USE FabricaPiese
GO

-- Cerinta 1:
-- inserarea unei inspectii de calitate 'Admis' pentru lotul 8 (inginerul 5) si actualizarea statusului si datei de livrare pentru comanda 5  
INSERT INTO Inspectii_Calitate (id_lot, id_inginer, data_inspectie, numar_rebuturi, tip_defect, rezultat)
VALUES (8, 5, '2026-12-03', 0, NULL, 'Admis')

UPDATE Comenzi
SET status_comanda = 'Livrata', data_livrare = '2026-12-03'
WHERE id_comanda = 5

-- Cerinta 2:
-- stergerea inspectiei adaugate pentru lotul 8
DELETE FROM Inspectii_Calitate
WHERE id_lot = 8

-- Cerinta 3:
-- Piesele care nu au fost incluse in nicio comanda pana in prezent 
SELECT p.cod_piesa, p.nume_piesa 
FROM Piese p
WHERE NOT EXISTS (SELECT dc.id_piesa FROM Detalii_Comanda dc WHERE dc.id_piesa = p.id_piesa)

-- Cerinta 4:
-- Statistici salariale (numar angajati, minim, mediu, maxim) pentru departamentele cu salariul mediu peste 5500 lei 
SELECT d.nume_departament, d.hala,
	COUNT(a.id_angajat) AS numar_angajati, 
	MIN(a.salariu) AS salariu_minim,
	AVG(a.salariu) AS salariu_mediu, 
	MAX(a.salariu) AS salariu_maxim 
FROM Departamente d
INNER JOIN Angajati a ON d.id_departament = a.id_departament
GROUP BY d.id_departament, d.nume_departament, d.hala
HAVING AVG(a.salariu) >= 5500
ORDER BY salariu_mediu DESC

-- Cerinta 5:
-- Angajatii care castiga peste salariul mediu din fabrica, ordonati descrescator 

SELECT a.nume, a.prenume, a.functie, a.salariu
FROM Angajati a
WHERE a.salariu > (SELECT AVG(salariu) FROM Angajati)
ORDER BY a.salariu DESC

-- Cerinta 6:
-- Clasificarea loturilor de productie in 'Lot Mic', 'Lot Mediu' si 'Lot Mare' impreuna cu piesa aferenta 
SELECT l.id_lot, p.cod_piesa, p.nume_piesa, l.data_productie, l.cantitate_produsa,
       CASE
           WHEN l.cantitate_produsa < 70 THEN 'Lot Mic'
           WHEN l.cantitate_produsa <= 110 THEN 'Lot Mediu'
           ELSE 'Lot Mare'
       END AS eticheta_lot
FROM Loturi_Productie l
INNER JOIN Piese p ON p.id_piesa = l.id_piesa
ORDER BY l.cantitate_produsa DESC

-- Cerinta 7:
-- Loturile de productie care nu au fost inca inspectate de departamentul de calitate 
SELECT lp.id_lot, lp.data_productie, lp.cantitate_produsa, p.cod_piesa, p.nume_piesa 
FROM Loturi_Productie lp
INNER JOIN Piese p ON p.id_piesa = lp.id_piesa
LEFT JOIN Inspectii_Calitate ic ON ic.id_lot = lp.id_lot
WHERE ic.id_inspectie IS NULL

-- Cerinta 8:
-- Costul materiilor prime pe bucata pentru fiecare piesa, folosind materii prime de la furnizori din Cluj-Napoca, Timisoara sau Brasov  
SELECT p.cod_piesa, p.nume_piesa,
       SUM(cm.cantitate_necesara * mp.pret_achizitie) AS cost_materiale
FROM Piese p
INNER JOIN Consum_Materiale cm ON cm.id_piesa = p.id_piesa
INNER JOIN Materii_Prime mp ON mp.id_materie_prima = cm.id_materie_prima
WHERE mp.id_furnizor IN (
    SELECT f.id_furnizor
    FROM Furnizori f
    WHERE f.oras IN ('Cluj-Napoca', 'Timisoara', 'Brasov')
)
GROUP BY p.id_piesa, p.cod_piesa, p.nume_piesa
ORDER BY cost_materiale DESC

-- Cerinta 9:
-- Distribuitorii cu comenzi livrate in valoare de peste 14000 lei, numarul de comenzi si valoarea totala
SELECT d.nume_distribuitor, d.oras,
       COUNT(DISTINCT c.id_comanda) AS numar_comenzi,
       SUM(dc.cantitate * dc.pret_unitar) AS valoare_totala
FROM Comenzi c
INNER JOIN Distribuitori d ON d.id_distribuitor = c.id_distribuitor
INNER JOIN Detalii_Comanda dc ON dc.id_comanda = c.id_comanda
WHERE c.status_comanda = 'Livrata'
GROUP BY d.id_distribuitor, d.nume_distribuitor, d.oras
HAVING SUM(dc.cantitate * dc.pret_unitar) > 14000
ORDER BY valoare_totala DESC

-- Cerinta 10:
-- Loturile produse in octombrie-noiembrie 2026 care au peste 60 de bucati cu piesa, utilaj, operator, inginer si rezultatul inspectiei 

SELECT l.id_lot,p.cod_piesa,p.nume_piesa,m.cod_utilaj,
		op.nume + ' ' + op.prenume AS operator, 
		ing.nume + ' ' + ing.prenume AS inginer,
		data_productie,l.cantitate_produsa, ic.rezultat 
FROM Loturi_Productie l
INNER JOIN Piese p ON l.id_piesa = p.id_piesa
INNER JOIN Masinarii m ON l.id_masinarie = m.id_masinarie
INNER JOIN Inspectii_Calitate ic ON l.id_lot = ic.id_lot
INNER JOIN Angajati op ON l.id_operator = op.id_angajat
INNER JOIN Angajati ing ON ing.id_angajat = ic.id_inginer
WHERE l.cantitate_produsa > 60 AND l.data_productie >= '2026-10-01' AND l.data_productie <= '2026-11-30'
ORDER BY l.data_productie
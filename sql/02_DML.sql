USE FabricaPiese;
GO
-- Datele cu care s-au populat tabelel sunt provenite de la AI pentru convenienta
INSERT INTO Departamente (nume_departament, hala) VALUES
('Prelucrare Sine Profilate', 'Hala 1 - Sine'),
('Prelucrare si Rectificare Sanii', 'Hala 2 - Sanii'),
('Asamblare Module Liniare', 'Hala 3 - Asamblare'),
('Managementul Calitatii (QMM)', 'Laborator Metrologie'),
('Logistica si Aprovizionare', 'Depozit Central Blaj')

INSERT INTO Angajati (id_departament, nume, prenume, functie, salariu, data_angajare) VALUES
(1, 'Moldovan', 'Andrei', 'Operator', 5100.00, '2023-03-15'),
(2, 'Crisan', 'Mihai', 'Operator', 5350.00, '2022-07-01'),
(1, 'Rusu', 'Elena', 'Operator', 4950.00, '2024-01-10'),
(3, 'Badea', 'Vlad', 'Operator', 4800.00, '2024-09-01'),
(4, 'Todor', 'Cristina', 'Inginer', 7600.00, '2021-05-20'),
(4, 'Farcas', 'Alexandru', 'Inginer', 8200.00, '2020-11-12'),
(1, 'Suciu', 'Marius', 'Inginer', 8500.00, '2019-06-01'),
(5, 'Lazar', 'Ioana', 'Inginer', 6800.00, DEFAULT)

INSERT INTO Furnizori (nume_furnizor, cui, telefon, email, oras) VALUES
('Oteluri Speciale Transilvania SA', 'RO18452910', '0742819304', 'vanzari@oteltrans.ro', 'Cluj-Napoca'),
('Bile si Role Precizie Vest SRL', 'RO29341822', '0723415890', 'comenzi@bilerolevest.ro', 'Timisoara'),
('Polimeri si Etansari Tehnice SRL', 'RO34190541', '0745902114', 'office@etansari-ind.ro', 'Brasov'),
('Lubrifianti Industriali Sibiu SA', 'RO41827365', '0728634201', 'contact@lubsibiu.ro', 'Sibiu'),
('Aluminiu Profilat Alba SRL', 'RO50914288', '0749120876', 'sales@aluprofil-alba.ro', 'Alba Iulia')

INSERT INTO Materii_Prime (id_furnizor, nume_materie, unitate_masura, stoc_disponibil, pret_achizitie) VALUES
(1, 'Profil Otel Cf53 pentru Sina', 'kg', 2450.00, 18.50),
(1, 'Bara Otel Rulment 100Cr6', 'kg', 1320.50, 26.00),
(2, 'Bile Otel Precizie Clasa G10', DEFAULT, 85000.00, 0.12),
(2, 'Role Cilindrice Precizie 6mm', DEFAULT, 24000.00, 0.35),
(3, 'Garnitura Raclor Poliuretan', DEFAULT, 6500.00, 4.80),
(3, 'Granule POM Capac Intoarcere', 'kg', 480.00, 21.50),
(4, 'Vaselina Liniara Dynalub 510', 'kg', 190.00, 74.00),
(5, 'Profil Aluminiu Modul Compact', 'm', 320.00, 95.00)

INSERT INTO Masinarii (id_departament, cod_utilaj, nume_masinarie, stare) VALUES
(1, 'ABA-01', 'Masina Rectificat Profile ABA multiLine 4000', 'Activa'),
(1, 'ELB-02', 'Masina Rectificat Plan si Profile ELB-Schliff', 'Activa'),
(1, 'EMA-01', 'Instalatie Calire prin Inductie EMA', 'Activa'),
(2, 'DMG-01', 'Centru Prelucrare CNC DMG Mori DMU 50', 'Activa'),
(2, 'BLH-01', 'Masina Rectificat Profile Blohm Planomat', 'Mentenanta'),
(3, 'ASB-01', 'Statie Semiautomata Asamblare Sanii', DEFAULT),
(1, 'MAE-01', 'Presa Indreptare Automata MAE', 'Defect')

INSERT INTO Piese (cod_piesa, nume_piesa, stoc_disponibil, pret_catalog, observatii) VALUES
('R1605-204-31', 'Sina Profilata cu Bile SNS Marimea 25', 180, 245.00, 'Clasa precizie H, lungime 1000mm'),
('R1651-214-20', 'Sanie Liniara cu Bile FNS Marimea 25', 340, 195.50, NULL),
('R1805-353-31', 'Sina Profilata cu Role RNR Marimea 35', 65, 480.00, 'Sarcina grea, calire prin inductie'),
('R1851-323-10', 'Sanie Liniara cu Role FNS Marimea 35', 95, 420.00, 'Pre-lubrifiata din fabrica'),
('R1512-140-13', 'Ansamblu Surub cu Bile BASA 20x5', 40, 610.00, 'Clasa toleranta T7'),
('R1622-214-20', 'Sanie Liniara Compacta BSCL Marimea 25', 15, 165.00, 'Stoc critic'),
('R1605-104-61', 'Sina Profilata IMS cu Sistem Masurare', DEFAULT, 890.00, 'Lansare Q4 2026, serie prototip')

INSERT INTO Consum_Materiale (id_piesa, id_materie_prima, cantitate_necesara) VALUES
(1, 1, 3.20),
(2, 2, 0.85),
(2, 3, 112.00),
(2, 5, 2.00),
(2, 6, 0.12),
(2, 7, 0.05),
(3, 1, 6.80),
(4, 2, 1.90),
(4, 4, 84.00),
(4, 5, 2.00),
(4, 7, 0.08),
(5, 2, 2.40),
(5, 3, 96.00),
(6, 2, 0.70),
(6, 3, 90.00),
(6, 6, 0.10),
(7, 1, 3.50),
(7, 8, 1.00)

INSERT INTO Loturi_Productie (id_piesa, id_masinarie, id_operator, data_productie, cantitate_produsa) VALUES
(1, 1, 1, '2026-10-05', 80),
(2, 4, 2, '2026-10-10', 150),
(3, 2, 1, '2026-10-18', 45),
(4, 6, 4, '2026-10-25', 100),
(5, 3, 3, '2026-11-02', 60),
(6, 4, 2, '2026-11-10', 90),
(1, 1, 1, '2026-11-20', 110),
(2, 6, 4, '2026-12-01', 120)

INSERT INTO Inspectii_Calitate (id_lot, id_inginer, data_inspectie, numar_rebuturi, tip_defect, rezultat) VALUES
(1, 5, '2026-10-06', 0, NULL, 'Admis'),
(2, 5, '2026-10-11', 2, 'Zgarietura fina cale rulare', 'Admis'),
(3, 6, '2026-10-19', 8, 'Abatere paralelism sina (>0.01mm)', 'Respins'),
(4, 5, '2026-10-26', 0, NULL, 'Admis'),
(5, 6, '2026-11-03', 1, 'Duritate calire neuniforma', 'Admis'),
(6, 6, '2026-11-11', 11, 'Joc axial excesiv sanie', 'Respins'),
(7, 5, '2026-11-21', 0, NULL, 'Admis')

INSERT INTO Distribuitori (nume_distribuitor, cui, telefon, email, oras, adresa) VALUES
('Automatizari Industriale Cluj SRL', 'RO31409821', '0751482910', 'achizitii@autocluj.ro', 'Cluj-Napoca', 'Bd. Muncii nr. 45'),
('Mechatronix Systems Brasov SA', 'RO27651439', '0752904182', 'comenzi@mechatronix.ro', 'Brasov', 'Str. Harmanului nr. 50'),
('CNC Tech Integration Vest SRL', 'RO38912045', '0753219844', 'office@cnctechvest.ro', 'Oradea', 'Calea Borsului nr. 22'),
('Robotic Line Solutions SA', 'RO42109376', '0754883120', 'logistica@roboticline.ro', 'Bucuresti', 'Sos. Industriilor nr. 90'),
('TehnoMotion Nord SRL', 'RO35891204', '0756194032', 'contact@tehnomotion.ro', 'Suceava', 'Str. Traian Vuia nr. 7')

INSERT INTO Comenzi (id_distribuitor, data_comanda, data_livrare, status_comanda) VALUES
(1, '2026-10-15', '2026-10-20', 'Livrata'),
(2, '2026-10-22', '2026-10-28', 'Livrata'),
(3, '2026-11-05', '2026-11-12', 'Livrata'),
(1, '2026-11-18', '2026-11-25', 'Livrata'),
(4, '2026-11-28', NULL, 'In procesare'),
(2, '2026-12-03', NULL, DEFAULT),
(3, '2026-11-10', NULL, 'Anulata')

INSERT INTO Detalii_Comanda (id_comanda, id_piesa, cantitate, pret_unitar) VALUES
(1, 1, 20, 245.00),
(1, 2, 40, 195.50),
(2, 3, 10, 480.00),
(2, 4, 20, 420.00),
(3, 1, 30, 240.00),
(3, 5, 12, 610.00),
(4, 2, 50, 195.50),
(4, 6, 15, 165.00),
(5, 3, 15, 470.00),
(5, 4, 30, 420.00),
(5, 5, 8, 600.00),
(6, 1, 25, 245.00),
(6, 6, 10, 165.00),
(7, 2, 30, 195.50)
GO
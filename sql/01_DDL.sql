CREATE DATABASE FabricaPiese;
GO

USE FabricaPiese;
GO
-- Departamente, Angajati, Piese, Detalii Comenzi
-- Comenzi, Furnizori, Distribuitori, Masinarii,
-- Inspectii calitate,Loturi Productie, Materii Prima, Consum Materiale

-- Structura si resurse
CREATE TABLE Departamente (
    id_departament INT IDENTITY(1,1) PRIMARY KEY,
    nume_departament NVARCHAR(100) NOT NULL UNIQUE,
    hala NVARCHAR(50) NOT NULL
)

CREATE TABLE Angajati (
    id_angajat INT IDENTITY(1,1) PRIMARY KEY,
    id_departament INT NOT NULL,
    nume NVARCHAR(50) NOT NULL,
    prenume NVARCHAR(50) NOT NULL,
    functie NVARCHAR(30) NOT NULL CHECK (functie IN ('Inginer', 'Operator')),
    salariu DECIMAL(10,2) NOT NULL CHECK (salariu > 0),
    data_angajare DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    CONSTRAINT FK_Angajati_Departamente FOREIGN KEY (id_departament)
        REFERENCES Departamente(id_departament)
)

-- Aprovizionare si stocuri materiale
CREATE TABLE Furnizori (
    id_furnizor INT IDENTITY(1,1) PRIMARY KEY,
    nume_furnizor NVARCHAR(100) NOT NULL,
    cui VARCHAR(20) NOT NULL UNIQUE,
    telefon VARCHAR(20) NOT NULL,
    email NVARCHAR(100) NOT NULL UNIQUE,
    oras NVARCHAR(50) NOT NULL
)

CREATE TABLE Materii_Prime (
    id_materie_prima INT IDENTITY(1,1) PRIMARY KEY,
    id_furnizor INT NOT NULL,
    nume_materie NVARCHAR(100) NOT NULL UNIQUE,
    unitate_masura NVARCHAR(20) NOT NULL DEFAULT 'buc',
    stoc_disponibil DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (stoc_disponibil >= 0),
    pret_achizitie DECIMAL(10,2) NOT NULL CHECK (pret_achizitie > 0),
    CONSTRAINT FK_MateriiPrime_Furnizori FOREIGN KEY (id_furnizor)
        REFERENCES Furnizori(id_furnizor)
)

CREATE TABLE Masinarii (
    id_masinarie INT IDENTITY(1,1) PRIMARY KEY,
    id_departament INT NOT NULL,
    cod_utilaj VARCHAR(30) NOT NULL UNIQUE,
    nume_masinarie NVARCHAR(100) NOT NULL,
    stare NVARCHAR(20) NOT NULL DEFAULT 'Activa' CHECK (stare IN ('Activa', 'Mentenanta', 'Defect')),
    CONSTRAINT FK_Masinarii_Departamente FOREIGN KEY (id_departament)
        REFERENCES Departamente(id_departament)
)

-- Productie si calitate
CREATE TABLE Piese (
    id_piesa INT IDENTITY(1,1) PRIMARY KEY,
    cod_piesa VARCHAR(30) NOT NULL UNIQUE,
    nume_piesa NVARCHAR(100) NOT NULL,
    stoc_disponibil INT NOT NULL DEFAULT 0 CHECK (stoc_disponibil >= 0),
    pret_catalog DECIMAL(10,2) NOT NULL CHECK (pret_catalog > 0),
    observatii NVARCHAR(255)
)

CREATE TABLE Consum_Materiale (
    id_piesa INT NOT NULL,
    id_materie_prima INT NOT NULL,
    cantitate_necesara DECIMAL(10,2) NOT NULL CHECK (cantitate_necesara > 0),
    CONSTRAINT PK_Consum_Materiale PRIMARY KEY (id_piesa, id_materie_prima),
    CONSTRAINT FK_Consum_Piese FOREIGN KEY (id_piesa)
        REFERENCES Piese(id_piesa),
    CONSTRAINT FK_Consum_Materii FOREIGN KEY (id_materie_prima)
        REFERENCES Materii_Prime(id_materie_prima)
)

CREATE TABLE Loturi_Productie (
    id_lot INT IDENTITY(1,1) PRIMARY KEY,
    id_piesa INT NOT NULL,
    id_masinarie INT NOT NULL,
    id_operator INT NOT NULL,
    data_productie DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    cantitate_produsa INT NOT NULL CHECK (cantitate_produsa > 0),
    CONSTRAINT FK_Loturi_Piese FOREIGN KEY (id_piesa)
        REFERENCES Piese(id_piesa),
    CONSTRAINT FK_Loturi_Masinarii FOREIGN KEY (id_masinarie)
        REFERENCES Masinarii(id_masinarie),
    CONSTRAINT FK_Loturi_Angajati FOREIGN KEY (id_operator)
        REFERENCES Angajati(id_angajat)
)

CREATE TABLE Inspectii_Calitate (
    id_inspectie INT IDENTITY(1,1) PRIMARY KEY,
    id_lot INT NOT NULL UNIQUE,
    id_inginer INT NOT NULL,
    data_inspectie DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    numar_rebuturi INT NOT NULL DEFAULT 0 CHECK (numar_rebuturi >= 0),
    tip_defect NVARCHAR(100),
    rezultat NVARCHAR(20) NOT NULL CHECK (rezultat IN ('Admis', 'Respins')),
    CONSTRAINT FK_Inspectii_Loturi FOREIGN KEY (id_lot)
        REFERENCES Loturi_Productie(id_lot),
    CONSTRAINT FK_Inspectii_Angajati FOREIGN KEY (id_inginer)
        REFERENCES Angajati(id_angajat)
)

-- Vanzari si livrare
CREATE TABLE Distribuitori (
    id_distribuitor INT IDENTITY(1,1) PRIMARY KEY,
    nume_distribuitor NVARCHAR(100) NOT NULL,
    cui VARCHAR(20) NOT NULL UNIQUE,
    telefon VARCHAR(20) NOT NULL,
    email NVARCHAR(100) NOT NULL UNIQUE,
    oras NVARCHAR(50) NOT NULL,
    adresa NVARCHAR(150) NOT NULL
)

CREATE TABLE Comenzi (
    id_comanda INT IDENTITY(1,1) PRIMARY KEY,
    id_distribuitor INT NOT NULL,
    data_comanda DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    data_livrare DATE,
    status_comanda NVARCHAR(20) NOT NULL DEFAULT 'Noua' CHECK (status_comanda IN ('Noua', 'In procesare', 'Livrata', 'Anulata')),
    CONSTRAINT FK_Comenzi_Distribuitori FOREIGN KEY (id_distribuitor)
        REFERENCES Distribuitori(id_distribuitor),
    CONSTRAINT CK_Comenzi_Date CHECK (data_livrare IS NULL OR data_livrare >= data_comanda)
)

CREATE TABLE Detalii_Comanda (
    id_comanda INT NOT NULL,
    id_piesa INT NOT NULL,
    cantitate INT NOT NULL CHECK (cantitate > 0),
    pret_unitar DECIMAL (10,2) NOT NULL CHECK (pret_unitar > 0),
    CONSTRAINT PK_Detalii_Comanda PRIMARY KEY (id_comanda, id_piesa),
    CONSTRAINT FK_Detalii_Comenzi FOREIGN KEY (id_comanda) 
        REFERENCES Comenzi(id_comanda),
    CONSTRAINT FK_Detalii_Piese FOREIGN KEY (id_piesa)
        REFERENCES Piese(id_piesa)
)
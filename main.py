import os
from datetime import date
from decimal import Decimal

import pyodbc
from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from analytics import genereaza_raport_vanzari
from dml import (
    actualizeaza_stare_masinarie,
    adauga_inspectie_calitate,
    plaseaza_comanda,
    sterge_inspectie,
)
from queries import (
    get_distribuitori_comenzi,
    get_loturi_neinspectate,
    get_statistici_salariale,
)

console = Console()


def citeste_int(mesaj):
    while True:
        text = input(mesaj).strip()
        try:
            return int(text)
        except ValueError:
            console.print("[yellow]Introdu un numar intreg valid.[/]")


def citeste_float(mesaj):
    while True:
        text = input(mesaj).strip()
        try:
            return float(text)
        except ValueError:
            console.print("[yellow]Introdu un numar valid.[/]")


def formateaza_valoare(val):
    if isinstance(val, (Decimal, float)):
        return f"{val:.2f}"
    if isinstance(val, date):
        return val.strftime("%Y-%m-%d")
    if val is None:
        return "-"
    return str(val)


def afiseaza_tabel(randuri, coloane, titlu=None, coloane_dreapta=()):
    tabel = Table(
        title=titlu,
        title_style="bold white",
        box=box.ROUNDED,
        header_style="bold cyan",
        border_style="bright_black",
        row_styles=["none", "dim"],
    )

    for col in coloane:
        aliniere = "right" if col in coloane_dreapta else "left"
        tabel.add_column(col, justify=aliniere)

    for rand in randuri:
        rand_fmt = [escape(formateaza_valoare(val)) for val in rand]
        tabel.add_row(*rand_fmt)

    console.print()
    console.print(tabel)


def afiseaza_meniu():
    optiuni = (
        "[bold cyan]1.[/] Loturi de productie neinspectate [dim](SELECT)[/]\n"
        "[bold cyan]2.[/] Statistici salariale pe departamente [dim](SELECT parametrizat)[/]\n"
        "[bold cyan]3.[/] Distribuitori dupa status si valoare minima [dim](SELECT parametrizat)[/]\n"
        "[bold cyan]4.[/] Adauga inspectie de calitate [dim](INSERT + validari)[/]\n"
        "[bold cyan]5.[/] Actualizeaza starea unei masinarii [dim](UPDATE + validari)[/]\n"
        "[bold cyan]6.[/] Sterge inspectia unui lot [dim](DELETE)[/]\n"
        "[bold cyan]7.[/] Plaseaza o comanda noua [dim](TRANZACTIE commit/rollback)[/]\n"
        "[bold cyan]8.[/] Genereaza raport vanzari cu pandas + export CSV\n"
        "[bold red]0.[/] Iesire"
    )
    console.print(
        Panel(
            optiuni,
            title="[bold white]FabricaPiese - Meniu Principal[/]",
            border_style="cyan",
            box=box.ROUNDED,
            padding=(1, 2),
            expand=False,
        )
    )


def citeste_produse():
    nr_produse = citeste_int("Cate tipuri de piese contine comanda? ")
    if nr_produse <= 0:
        raise ValueError("Comanda trebuie sa contina cel putin un produs.")

    produse = []
    for i in range(1, nr_produse + 1):
        console.print(f"\n[bold cyan]--- Produsul {i} ---[/]")
        id_piesa = citeste_int("ID piesa: ")
        cantitate = citeste_int("Cantitate: ")
        produse.append((id_piesa, cantitate))
    return produse


def main():
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        afiseaza_meniu()
        optiune = input("\nAlege o optiune: ").strip()

        try:
            if optiune == "0":
                console.print("\n[bold cyan]Inchiderea programului...[/]")
                break

            elif optiune == "1":
                loturi = get_loturi_neinspectate()
                if not loturi:
                    console.print("[yellow]Toate loturile sunt inspectate.[/]")
                else:
                    afiseaza_tabel(
                        loturi,
                        ["ID Lot", "Data", "Cantitate", "Cod Piesa", "Nume Piesa"],
                        titlu="Loturi de productie neinspectate",
                        coloane_dreapta=("ID Lot", "Cantitate"),
                    )

            elif optiune == "2":
                prag_mediu = citeste_float("Salariu mediu minim: ")
                statistici = get_statistici_salariale(prag_mediu)
                if not statistici:
                    console.print("[yellow]Nu exista departamente care respecta pragul introdus.[/]")
                else:
                    afiseaza_tabel(
                        statistici,
                        [
                            "Departament",
                            "Hala",
                            "Angajati",
                            "Sal. Min (lei)",
                            "Sal. Mediu (lei)",
                            "Sal. Max (lei)",
                        ],
                        titlu=f"Statistici salariale (mediu >= {prag_mediu:.2f} lei)",
                        coloane_dreapta=(
                            "Angajati",
                            "Sal. Min (lei)",
                            "Sal. Mediu (lei)",
                            "Sal. Max (lei)",
                        ),
                    )

            elif optiune == "3":
                status = input(
                    "Status comanda (Noua / In procesare / Livrata / Anulata): "
                ).strip()
                prag_valoare = citeste_float("Valoare minima (lei): ")
                distribuitori = get_distribuitori_comenzi(status, prag_valoare)
                if not distribuitori:
                    console.print(
                        "[yellow]Nu s-au gasit distribuitori pentru criteriile alese.[/]"
                    )
                else:
                    afiseaza_tabel(
                        distribuitori,
                        [
                            "Distribuitor",
                            "Oras",
                            "Nr. Comenzi",
                            "Valoare Totala (lei)",
                        ],
                        titlu=f"Distribuitori ({escape(status)}, >= {prag_valoare:.2f} lei)",
                        coloane_dreapta=("Nr. Comenzi", "Valoare Totala (lei)"),
                    )

            elif optiune == "4":
                id_lot = citeste_int("ID lot: ")
                id_inginer = citeste_int("ID inginer: ")
                data_inspectie = input("Data inspectiei (YYYY-MM-DD): ").strip()
                numar_rebuturi = citeste_int("Numar rebuturi: ")
                tip_defect = input("Tip defect (lasa gol daca nu exista): ")
                rezultat = input("Rezultat (Admis / Respins): ").strip()
                adauga_inspectie_calitate(
                    id_lot,
                    id_inginer,
                    data_inspectie,
                    numar_rebuturi,
                    tip_defect,
                    rezultat,
                )
                console.print("[bold green]Inspectia s-a inregistrat cu succes.[/]")

            elif optiune == "5":
                id_masinarie = citeste_int("ID masinarie: ")
                stare_noua = input(
                    "Stare noua (Activa / Mentenanta / Defect): "
                ).strip()
                actualizeaza_stare_masinarie(id_masinarie, stare_noua)
                console.print(
                    f"[bold green]Starea masinariei {id_masinarie} a fost actualizata la '{escape(stare_noua)}'.[/]"
                )

            elif optiune == "6":
                id_lot = citeste_int("ID lot pentru care stergi inspectia: ")
                sterge_inspectie(id_lot)
                console.print(
                    f"[bold green]Inspectia lotului {id_lot} a fost stearsa.[/]"
                )

            elif optiune == "7":
                id_distribuitor = citeste_int("ID distribuitor: ")
                data_comanda = input("Data comenzii (YYYY-MM-DD): ").strip()
                produse = citeste_produse()
                id_comanda = plaseaza_comanda(id_distribuitor, data_comanda, produse)
                console.print(
                    f"[bold green]Comanda a fost plasata cu succes! ID comanda: {id_comanda}[/]"
                )

            elif optiune == "8":
                rezultat = genereaza_raport_vanzari("raport.csv")
                randuri_raport = list(
                    rezultat["raport"].itertuples(index=False, name=None)
                )
                afiseaza_tabel(
                    randuri_raport,
                    [
                        "Cod Piesa",
                        "Nume Piesa",
                        "Nr. Comenzi",
                        "Cantitate",
                        "Valoare (lei)",
                        "Pret Mediu (lei)",
                        "Pondere (%)",
                    ],
                    titlu="Raport vanzari pe piese (comenzi neanulate)",
                    coloane_dreapta=(
                        "Nr. Comenzi",
                        "Cantitate",
                        "Valoare (lei)",
                        "Pret Mediu (lei)",
                        "Pondere (%)",
                    ),
                )
                sumar = (
                    f"[bold]Numar comenzi active:[/] {rezultat['nr_comenzi_active']}\n"
                    f"[bold]Venit total:[/] {rezultat['venit_total']:.2f} lei\n"
                    f"[bold]Valoare medie per comanda:[/] {rezultat['valoare_medie_comanda']:.2f} lei\n"
                    f"[bold]Export salvat in:[/] [cyan]{escape(str(rezultat['fisier']))}[/]"
                )
                console.print()
                console.print(
                    Panel(
                        sumar,
                        title="[bold green]Sumar Raport[/]",
                        border_style="green",
                        box=box.ROUNDED,
                        padding=(0, 2),
                        expand=False,
                    )
                )

            else:
                console.print(
                    "[yellow]Optiune invalida. Alege un numar intre 0 si 8.[/]"
                )

        except ValueError as e:
            console.print(f"[bold yellow]\\[Validare][/] {escape(str(e))}")
        except pyodbc.Error as e:
            console.print(f"[bold red]\\[Eroare baza de date][/] {escape(str(e))}")
        except Exception as e:
            console.print(f"[bold red]\\[Eroare neasteptata][/] {escape(str(e))}")

        input("\nApasa Enter pentru a reveni la meniu...")


if __name__ == "__main__":
    main()
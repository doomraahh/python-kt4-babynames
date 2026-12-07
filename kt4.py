# py -m pip install pandas matplotlib

from pathlib import Path
import tkinter as tk

import matplotlib.pyplot as plt
import pandas as pd


YEARS = range(1880, 2011)
DATA = Path(__file__).with_name("babynames")


def ask_year():
    year = None
    window = tk.Tk()
    window.title("КТ №4 — выбор года")
    window.resizable(False, False)

    def submit(event=None):
        nonlocal year
        text = field.get().strip()
        if len(text) == 4 and text.isdecimal() and int(text) in YEARS:
            year = int(text)
            window.destroy()
        else:
            message.config(text="Введите целый год от 1880 до 2010.")
            field.focus_set()
            field.select_range(0, tk.END)

    tk.Label(window, text="Год рождения (1880–2010)").pack(padx=20, pady=(14, 4))
    field = tk.Entry(window, width=24)
    field.pack(padx=20)
    message = tk.Label(window, width=36, fg="#a02020")
    message.pack(padx=12, pady=4)
    buttons = tk.Frame(window)
    buttons.pack(pady=(0, 14))
    tk.Button(buttons, text="Выход", command=window.destroy).pack(side=tk.LEFT, padx=4)
    tk.Button(buttons, text="Показать", command=submit).pack(side=tk.LEFT, padx=4)
    field.bind("<Return>", submit)
    window.bind("<Escape>", lambda event: window.destroy())
    field.focus_set()
    window.mainloop()
    return year


def read_year(year):
    return pd.read_csv(
        DATA / f"yob{year}.txt",
        header=None,
        names=["name", "sex", "births"],
        keep_default_na=False,
    )


def main():
    # число рождений по полу за выбранный год
    year = ask_year()
    if year is None:
        return
    selected = read_year(year).groupby("sex")["births"].sum()
    print(f"1. Число рождений за {year} год")
    print("Девочки —", selected["F"])
    print("Мальчики —", selected["M"])

    # объединяем файлы в один DataFrame
    names = pd.concat([read_year(y).assign(year=y) for y in YEARS], ignore_index=True)
    print("\n2. Строк в общем DataFrame —", len(names))

    # число рождений по годам и полу
    by_sex = names.groupby(["year", "sex"])["births"].sum().unstack()
    plt.figure(figsize=(10, 8))
    plt.subplot(3, 1, 1)
    plt.plot(by_sex.index, by_sex["F"], label="Девочки")
    plt.plot(by_sex.index, by_sex["M"], label="Мальчики")
    plt.title("Число рождений по годам и полу")
    plt.xlabel("Год")
    plt.ylabel("Число рождений")
    plt.ticklabel_format(axis="y", style="plain")
    plt.legend()

    # доля имени в общем числе рождений за этот год
    yearly_total = names.groupby("year")["births"].transform("sum")
    names["proportion"] = names["births"] / yearly_total
    print("\n4. Первые строки со столбцом proportion")
    print(names.head().to_string(index=False))

    # количество и доля для четырёх имён
    chosen = ["Johnny", "Natalie", "Bob", "Roman"]
    trends = names[names["name"].isin(chosen)].groupby(["year", "name"])[
        ["births", "proportion"]
    ].sum()
    for row, column, title, ylabel in [
        (2, "births", "Число рождений для выбранных имён", "Число рождений"),
        (3, "proportion", "Доля выбранных имён среди рождений за год", "Доля, %"),
    ]:
        plt.subplot(3, 1, row)
        values = trends[column].unstack().reindex(YEARS).fillna(0)
        if column == "proportion":
            values = values * 100
        for name in chosen:
            plt.plot(values.index, values[name], label=name)
        plt.title(title)
        plt.xlabel("Год")
        plt.ylabel(ylabel)
        plt.legend()

    # самые популярные имена каждого года
    by_year = names.groupby(["year", "name"], as_index=False)["births"].sum()
    maximum = by_year.groupby("year")["births"].transform("max")
    print("\n6. Самые популярные имена по годам")
    print(by_year[by_year["births"] == maximum].to_string(index=False))

    # по пять популярных и редких имён в каждой группе
    print("\n7. Рейтинги имён за 1880–2010 годы")
    for title, group in [
        ("Все имена", names),
        ("Мужские имена", names[names["sex"] == "M"]),
        ("Женские имена", names[names["sex"] == "F"]),
    ]:
        counts = group.groupby("name", as_index=False)["births"].sum()
        popular = counts.sort_values(["births", "name"], ascending=[False, True])
        rare = counts.sort_values(["births", "name"])
        print(f"\n{title} — самые популярные")
        print(popular.head(5).to_string(index=False))
        print(f"\n{title} — самые редкие")
        print(rare.head(5).to_string(index=False))

    print("\nПоиск имён за 1990 год")
    counts_1990 = names[names["year"] == 1990].groupby("name")["births"].sum()
    for name in ["Pedro", "Greg", "Semen", "Vito", "Jack", "Jim"]:
        print(name, "—", counts_1990.get(name, "нет записи в архиве"))

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()

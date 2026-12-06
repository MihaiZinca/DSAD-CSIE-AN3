# DSAD — ghid complet pentru testul din seminarele 1–3

## Cum folosești ghidul

Profesorul a indicat primele trei seminare. **Seminarul 2 actualizat include pandas, statistică descriptivă, NumPy și Matplotlib.** Ghidul acoperă toate aceste părți. Cele cinci variante ale celorlalte grupe arată cum au fost evaluate operațiile pe CSV-uri: patru sau cinci cerințe, 9 puncte pe cerințe și 1 din oficiu. Programa anunțată și exemplele de subiect sunt repere diferite: exersează tiparele date, apoi parcurge și materia adăugată în notebook.

- **Capitolele 1–5** — pandas, de la citirea datelor la rezultate pe județe și regiuni.
- **Capitolele 6–8** — statistică descriptivă, NumPy, distanțe, grafice și regresie.
- **Capitolele 9–11** — materiale, simulare și rezolvările integrale ale celor cinci teste.

[Seminarul 1](Seminar1/main.py) · [Seminarul 2 actualizat](Seminar2/seminar2.ipynb) · [Seminarul 2, notebook-ul de la clasă](Seminar2/seminar2_cls.ipynb) · [Seminarul 3](Seminar3/seminar3.ipynb) · [README-ul testelor](tests/README.md)

## 1. De la enunț la plan și la primul CSV

Pentru fiecare cerință, stabilește ce reprezintă un rând la intrare și la ieșire, ce cheie leagă fișierele, ce coloane intră în calcul și ce unitate se cere. Localitate → județ implică de obicei agregare. Județ → regiune poate însemna agregare sau alegerea unui județ câștigător.

Fragmentele din ghid indică tabelul de intrare și se folosesc pe setul corespunzător. Pentru exemplele din Seminarul 2, rulează din directorul `Seminar2`.

```python
from pathlib import Path

import numpy as np
import pandas as pd

df = pd.read_csv("data_in/Teritorial_2022.csv", index_col="Indicativ")
Path("data_out").mkdir(exist_ok=True)

print(df.head(), df.tail())
print(df.shape)          # rânduri, coloane
print(df.columns.tolist())
df.info()                # tipuri de date și valori nenule
print(df.describe())     # count, mean, std, min, quartile, max
```

Un **DataFrame** este un tabel. O **Series** are o secvență de valori și etichete. `df["Sal"]` întoarce o Series, iar `df[["Sal"]]` păstrează un DataFrame. Indexul conține etichetele de rând, de exemplu `Indicativ`, `Siruta` sau `CODE`. După `index_col=0`, prima coloană din CSV devine index și dispare din `df.columns`. `reset_index()` o readuce în coloane.

```python
selectie = df[["Judet", "Sal", "PIB", "Export"]]
cluj = df.loc[df["Judet"].eq("Cluj")]
pozitii_10_15 = df.iloc[10:16]  # 10 inclus, 16 exclus, poziții de la 0

peste_media_salariilor = df.loc[df["Sal"].gt(df["Sal"].mean())]

mediana = df["CSom"].median()
conditie = (df["Macroregiunea"] == 1) & (df["CSom"] < mediana)
macro1 = df.loc[conditie, ["Judet", "CSom"]]
macro1_query = df.query("Macroregiunea == 1 and CSom < @mediana")[["Judet", "CSom"]]
```

`loc` selectează după etichetă sau mască, iar `iloc` după poziție. Pentru măști, folosește paranteze și `&`, `|`, `~`. În `query` poți scrie `and` și folosești `@` pentru variabile Python. `isin([...])` verifică apartenența. În notebook, exemplul cu salariul peste medie adaugă și un filtru pe emigranți. Pentru cerința care cere numai salariul peste medie, folosește filtrul simplu de mai sus.

### Exportul cerut la test

```python
# Indexul Indicativ apare ca prima coloană.
selectie.to_csv("data_out/Output1.csv")

# Dacă cheia e deja o coloană, evită indexul implicit în export.
selectie.reset_index().to_csv("data_out/Output2.csv", index=False)
```

Verifică numele exact, antetul, coloanele, ordinea, sortarea și rotunjirea. O Series primește antet prin `.rename("Numele cerut")`. Rotunjește la export dacă este cerut. 1073 folosește `Cerinta1.csv` etc. Celelalte variante folosesc `Output1.csv` etc. Căile relative pornesc din directorul curent. Seminarul 1 folosește folderul `date_in/`, iar Seminarul 2 și testele folosesc `data_in/`.

## 2. Curățare, transformări, rang și pivot

```python
lipsa = df.isna().sum()
print(lipsa[lipsa.gt(0)].sort_values(ascending=False))
print((df.isna().mean() * 100).round(2))
judete_incomplete = df.loc[df.isna().any(axis=1)]
complete = df.dropna()
ambele_prezente = df.dropna(subset=["SpectatoriS", "SalariatiC"])
cel_putin_una = df.dropna(subset=["SpectatoriS", "SalariatiC"], how="all")
print(df.shape, complete.shape)

curat = df.copy()
curat["SpectatoriS"] = df["SpectatoriS"].fillna(df["SpectatoriS"].median())
medie_regiune = df.groupby("Regiunea")["SalariatiC"].transform("mean")
curat["SalariatiC"] = df["SalariatiC"].fillna(medie_regiune)
```

`agg` reduce la un rând pe grup. `transform` întoarce o valoare aliniată fiecărui rând. De aceea poți folosi rezultatul din `transform` la imputare sau la filtrul „peste media propriei regiuni”. Dacă tot grupul are lipsuri, media grupului lipsește și ea. Tema 1 cere apoi media globală din datele observate, cu `.fillna(df["SalariatiC"].mean())` ca pas suplimentar. P2 Alcool cere completarea fiecărui an cu media coloanei anului: `df[ani].fillna(df[ani].mean())`.

Zero se interpretează după enunț. Poate fi valoare reală, lipsă de activitate sau un cod pentru indisponibil. Recapitularea cere, pentru câțiva indicatori, `replace(0, np.nan)` înainte de imputare. Pentru texte folosește `.str.strip()` înainte de grupare dacă există spații. `dropna(thresh=20)` păstrează rânduri cu minimum 20 de valori prezente. `fillna`, `rename` și `drop` întorc rezultatul, deci atribuie-l dacă îl folosești mai departe.

```python
# Folosește unitățile din fișier și protejează împărțirea la zero.
den = curat["SalariatiC"].where(curat["SalariatiC"].ne(0))
curat["PIB_per_salariat"] = curat["PIB"] / den
curat["NivelSalarial"] = pd.qcut(curat["Sal"], q=3,
                                labels=["scazut", "mediu", "ridicat"])
curat["SporPozitiv"] = curat["RS"].apply(lambda valoare: valoare > 0)
curat["SporPozitiv_np"] = np.where(curat["RS"].gt(0), True, False)
# Pentru rezultat boolean, este suficientă și expresia curat["RS"].gt(0).
redenumit = curat.rename(columns={"RN": "RataNatalitate", "Sal": "SalariuMediu"})

top5 = curat.nlargest(5, "PIB")
ultimele5 = curat.nsmallest(5, "Sal")
curat["RangExport"] = curat["Export"].rank(ascending=False, method="min")
```

- `pd.cut` folosește limite fixe. De exemplu `pd.cut(df["Sal"], [-np.inf, 3000, 4000, np.inf], right=False)` include 3.000 în intervalul care începe la 3.000. `pd.qcut` folosește cuantile și poate întâlni limite duplicate la multe egalități.
- Cu `rank(method="min")`, două poziții egale pe primul loc primesc rangul 1, iar următoarea primește 3. `dense` continuă cu 2. Pentru ranguri întregi cu lipsuri folosește `.astype("Int64")`.
- `np.select([conditie1, conditie2], [valoare1, valoare2], default=...)` aplică prima condiție adevărată. `assign` adaugă coloane într-un rezultat nou. `drop(columns=[...])` elimină coloane.
- În Seminarul 2 de la clasă, aria ciocului pinguinului este produs element cu element al celor două coloane. `dot` produce o singură sumă a produselor. Când completezi valorile lipsă pe grup, folosește efectiv rezultatul `fillna`.

```python
medii = df.groupby("Regiunea").agg(
    Sal_mediu=("Sal", "mean"), Somaj_mediu=("CSom", "mean")
)
pib = df.groupby("Macroregiunea")["PIB"].agg(["mean", "median", "std"])
numar = df.groupby("Regiunea").size()
frecvente = df["Regiunea"].value_counts()
export_reg = df.groupby("Regiunea")["Export"].agg(["sum", "mean"])
lider_total = export_reg["sum"].idxmax()
lider_medie = export_reg["mean"].idxmax()

pivot = pd.pivot_table(
    df, index="Macroregiunea", values=["Sal", "Pensie"], aggfunc="mean"
)
```

`size` numără toate rândurile. `count` numără valorile prezente din coloana agregată. `value_counts` sortează implicit după frecvență, iar `groupby().size()` după cheia grupului. Liderul la total poate diferi de liderul la medie. `pivot_table` agregă după `index`, opțional și după o categorie din `columns`.

## 3. Legarea tabelelor și calcule pe rând

```python
# Rulează din tests/S1_1091_Industrie pentru acest exemplu.
industrie = pd.read_csv("data_in/Industrie.csv", index_col="Siruta")
pop = pd.read_csv("data_in/PopulatieLocalitati.csv", index_col="Siruta")

date = industrie.join(pop[["Judet", "Populatie"]])
# Alternativ, inner join numai pentru coduri comune.
comune = industrie.merge(
    pop[["Judet", "Populatie"]], left_index=True, right_index=True
)
# Pentru chei păstrate ca și coloane, folosește merge(on="Siruta").
print(date[["Judet", "Populatie"]].isna().sum())
print(pop.index.is_unique)
```

`join` folosește indexul implicit și păstrează cheile din stânga. `merge` permite să indici cheia și implicit păstrează cheile comune. Pentru localitate → județ → regiune, citește nomenclatorul cu județul în index și folosește `date = date.join(coduri_judete[["Regiune"]], on="Judet")`. Cheile trebuie să aibă același tip și format. Dublurile pot multiplica rândurile. `validate="many_to_one"` în `merge` verifică unicitatea cheii din dreapta. Într-o celulă din Seminarul 3, `join` este apelat fără atribuire, iar `Judet` nu ajunge în tabelul grupat.

```python
activitati = industrie.columns.drop("Localitate")
x = industrie[activitati]

total = x.sum(axis=1)
medie = x.mean(axis=1)
maxim = x.max(axis=1)
dominanta = x.idxmax(axis=1)

rez = industrie.loc[total.gt(0), ["Localitate"]].copy()
rez["Total"] = total
rez["Dominanta"] = dominanta
rez = rez.sort_values("Total", ascending=False)

procente = x.div(total.where(total.ne(0)), axis=0) * 100
# În M4 Turism se cere explicit zero pentru rândurile fără capacitate.
procente.loc[total.eq(0), :] = 0
```

La o reducere precum `sum`, `axis=1` parcurge coloanele fiecărui rând, iar `axis=0` parcurge rândurile fiecărei coloane. La `.div(serie, axis=0)`, seria se aliniază după indexul rândurilor. Cu `axis=1`, seria se aliniază după numele coloanelor. `mul` urmează aceeași regulă. Pandas aliniază după index și la atribuirea coloanei `rez["Total"] = total`.

`max` întoarce valoarea, `idxmax` întoarce eticheta. `idxmin(axis=1)` este anul minim când coloanele sunt ani. La egalitate câștigă primul candidat în ordinea curentă. Pentru rânduri numai cu zero, filtrează întâi când enunțul cere omiterea. `df[ani].gt(0).all(axis=1)` cere consum pozitiv în toți anii. `any(axis=1)` cere cel puțin un an.

## 4. Rate și maxime locale, județene și regionale

```python
# Exemplu pe tabelul Industrie deja legat de populație.
g = date.groupby("Judet")[list(activitati) + ["Populatie"]].sum()
total_judet = g[activitati].sum(axis=1)
rata_judet = (total_judet / g["Populatie"]).sort_values(ascending=False)
pe_activitate = g[activitati].div(g["Populatie"], axis=0)
dominanta_judet = g[activitati].idxmax(axis=1)
```

Pentru rata județeană însumezi numărătorul și numitorul pe județ, apoi împarți. Dacă ratele locale sunt `10/100` și `90/300`, media simplă e 20%, iar rata întregului grup e `100/400 = 25%`. Înmulțești cu 100 pentru procent, cu 1.000 pentru o rată la 1.000 de persoane, cu 1.000.000 pentru conversia din milioane de euro. În Mișcarea naturală, mortalitatea infantilă se raportează la născuții vii, pe când sporul natural se raportează la populație.

Domeniul filtrului depinde de cerință. În 1085, la cifra de afaceri pe salariat păstrezi localitățile cu salariați. La rata județeană, și localitățile fără salariați trebuie să contribuie la numitor. La o împărțire cu numitor zero, enunțul poate cere omiterea, un rezultat gol sau zero.

```python
# Exemplu pe datele Firme deja legate de populație, cu Siruta drept index.
eligibile = firme.loc[firme["Populatie"].gt(0)].copy()
eligibile["ProfitLoc"] = eligibile["TotalProfit"] / eligibile["Populatie"]
coduri = eligibile.groupby("Judet")["ProfitLoc"].idxmax()
localitati = coduri.map(eligibile["DenLocalitate"]).rename("Localitate")

# Dacă ai un tabel de rate cu index Judet, coloană Regiune și ani în coloane:
lideri = pe_judet.groupby("Regiune")[ani].idxmax()
```

În al doilea fragment obții județul câștigător pentru fiecare regiune și an. Cu index implicit ai primi poziții, deci pune codul relevant în index. Pentru mai mulți indicatori și nume în loc de cod, folosește `coduri_df.apply(lambda col: col.map(tabel["Localitate"]))`. În PIB 1091, ultimul rezultat conține coduri de țară. În P2 Alcool și 1073 se cer denumiri. Pentru grupare după două chei folosești `groupby(["Regiune", "Judet"])`, apoi `reset_index()` dacă ai nevoie de chei ca și coloane.

## 5. Ponderare și indice de localizare

```python
# Exemplu pe tabelul Industrie legat de populație.
produse = date[activitati].mul(date["Populatie"], axis=0)
numarator = produse.groupby(date["Judet"]).sum()
numitor = date.groupby("Judet")["Populatie"].sum()
medii_ponderate = numarator.div(numitor.where(numitor.ne(0)), axis=0)

# Aceeași formulă pe un singur grup de date complete.
grup = date.groupby("Judet").get_group(date["Judet"].dropna().iloc[0])
medii_grup = np.average(grup[activitati], axis=0, weights=grup["Populatie"])
```

Media ponderată este suma produselor `valoare × pondere` împărțită la suma ponderilor. Pentru 10 și 30 cu ponderile 100 și 300, obții 25. În Firme, ponderea e populația. În M1 Agricultură e suprafața, iar grupurile fără suprafață se omit. Coloana de pondere intră în numitor și se exclude din lista indicatorilor, dacă enunțul nu îi cere propria medie. Calculele presupun valori disponibile sau deja tratate conform enunțului.

```python
# g are câte un rând pe județ și totaluri pe activități.
pondere_activitate = g[activitati].div(g[activitati].sum(), axis=1)
pondere_populatie = g["Populatie"] / g["Populatie"].sum()
il = pondere_activitate.div(pondere_populatie, axis=0)
specializare = pd.DataFrame({
    "IL_max": il.max(axis=1), "Activitate": il.idxmax(axis=1)
}).sort_values("IL_max", ascending=False)
```

Indicele de localizare compară ponderea unui județ într-o activitate cu ponderea sa în populație. Dacă sunt 3% și 1%, indicele e 3. În Seminarul 3 și M4 calculezi indicele. În 1086 Energie îl primești deja și calculezi, printre altele, coeficientul de variație.

## 6. Statistică descriptivă din Seminarul 2

Media folosește toate valorile și este sensibilă la extreme. Mediana e cuantila 50%. Q1 și Q3 delimitează jumătatea centrală a distribuției. Abaterea standard măsoară dispersia în unitatea variabilei. Coeficientul de variație o raportează la medie.

```python
coloane = ["Sal", "PIB", "CSom", "Pensie", "Export"]
corr = df[coloane].corr()
masca = np.triu(np.ones(corr.shape, dtype=bool), k=1)
perechi = corr.where(masca).stack()
if not perechi.empty:
    pereche = perechi.abs().idxmax()
    print(pereche, perechi.loc[pereche])  # păstrează semnul original

numerice = df.select_dtypes(include="number").drop(
    columns=["Macroregiunea", "RangExport"], errors="ignore"
)
medii = numerice.mean()
cv_procente = numerice.std(ddof=1).div(medii.where(medii.ne(0))) * 100

q1, q3 = df["PIB"].quantile([0.25, 0.75])
iqr = q3 - q1
jos = q1 - 1.5 * iqr
sus = q3 + 1.5 * iqr
extreme = df.loc[df["PIB"].lt(jos) | df["PIB"].gt(sus), ["Judet", "PIB"]]
```

- Pearson variază de la −1 la 1 și măsoară relația liniară. Pentru cea mai puternică pereche folosești valoarea absolută. Triunghiul superior fără diagonală elimină autocorelațiile și perechile duplicate. Corelația singură nu stabilește cauzalitatea.
- Cu `ddof=1` varianța împarte la `n−1`, cu `ddof=0` la `n`. Pandas folosește implicit 1 la `std`, NumPy 0. În 1086, exemplul cere practic 1. Tema 1 cere explicit 0. Un CV cu medie zero este nedefinit. Înmulțește cu 100 doar pentru CV exprimat în procente.
- Regula IQR marchează valori din afara intervalului `[Q1−1.5×IQR, Q3+1.5×IQR]`. Un punct marcat merită inspectat. Păstrează-l dacă enunțul cere numai identificarea.

## 7. NumPy și distanțe

Pentru `df["Sal"].to_numpy()`, `shape` este de forma `(n,)` și `ndim` este 1. Pentru `df[["Sal", "PIB"]].to_numpy()`, forma este `(n, 2)` și `ndim` este 2. `dtype` arată tipul elementelor. După conversie, NumPy lucrează după poziție. Păstrează ordinea rândurilor când aplici masca sau indicii în pandas.

```python
sal = df["Sal"].to_numpy()
print(sal.shape, sal.dtype, sal.ndim)
print(np.mean(sal), np.median(sal), np.min(sal), np.max(sal))
print(np.std(sal), np.std(sal, ddof=1), df["Sal"].std())

p75 = np.percentile(sal, 75)
masca = sal > p75
print(masca.sum(), df["Judet"].to_numpy()[masca])

semn = np.where(df["RS"].to_numpy() > 0, "Pozitiv", "Nepozitiv")
print(np.unique(semn, return_counts=True))

idx_top = np.argsort(df["Export"].to_numpy())[::-1][:5]
print(df["Judet"].iloc[idx_top].tolist())

spect = df["SpectatoriS"].to_numpy()
print(np.mean(spect), np.nanmean(spect), np.nanstd(spect))
print(df["Judet"].iloc[np.flatnonzero(np.isnan(spect))].tolist())
```

`mean` NumPy propagă NaN, `nanmean` ignoră valorile lipsă. Există și `nanstd`, `nanmedian`, `nanpercentile`. Pentru sortări sau calcule pe tablouri cu lipsuri, tratează lipsurile înainte. Dacă toate valorile lipsesc, media rămâne nedefinită. `argsort` întoarce pozițiile în ordinea sortării.

### Broadcasting, standardizare și matrice

```python
coloane_x = ["Sal", "PIB", "CSom", "Pensie"]
date_x = df[coloane_x].dropna()
X = date_x.to_numpy()
Xc = X - X.mean(axis=0)
std = X.std(axis=0)
amplitudine = X.max(axis=0) - X.min(axis=0)

# Formulele presupun coloane cu abatere și amplitudine nenule.
Z = Xc / std
X_minmax = (X - X.min(axis=0)) / amplitudine

R = np.corrcoef(X, rowvar=False)
A = X.T @ X
C = np.cov(X, rowvar=False)

print(Z.mean(axis=0), Z.std(axis=0))
print(X_minmax.min(axis=0), X_minmax.max(axis=0))
print(np.allclose(R, date_x.corr().to_numpy()))
print(np.allclose(A, A.T), np.allclose(C, C.T))
```

- **Centrarea** scade media, deci fiecare coloană ajunge la medie aproximativ zero. Broadcasting aplică automat vectorul mediilor fiecărui rând.
- **Z-score** este `(x−medie)/std`. Un scor 2 înseamnă două abateri standard peste medie. Verificarea folosește același `ddof` ca standardizarea.
- **Min-max** este `(x−min)/(max−min)`. Valoarea minimă ajunge la 0, maxima la 1. Pentru coloane constante stabilește o convenție sau exclude-le din transformare.
- Dacă X are forma `(n, p)`, `X.T @ X` are forma `(p, p)` și este simetric. `@` face produs matriceal. `*` face produs element cu element. Covarianța folosește date centrate. Pentru date standardizate cu `ddof=0`, `Z.T @ Z / n` dă corelația, formula din Tema 1.
- `rowvar=False` indică variabile pe coloane. Pentru a compara NumPy și pandas pe date cu lipsuri, folosește același set de rânduri complete. `df.corr()` poate folosi un set diferit de rânduri pentru fiecare pereche.

### Distanța euclidiană și funcțiile auxiliare

```python
from scipy.spatial.distance import cdist

# Pornind de la X sau de la matricea standardizată Z:
D = cdist(Z, Z, metric="euclidean")
distante = pd.DataFrame(D, index=date_x.index, columns=date_x.index)
print(np.allclose(D, D.T), np.allclose(np.diag(D), 0))
```

Distanța este rădăcina sumei pătratelor diferențelor. Între (0, 0) și (3, 4) este 5. Seminariul 1 completează coloanele numerice cu mediile lor înainte de calcul. Standardizarea împiedică indicatorii cu scară numerică foarte mare să domine comparația. În Tema 1, la căutarea celui mai apropiat vecin pentru o regiune românească, selecția candidaților trebuie să includă numai alte țări.

În [functii.py](Seminar2/data_in/functii.py), `nan_replace(x)` înlocuiește în loc elementele NaN cu media coloanei, `salvare_matrice` pune etichete și exportă CSV, iar `calcul_inertii(x, y)` calculează suma distanțelor pătratice față de centrul global și, separat, față de centrele fiecărui grup. Centrul este vectorul mediilor pe coloane. Inerția mare înseamnă dispersie mai mare pe scara folosită. Notebook-ul actualizat nu apelează direct aceste funcții.

## 8. Matplotlib și exerciții integrate

`fig` reprezintă figura întreagă. Un `ax` reprezintă un panou. Histograma arată distribuția unei variabile, scatterul relația dintre două variabile, barele compară categorii, iar boxplotul compară distribuții. Pe scara logaritmică folosești valori strict pozitive. Ea face diferențele relative mai ușor de vizualizat când valorile diferă mult ca mărime.

```python
import matplotlib.pyplot as plt

fig, axes = plt.subplots(2, 2, figsize=(10, 8))
ax = axes[0, 0]
ax.hist(df["Sal"].dropna(), bins=10, edgecolor="black")
ax.axvline(df["Sal"].mean(), color="red", linestyle="--", label="Media")
ax.set(title="Distribuția salariilor", xlabel="Sal", ylabel="Număr de județe")
ax.legend()

ax = axes[0, 1]
sc = ax.scatter(df["Sal"], df["PIB"], c=df["Macroregiunea"], cmap="viridis")
fig.colorbar(sc, ax=ax, label="Macroregiunea")
ax.set(title="Salariu și PIB", xlabel="Sal", ylabel="PIB")
for _, rand in df.nlargest(3, "PIB").iterrows():
    ax.annotate(rand["Judet"], (rand["Sal"], rand["PIB"]),
                xytext=(5, 5), textcoords="offset points")

ax = axes[1, 0]
top = df.nlargest(10, "PIB").sort_values("PIB")
ax.barh(top["Judet"], top["PIB"])
ax.set(title="Top 10 PIB", xlabel="PIB")

ax = axes[1, 1]
grupe = [(str(nume), g.dropna().to_numpy())
         for nume, g in df.groupby("Macroregiunea")["CSom"]]
ax.boxplot([valori for _, valori in grupe])
ax.set_xticks(range(1, len(grupe) + 1))
ax.set_xticklabels([nume for nume, _ in grupe])
ax.set(title="CSom pe macroregiuni", xlabel="Macroregiune")

fig.tight_layout()
fig.savefig("data_out/rezumat.png", dpi=150, bbox_inches="tight")
plt.show()
```

Pentru o diagramă cu bare grupate, calculează mediile pe regiune, creează pozițiile cu `np.arange(len(medii))`, apoi desenează două seturi de bare cu decalaje `x - latime/2` și `x + latime/2`. Pentru a compara axe, desenează același scatter în două panouri și aplică `ax.set_xscale("log")` pe cel logaritmic. În boxplot, linia centrală este mediana, iar cutia merge de la Q1 la Q3.

```python
# Heatmap pentru R și coloane_x din capitolul 7.
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(R, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(coloane_x)))
ax.set_xticklabels(coloane_x, rotation=45, ha="right")
ax.set_yticks(range(len(coloane_x)))
ax.set_yticklabels(coloane_x)
for i in range(R.shape[0]):
    for j in range(R.shape[1]):
        ax.text(j, i, f"{R[i, j]:.2f}", ha="center", va="center")
fig.colorbar(im, ax=ax, label="Corelație")
fig.tight_layout()
```

### Regresie simplă și interpretare

```python
perechi = df[["Sal", "PIB"]].dropna()
panta, intercept = np.polyfit(perechi["Sal"], perechi["PIB"], 1)
x_linie = np.linspace(perechi["Sal"].min(), perechi["Sal"].max(), 100)

fig, ax = plt.subplots()
ax.scatter(perechi["Sal"], perechi["PIB"], label="Județe")
ax.plot(x_linie, intercept + panta * x_linie, color="red", label="Regresie")
ax.set(xlabel="Sal", ylabel="PIB")
ax.legend()
```

Modelul este `PIB estimat = intercept + pantă × Sal`. Panta exprimă modificarea estimată a PIB pentru o unitate suplimentară de salariu. Interpretarea descrie asocierea din date. În exercițiul integrat cu PIB per salariat, pașii sunt raport → tratarea lipsurilor → z-score → histogramă. Pentru a evidenția outlierii la export, aplică regula IQR, apoi desenează separat `ax.scatter(x[masca], y[masca])` și `ax.scatter(x[~masca], y[~masca])` și listează județele cu `df.loc[masca, "Judet"]`. Mini-raportul din notebook combină distribuție, relație și comparație între grupe, urmate de interpretarea efectivă a rezultatelor.

## 9. Harta de practică

| Material | Ce exersezi |
|---|---|
| [Recapitulare WDI](exercitii_recapitulative/exercitii_pandas.ipynb) | Imputare globală și pe grup, selecție, condiții, discretizare, rang, `agg` și `transform` |
| [Tema 1](tema1_/tema1.ipynb) | Cerințele 1–6 pentru legături între tabele, imputare, extreme, CV, ponderi, praguri. Cerințele 7–10 consolidează corelația, distanțele și graficele. |
| [P1–P3](tests/practica/README.md) | Vot pentru procente și categorii, Alcool pentru imputare și extreme pe ani, Șomaj pentru rate pe mai mulți ani |
| [M1–M5](tests/practica_1085/README.md) | Agricultură pentru ponderare cu suprafața, Sănătate pentru maxim cu nume și valoare, Comerț pentru ierarhie, Turism pentru localizare, Energie pentru conversii și extreme pe regiuni |
| [1091 Industrie](tests/S1_1091_Industrie/) | Total pe rând, raport local, dominantă, sumă pe județ, raportul sumelor |
| [1085 Firme](tests/S1_1085_Firme/) | Raport cu filtru, rată pe județ, localitate câștigătoare, ponderare |
| [1073 Mișcarea naturală](tests/S1_1073_MiscareaNaturala/) | Rate cu numitori diferiți, sortare crescătoare și localități câștigătoare pentru mai multe coloane |
| [1086 Energie](tests/S1_1086_Energie/) | Medie pe activități, filtru pe dominantă, CV pe regiune și maxime pe activități |
| [1091 PIB](tests/S2_1091_PIB/) | Ani pe coloane, conversie, minim pe țară, total pe regiuni și țară câștigătoare pe an |

La colocviu, verifică nivelul rezultatului după fiecare agregare. De exemplu, pentru „localitatea cu rata maximă pe județ” calculezi rata înainte de a alege câștigătorul. Pentru „județul cu rata maximă pe regiune” întâi construiești ratele județene, apoi alegi din județe. După export, compară primele rânduri cu exemplul.

## 10. Simulare și autocorectare

Pornește de la următoarele două tabele, cu `Siruta` drept index.

| Siruta | Localitate | Carne | Lactate | NrSal |
|---|---|---:|---:|---:|
| 1 | A | 10 | 0 | 10 |
| 2 | B | 0 | 90 | 30 |
| 3 | C | 8 | 2 | 5 |
| 4 | D | 0 | 0 | 0 |

| Siruta | Judet | Populatie |
|---|---|---:|
| 1 | AB | 100 |
| 2 | AB | 300 |
| 3 | CJ | 100 |
| 4 | CJ | 50 |

1. Calculează totalul Carne + Lactate și activitatea dominantă pentru localitățile cu total pozitiv.
2. Calculează salariații la 1.000 de locuitori pe județ.
3. Identifică localitatea cu totalul pe locuitor maxim din fiecare județ.
4. Calculează media Lactate ponderată cu populația, pe județ.
5. Calculează indicele de localizare pentru Carne în fiecare județ.
6. Cu `Teritorial_2022.csv` din Seminarul 2, completează `SalariatiC` cu media regiunii, calculează PIB per salariat, standardizează valorile finite și desenează histograma. Verifică media z-score ≈ 0 și `std(ddof=0)` ≈ 1.
7. Calculează cea mai puternică pereche de corelație dintre coloanele din exercițiul 25 și explică semnul. Identifică apoi outlierii la PIB prin IQR.

<details>
<summary>Răspunsuri pentru exercițiile 1–5</summary>

1. A → 10, Carne. B → 90, Lactate. C → 10, Carne. D se omite.
2. AB → 100. CJ → 33,333… . Localitatea D contribuie cu 50 la populația CJ.
3. AB → B, 0,3. CJ → C, 0,1.
4. AB → 67,5. CJ → 1,333… .
5. AB → 0,763889… . CJ → 1,629630… . Totalul pe Carne este 18, iar populația totală este 550.

</details>

## 11. Rezolvările integrale ale celor cinci subiecte

Codul din anexele de mai jos provine din scripturile variantelor. Rulează fiecare script din directorul variantei. La 1085, fișierul cu datele despre firme este generat. La PIB, ambele fișiere de intrare sunt generate.

### 1091 — Industrie

```python
# =====================================================================
# TEST S1 (1091) - Cifra de afaceri industriala pe localitati
# Date: data_in/Industrie.csv, data_in/PopulatieLocalitati.csv
# Toate cele 5 cerinte sunt verificate pe exemplele din enunt.
# =====================================================================

import os
import pandas as pd

os.makedirs("data_out", exist_ok=True)

df_industrie = pd.read_csv("data_in/Industrie.csv", index_col=0)               # index = Siruta
activitati = list(df_industrie.columns.values[1:])
# ['Alimentara', 'Textila', 'Lemnului', 'ChimicaFarmaceutica', 'Metalurgica',
#  'ConstructiiMasini', 'CalculatoareElectronica', 'Mobila', 'Energetica']

df_populatie = pd.read_csv("data_in/PopulatieLocalitati.csv", index_col=0)     # Siruta, Localitate, Judet, Populatie


# =====================================================================
# CERINTA 1 - cifra de afaceri totala pe localitate          (1 punct)
# Cojocna (57350): suma celor 9 activitati = 1685412.0
# -> sum(axis=1), ca totalul de angajati de la seminarul 3
# =====================================================================
cifra_afaceri = df_industrie[activitati].sum(axis=1)

df_output1 = df_industrie[["Localitate"]].copy()
df_output1["Cifra de afaceri"] = cifra_afaceri
df_output1.to_csv("data_out/Output1.csv")
# Siruta,Localitate,Cifra de afaceri / 32768,Budesti,0.0 / 57350,Cojocna,1685412.0  OK


# =====================================================================
# CERINTA 2 - cifra de afaceri PE LOCUITOR, descrescator     (2 puncte)
# Populatia e in alt fisier -> MERGE (Siruta e index in ambele)
# Oras Mioveni (13301): cifra de afaceri totala / populatie = 586069.35
# =====================================================================
df_merge = df_industrie.merge(df_populatie[["Judet", "Populatie"]], left_index=True, right_index=True)
print("Shape dupa merge:", df_merge.shape)       # (3181, 12) - nicio localitate pierduta

df_output2 = df_industrie[["Localitate"]].copy()
df_output2["CF/Loc"] = cifra_afaceri / df_merge["Populatie"]      # se aliniaza dupa Siruta
df_output2 = df_output2.sort_values(by="CF/Loc", ascending=False)  # ATRIBUIRE!
df_output2.to_csv("data_out/Output2.csv")
# 13301,Oras Mioveni,586069.3455250441 / 40214,Oras Ghimbav,437357.66 / 40900,Cristian,360546.92  OK


# =====================================================================
# CERINTA 3 - activitatea cu cifra de afaceri maxima pe localitate,
#             FARA localitatile cu cifra de afaceri totala 0   (2 puncte)
# Cojocna -> Alimentara
# CAPCANA: pe un rand cu toate valorile 0, idxmax intoarce PRIMA coloana
#          (Alimentara) -> de-asta filtrezi INAINTE localitatile cu total 0.
#          Raman 2316 localitati.
# =====================================================================
df_cu_activitate = df_industrie[cifra_afaceri > 0]

df_output3 = df_cu_activitate[["Localitate"]].copy()
df_output3["Activitate"] = df_cu_activitate[activitati].idxmax(axis=1)
df_output3.to_csv("data_out/Output3.csv")
# 57350,Cojocna,Alimentara / 90119,Lunca Cernii De Jos,Lemnului / 73736,Poiana Mare,Alimentara  OK


# =====================================================================
# CERINTA 4 - cifra de afaceri pe fiecare activitate, pe judet  (2 puncte)
# -> groupby("Judet").sum() pe activitati
# In exemplu judetul e cu litere MARI (AB), in date e cu litere mici (ab)
# -> .str.upper() pe index
# =====================================================================
df_output4 = df_merge[activitati + ["Judet"]].groupby("Judet").sum()
df_output4.index = df_output4.index.str.upper()
df_output4.to_csv("data_out/Output4.csv")
# AB,1426022767.0,404955702.0,3749416915.0,...  OK


# =====================================================================
# CERINTA 5 - cifra de afaceri totala PE LOCUITOR, pe judet, descrescator (2 puncte)
# REGULA (seminarul 3): aduni BRUTELE pe judet (cifra de afaceri si populatia),
#                       abia apoi imparti. NU media cifrelor pe locuitor ale localitatilor!
# AG: cifra de afaceri totala AG / populatia AG = 42819.77
# =====================================================================
df_merge["Total"] = cifra_afaceri
df_judete = df_merge[["Judet", "Total", "Populatie"]].groupby("Judet").sum()

s_output5 = df_judete["Total"] / df_judete["Populatie"]
s_output5 = s_output5.sort_values(ascending=False)
s_output5.index = s_output5.index.str.upper()
s_output5.name = "CA/Loc"
s_output5.round(3).to_csv("data_out/Output5.csv")       # exemplul e cu 3 zecimale
# AG,42819.77 / B,27433.928 / TM,23958.813  OK
```

### 1085 — Firme

```python
# =====================================================================
# TEST S1 (1085) - Activitatea firmelor in 2014, pe localitati
# Date: data_in/I2014.csv (date de TEST generate), data_in/PopulatieLocalitati.csv
# =====================================================================

import os
import numpy as np
import pandas as pd

os.makedirs("data_out", exist_ok=True)

df_firme = pd.read_csv("data_in/I2014.csv", index_col=0)                 # index = Siruta
indicatori = list(df_firme.columns.values[1:])
# ['NrFirme', 'NrSal', 'TotalCifraAfaceri', 'TotalProfit', 'TotalPierdere']

df_pop = pd.read_csv("data_in/PopulatieLocalitati.csv", index_col=0)    # Siruta, Localitate, Judet, Populatie
df_merge = df_firme.merge(df_pop[["Judet", "Populatie"]], left_index=True, right_index=True)
print("Shape dupa merge:", df_merge.shape)                               # (3181, 8)


# =====================================================================
# CERINTA 1 - raportul CA / NrSal pentru localitatile CU salariati,
# descrescator                                                     (2 puncte)
# CAPCANA: "unde exista salariati" -> filtrezi NrSal > 0 INAINTE de impartire.
#          Altfel: CA / 0 = inf (sau 0/0 = NaN) si inf iese primul la sortare!
# Independenta: 305595398 / 125 = 2444763.184
# =====================================================================
df_cu_sal = df_firme[df_firme["NrSal"] > 0]

df_output1 = df_cu_sal[["DenLocalitate"]].copy()
df_output1["Raport CA/NrSal"] = df_cu_sal["TotalCifraAfaceri"] / df_cu_sal["NrSal"]
df_output1 = df_output1.sort_values(by="Raport CA/NrSal", ascending=False)
df_output1.to_csv("data_out/Output1.csv")


# =====================================================================
# CERINTA 2 - rata ocuparii = salariati la 1000 de locuitori, pe judet,
# descrescator                                                     (2 puncte)
# REGULA: aduni BRUTELE pe judet (NrSal si Populatie), apoi imparti, apoi * 1000
# B: 1082794 salariati / 2107399 locuitori * 1000 = 513.806
# Judetul e cu litere MARI in exemplu -> .str.upper()
# =====================================================================
df_judete = df_merge[["Judet", "NrSal", "Populatie"]].groupby("Judet").sum()
s_output2 = df_judete["NrSal"] / df_judete["Populatie"] * 1000
s_output2 = s_output2.sort_values(ascending=False)
s_output2.index = s_output2.index.str.upper()
s_output2.name = "Rata Ocuparii"
s_output2.to_csv("data_out/Output2.csv")


# =====================================================================
# CERINTA 3 - pe judet, localitatea cu cel mai mare PROFIT PE LOCUITOR  (2 puncte)
# PASI (tiparul de la P1 Vot, cerinta 5):
#   1. coloana ProfitLoc = TotalProfit / Populatie (pe localitate)
#   2. groupby("Judet")["ProfitLoc"].idxmax() -> Siruta localitatii cu maximul
#   3. .map() traduce Siruta in denumire
# AB -> Galda De Jos
# =====================================================================
df_merge["ProfitLoc"] = df_merge["TotalProfit"] / df_merge["Populatie"]
s_siruta = df_merge.groupby("Judet")["ProfitLoc"].idxmax()          # Series: judet -> Siruta

df_output3 = s_siruta.map(df_merge["DenLocalitate"]).to_frame(name="Localitate")
df_output3.index = df_output3.index.str.upper()
df_output3.to_csv("data_out/Output3.csv")


# =====================================================================
# CERINTA 4 - mediile PONDERATE ale celor 5 indicatori pe judet,
# ponderea = populatia localitatilor                               (3 puncte)
# media ponderata = (x1*p1 + x2*p2 + ...) / (p1 + p2 + ...)
# -> groupby + apply cu o functie care primeste TOATE localitatile unui judet
#    (ca la seminarul 3, cerinta 5, si la subiectul S2 Emissions)
# AB: 946.407, 5690.334, 1336997181.357, 113378467.612, 31730528.39
# =====================================================================
def medii_ponderate(t: pd.DataFrame):
    return pd.Series(np.average(t[indicatori], axis=0, weights=t["Populatie"]), index=indicatori)


df_output4 = df_merge[indicatori + ["Populatie", "Judet"]].groupby("Judet").apply(
    func=medii_ponderate, include_groups=False)
df_output4.index = df_output4.index.str.upper()
df_output4.round(3).to_csv("data_out/Output4.csv")        # exemplul e cu 3 zecimale
```

### 1073 — Mișcarea naturală

```python
# =====================================================================
# TEST S1 (1073) - Miscarea naturala a populatiei pe localitati
# Date: data_in/MiscareaNatLoc.csv, data_in/PopulatieLocalitati.csv
# =====================================================================

import os
import pandas as pd

os.makedirs("data_out", exist_ok=True)

df_mn = pd.read_csv("data_in/MiscareaNatLoc.csv", index_col=0)               # index = Siruta
indicatori = list(df_mn.columns.values[1:])
# ['Casatorii', 'Decedati', 'DecedatiSub1An', 'Divorturi', 'NascutiMorti', 'NascutiVii']
df_pop = pd.read_csv("data_in/PopulatieLocalitati.csv", index_col=0)

df_merge = df_mn.merge(df_pop[["Judet", "Populatie"]], left_index=True, right_index=True)


# =====================================================================
# CERINTA 1 - localitatile cu TotalDecedati (Decedati + DecedatiSub1An)
# > NascutiVii                                                       (2p)
# Ordinea din fisier (fara sortare). Ciugud: 42 + 0 = 42 > 25
# =====================================================================
df_cerinta1 = df_mn[["Localitate"]].copy()
df_cerinta1["TotalDecedati"] = df_mn["Decedati"] + df_mn["DecedatiSub1An"]
df_cerinta1["NascutiVii"] = df_mn["NascutiVii"]
df_cerinta1 = df_cerinta1[df_cerinta1["TotalDecedati"] > df_cerinta1["NascutiVii"]]
df_cerinta1.to_csv("data_out/Cerinta1.csv")


# =====================================================================
# CERINTA 2 - rata mortalitatii infantile = DecedatiSub1An * 1000 / NascutiVii,
# descrescator                                                       (2p)
# In datele astea NU exista localitati cu 0 nascuti vii, deci merge si fara filtru.
# Filtrul e reflexul bun: daca ar exista, x/0 = inf ar iesi PRIMUL la sortare.
# =====================================================================
df_cu_nasteri = df_mn[df_mn["NascutiVii"] > 0]
df_cerinta2 = df_cu_nasteri[["Localitate"]].copy()
df_cerinta2["RMI"] = df_cu_nasteri["DecedatiSub1An"] * 1000 / df_cu_nasteri["NascutiVii"]
df_cerinta2 = df_cerinta2.sort_values(by="RMI", ascending=False)
df_cerinta2.to_csv("data_out/Cerinta2.csv")


# =====================================================================
# CERINTA 3 - rata sporului natural pe judet, CRESCATOR              (2p)
#   RSN = NascutiVii la 1000 loc - Decedati la 1000 loc
# REGULA: sume pe judet, apoi impartire
# =====================================================================
df_judete = df_merge[["Judet", "NascutiVii", "Decedati", "Populatie"]].groupby("Judet").sum()
s_cerinta3 = (df_judete["NascutiVii"] - df_judete["Decedati"]) * 1000 / df_judete["Populatie"]
s_cerinta3 = s_cerinta3.sort_values(ascending=True)
s_cerinta3.name = "RSN"
s_cerinta3.to_csv("data_out/Cerinta3.csv")


# =====================================================================
# CERINTA 4 - pe judet, localitatea cu rata maxima (la 1000 loc) pentru
# FIECARE indicator                                                  (3p)
# 1. ratele pe localitate: fiecare RAND impartit la populatia lui -> div(axis=0)
# 2. groupby("Judet").idxmax() -> in fiecare celula, Siruta localitatii cu maximul
# 3. traduci Siruta -> nume, coloana cu coloana: apply(lambda col: col.map(...))
# =====================================================================
df_rate = df_merge[indicatori].div(df_merge["Populatie"], axis=0) * 1000
df_rate["Judet"] = df_merge["Judet"]

df_siruta = df_rate.groupby("Judet").idxmax()                      # judet x indicator -> Siruta
df_cerinta4 = df_siruta.apply(lambda col: col.map(df_mn["Localitate"]))
df_cerinta4.to_csv("data_out/Cerinta4.csv")
```

### 1086 — Energie

```python
# =====================================================================
# TEST grupa 1086 - Coeficienti de localizare in industria energetica, pe judete
# Date: data_in/EnergLoc.csv (Judet + 8 coduri CAEN), data_in/RO_NUTS.csv
# Datele sunt deja la nivel de JUDET -> un singur merge, fara populatie
# =====================================================================

import os
import pandas as pd

os.makedirs("data_out", exist_ok=True)

df_energ = pd.read_csv("data_in/EnergLoc.csv", index_col=0)          # index = Judet (dj, ms, ...)
activitati = list(df_energ.columns.values)       # TOATE coloanele sunt numerice (Judet e deja index)
# ['c3511', 'c3512', 'c3513', 'c3514', 'c3521', 'c3522', 'c3523', 'c3530']
df_nuts = pd.read_csv("data_in/RO_NUTS.csv", index_col=0)            # index = IndicativJudet


# =====================================================================
# CERINTA 1 - judetele cu coeficientul MEDIU (pe cele 8 activitati) > 1  (2p)
# media pe RAND -> mean(axis=1), apoi filtrare. Ordinea din fisier (fara sortare).
# dj: (7.7+0+4.138+1.795+0+0+0+4.77)/8 = 2.300375
# =====================================================================
s_medie = df_energ[activitati].mean(axis=1)
s_output1 = s_medie[s_medie > 1]
s_output1.name = "Coeficient mediu"
s_output1.to_csv("data_out/Output1.csv")


# =====================================================================
# CERINTA 2 - judetele in care activitatea cu coeficientul MAXIM e c3530;
# se salveaza coeficientul pentru c3530                              (2p)
# idxmax(axis=1) -> pe fiecare rand, NUMELE coloanei cu maximul
# [["c3530"]] cu paranteze duble -> DataFrame, ca sa ramana antetul "c3530"
# =====================================================================
s_dominanta = df_energ[activitati].idxmax(axis=1)
df_output2 = df_energ[s_dominanta == "c3530"][["c3530"]]
df_output2.to_csv("data_out/Output2.csv")


# =====================================================================
# CERINTA 3 - coeficientii de VARIATIE pe activitate, la nivel de regiune  (3p)
#   CV = abaterea standard / media, calculate pe judetele din regiune
# pandas .std() are implicit ddof=1 (abaterea standard de selectie) -> asta da exemplul
#   B-Ilfov, c3511: b=1.277, if=0.445 -> media 0.861, std 0.588 -> CV 0.683
# =====================================================================
df_merge = df_energ.merge(df_nuts[["Regiune"]], left_index=True, right_index=True)   # index-index

g = df_merge[activitati + ["Regiune"]].groupby("Regiune")
df_output3 = g.std() / g.mean()
# varianta cu functie: groupby("Regiune").apply(lambda t: t.std() / t.mean(), include_groups=False)
df_output3.round(3).to_csv("data_out/Output3.csv")


# =====================================================================
# CERINTA 4 - pentru fiecare regiune, judetul cu coeficientul maxim
# pe fiecare activitate                                              (2p)
# groupby(...).idxmax() -> pe fiecare coloana, INDEXUL (judetul) cu maximul
# =====================================================================
df_output4 = df_merge[activitati + ["Regiune"]].groupby("Regiune").idxmax()
df_output4.to_csv("data_out/Output4.csv")
```

### 1091 — PIB

```python
# =====================================================================
# TEST S2 (1091) - PIB-ul tarilor europene 1995-2021
# Date: data_in/gdp.csv, data_in/populatie.csv
#
# ATENTIE: fisierele de date NU au venit cu enuntul. Rezolvarea e scrisa pe
# structura dedusa din exemplele din enunt:
#   gdp.csv        -> CODE, Country, 1995, 1996, ..., 2021   (PIB in MILIOANE de euro)
#   populatie.csv  -> CODE, <nume tara>, <populatie>, <zona euro>, <regiune>
# Cand ai fisierele: print(df_pop.columns) si ajusteaza cele 3 nume de mai jos.
# =====================================================================

import os
import pandas as pd

os.makedirs("data_out", exist_ok=True)

df_gdp = pd.read_csv("data_in/gdp.csv", index_col=0)          # index = CODE (BE, BG, CZ...)
ani = list(df_gdp.columns.values[1:])                         # '1995' ... '2021' (ca TEXT!)

df_pop = pd.read_csv("data_in/populatie.csv", index_col=0)    # index = CODE
print(df_pop.columns)                                         # <- verifica numele coloanelor!
COL_TARA = "COUNTRY"        # numele tarii (exemplele 2 si 3 au header-ul COUNTRY)
COL_POPULATIE = "POPULATION"
COL_REGIUNE = "REGION"


# =====================================================================
# CERINTA 1 - PIB-ul mediu pe tara, 1995-2021                  (1 punct)
# media pe RAND (pe ani) -> mean(axis=1)
# Belgium: (PIB 1995 + ... + PIB 2021) / 27 = 344422.97
# =====================================================================
df_output1 = df_gdp[["Country"]].copy()
df_output1["PIB Mediu"] = df_gdp[ani].mean(axis=1)
df_output1.to_csv("data_out/Output1.csv")


# =====================================================================
# CERINTA 2 - PIB pe locuitor, pe fiecare an, in EURO/locuitor  (2 puncte)
# CAPCANA - unitati: PIB-ul e in MILIOANE de euro -> * 1_000_000
#   Belgium 1995: PIB (mil. EUR) * 1e6 / populatie = 20021.702
# Populatia e in alt fisier -> merge dupa CODE (index in ambele).
# div(..., axis=0): impart FIECARE coloana (an) la populatia de pe acelasi RAND.
# =====================================================================
df_merge = df_gdp.merge(df_pop, left_index=True, right_index=True)
print("Shape dupa merge:", df_merge.shape)

df_pib_loc = df_merge[ani].mul(1_000_000).div(df_merge[COL_POPULATIE], axis=0)

df_output2 = df_pib_loc.copy()
df_output2.insert(0, "COUNTRY", df_merge[COL_TARA])
df_output2.round(3).to_csv("data_out/Output2.csv")        # exemplul e cu 3 zecimale

# Daca populatia ar fi PE ANI (coloane 1995..2021 si in populatie.csv), ar fi
#   df_merge[ani] / df_pop[ani]   (impartire element cu element, aliniata dupa CODE si an)


# =====================================================================
# CERINTA 3 - anul cu cel mai MIC PIB pentru fiecare tara        (2 puncte)
# -> idxmin(axis=1): pe fiecare rand, NUMELE coloanei (anul) cu minimul
# Belgium -> 1996
# =====================================================================
df_output3 = pd.DataFrame({
    "COUNTRY": df_merge[COL_TARA],
    "ANUL": df_merge[ani].idxmin(axis=1),
})
df_output3.to_csv("data_out/Output3.csv")


# =====================================================================
# CERINTA 4 - PIB-ul pe fiecare an, la nivel de regiune          (2 puncte)
# PIB-ul regiunii = SUMA PIB-urilor tarilor din regiune
# (exemplul: EasternE 1995 = 294850.2 -> e suma, nu media)
# =====================================================================
df_output4 = df_merge[ani + [COL_REGIUNE]].groupby(COL_REGIUNE).sum()
df_output4.index.name = "REGION"
df_output4.to_csv("data_out/Output4.csv")


# =====================================================================
# CERINTA 5 - tara cu cel mai mare PIB/locuitor, pe regiune si an (2 puncte)
# -> pe tabelul de la cerinta 2 (PIB/locuitor) adaug regiunea,
#    groupby(regiune).idxmax() -> pe fiecare regiune si an, INDEXUL randului
#    cu maximul = CODE-ul tarii (pentru ca indexul e CODE). Exact ce cere.
# EasternE -> SI (Slovenia) in toti anii
# =====================================================================
df_pib_loc[COL_REGIUNE] = df_merge[COL_REGIUNE]
df_output5 = df_pib_loc.groupby(COL_REGIUNE).idxmax()
df_output5.index.name = "REGION"
df_output5.to_csv("data_out/Output5.csv")
```

import matplotlib.pyplot as plt


def harta(gdf, camp_legatura, t, coloana, titlu):
    """Harta choroplet pentru o componenta; tarile fara date apar in gri.
    t: DataFrame indexat dupa valorile din camp_legatura."""
    data = t[[coloana]].reset_index()
    data = data.rename(columns={data.columns[0]: camp_legatura})
    g = gdf.merge(data, on=camp_legatura, how="left")
    fig, ax = plt.subplots(figsize=(9, 9))
    g.plot(
        column=coloana,
        # cmap="RdBu_r",
        legend=True,
        ax=ax,
        edgecolor="black",
        linewidth=0.3,
        missing_kwds={"color": "lightgrey", "label": "Fara date"},
    )
    ax.set_xlim(-25, 45)
    ax.set_ylim(34, 72)
    ax.set_title(titlu, fontsize=14)
    ax.set_axis_off()
    return fig

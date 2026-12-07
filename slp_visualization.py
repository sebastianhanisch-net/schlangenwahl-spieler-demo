"""Plotly-Abbildungen (alle Achsen fest, `fixedrange`, damit Touch-Scrollen auf der Seite nicht am Bild hängen bleibt)."""

import numpy as np
import plotly.graph_objects as go

import slp_constants as C
import slp_evaluation as E
import slp_formeln as F

_LAYOUT = dict(margin=dict(l=55, r=20, t=40, b=50), height=380, legend=dict(orientation="h", y=-0.28), hovermode="x unified")


def _fest(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _marke(fig, x, text, farbe, oben=1.0, abstand=0):
    """Senkrechte Linie mit Beschriftung als Annotation (kein Text-Trace)."""
    fig.add_vline(x=x, line=dict(color=farbe, width=2, dash="dash"))
    fig.add_annotation(x=x, y=oben - 0.07 * abstand, yref="paper", text=text, showarrow=False, font=dict(color=farbe),
                       bgcolor="rgba(255,255,255,0.85)", xanchor="left", xshift=3)


def wohlfahrt(r: F.Naor, obergrenze: int, marge=0) -> go.Figure:
    """Wohlfahrt je Zeit über der Schwelle n mit den Marken n_e, n*, n_m und der gewählten Obergrenze (E1, E2)."""
    v = E.verlauf(r, marge)
    rechts = int(min(C.NMAX, max(r.n_e + 6, obergrenze + 4, 12)))
    fig = go.Figure(go.Scatter(x=v["n"][:rechts], y=v["S"][:rechts], mode="lines+markers", name="Wohlfahrt S(n)", line=dict(color=C.COLOR_LINE)))
    _marke(fig, r.n_e, f"Kundschaft n_e = {r.n_e}", C.COLOR_NE, abstand=0)
    _marke(fig, r.n_star, f"beste n* = {r.n_star}", C.COLOR_NSTAR, abstand=1)
    if r.n_m not in (r.n_e, r.n_star):
        _marke(fig, r.n_m, f"Monopolist n_m = {r.n_m}", C.COLOR_NM, abstand=2)
    if obergrenze not in (r.n_e, r.n_star, r.n_m) and obergrenze <= rechts:
        _marke(fig, obergrenze, f"gewählt {obergrenze}", "#555555", abstand=3)
    fig.update_layout(title="Wohlfahrt je Bedienzeit über der Schwelle", xaxis_title="Schwelle n (höchste Zahl im System nach dem Beitritt)",
                      yaxis_title="Wohlfahrt in Einheiten von C je Bedienzeit", **_LAYOUT)
    return _fest(fig)


def abweisung(r: F.Naor, obergrenze: int) -> go.Figure:
    """Anteil der Ankommenden, die abgewiesen werden, bei freiem Beitritt (n_e) und bei der gewählten Obergrenze (E2)."""
    kt = F.kette(r.rho)
    namen = [f"freier Beitritt (n = {r.n_e})", f"Obergrenze {obergrenze}"]
    werte = [100 * float(kt.abgewiesen[r.n_e]), 100 * float(kt.abgewiesen[obergrenze])]
    fig = go.Figure(go.Bar(x=namen, y=werte, marker_color=[C.COLOR_NE, C.COLOR_NSTAR], text=[f"{E.zahl(w)} %" for w in werte], textposition="outside"))
    fig.update_layout(title="Wer geht ohne Einkauf?", yaxis_title="abgewiesene Ankünfte in %", yaxis_range=[0, max(werte) * 1.25 + 1],
                      margin=_LAYOUT["margin"], height=340, showlegend=False)
    return _fest(fig)


def marge(r: F.Naor, ks, n_tot) -> go.Figure:
    """Beste Obergrenze der Gesamtrechnung n_tot über der Marge k (E3) mit n_e und n* als Bezug."""
    fig = go.Figure(go.Scatter(x=ks, y=n_tot, mode="lines", line=dict(color=C.COLOR_TOT, shape="hv"), name="beste Obergrenze mit Marge n_tot"))
    fig.add_hline(y=r.n_e, line=dict(color=C.COLOR_NE, dash="dash"))
    fig.add_hline(y=r.n_star, line=dict(color=C.COLOR_NSTAR, dash="dash"))
    fig.add_annotation(x=1, xref="paper", y=r.n_e, text=f"Kundschaft n_e = {r.n_e}", showarrow=False, xanchor="right", yshift=10, font=dict(color=C.COLOR_NE))
    fig.add_annotation(x=1, xref="paper", y=r.n_star, text=f"ohne Marge n* = {r.n_star}", showarrow=False, xanchor="right", yshift=-12,
                       font=dict(color=C.COLOR_NSTAR))
    if r.kritisch:
        for kv, txt in ((float(r.kritisch[0]), "k₁"), (float(r.kritisch[1]), "k₂")):
            if kv > 0 and kv <= C.K_MAX:
                fig.add_vline(x=kv, line=dict(color="#888888", dash="dot"))
                fig.add_annotation(x=kv, y=1, yref="paper", text=txt, showarrow=False, xanchor="left", xshift=3, font=dict(color="#555555"))
    fig.add_vline(x=float(r.marge), line=dict(color="#222222", width=1))
    fig.update_layout(title="Welche Obergrenze wäre für Kundschaft und Filiale zusammen am besten?", xaxis_title="Marge k der Filiale (in Anteilen des Kundennutzens R)",
                      yaxis_title="Obergrenze n_tot", **_LAYOUT)
    return _fest(fig)


def anzeige(r: F.Naor) -> go.Figure:
    """Kundenwohlfahrt und Verkäufe mit sichtbarer Länge (Schwelle n_e) gegen verborgene Länge (E4)."""
    x_e, s_ohne, _ = r.ohne_anzeige
    fig = go.Figure()
    fig.add_bar(name="Länge sichtbar", x=["Kundenwohlfahrt je Bedienzeit", "Verkäufe je Bedienzeit"], y=[float(r.s_e), float(r.durchsatz_e)],
                marker_color=C.COLOR_NSTAR, text=[E.zahl(r.s_e, 3), E.zahl(r.durchsatz_e, 3)], textposition="outside")
    fig.add_bar(name="Länge verborgen", x=["Kundenwohlfahrt je Bedienzeit", "Verkäufe je Bedienzeit"], y=[float(s_ohne), float(x_e)],
                marker_color=C.COLOR_NE, text=[E.zahl(s_ohne, 3), E.zahl(x_e, 3)], textposition="outside")
    fig.update_layout(barmode="group", title="Anzeige der Schlangenlänge: sichtbar gegen verborgen", margin=_LAYOUT["margin"], height=360,
                      legend=_LAYOUT["legend"], yaxis_range=[0, max(float(r.s_e), float(s_ohne), float(r.durchsatz_e), float(x_e)) * 1.2 + 0.05])
    return _fest(fig)


def verlust_raster(r: F.Naor) -> go.Figure:
    """Verlust ohne Obergrenze in Prozent über Auslastungsangebot und Wartebereitschaft (E1); der gewählte Punkt ist markiert, wenn er im Raster liegt."""
    rho, a, m = E.raster_matrix()
    xs = [E.kurz(x) for x in a]
    ys = [E.kurz(x) for x in rho]
    fig = go.Figure(go.Heatmap(z=m, x=xs, y=ys, colorscale="Reds", zmin=0, zmax=100, texttemplate="%{z:.0f}", colorbar=dict(title="Verlust %"),
                               hovertemplate="ρ = %{y}, a = %{x}: %{z:.2f} %<extra></extra>"))
    if float(r.rho) in rho and float(r.a) in a:
        fig.add_trace(go.Scatter(x=[E.kurz(r.a)], y=[E.kurz(r.rho)], mode="markers", marker=dict(symbol="square-open", size=24, color="#111111", line=dict(width=3)),
                                 showlegend=False, hoverinfo="skip"))
    fig.update_layout(title="Verlust ohne Obergrenze in % der Wohlfahrt bei Obergrenze n*", xaxis_title="Wartebereitschaft a (Bedienzeiten)",
                      yaxis_title="Auslastungsangebot ρ", margin=_LAYOUT["margin"], height=470, xaxis_type="category", yaxis_type="category")
    return _fest(fig)


def whitt(zelle: dict) -> go.Figure:
    """Mittlere Wartezeitdifferenz (längere minus kürzere Schlange) je Zustand (n_kurz, n_lang); negative Zustände rot, Gegenbeispiele mit Kreuz (E5)."""
    cap = C.WHITT_CAP
    z = np.full((cap + 1, cap + 1), np.nan)
    for a, b, _, m, _se in zelle["zustaende"]:
        z[a, b] = m
    farben = [[0.0, "#b2182b"], [1 / 3, "#f7f7f7"], [1.0, "#2166ac"]]
    fig = go.Figure(go.Heatmap(z=z, x=list(range(cap + 1)), y=list(range(cap + 1)), colorscale=farben, zmin=-2, zmax=4,
                               colorbar=dict(title="Differenz"), hovertemplate="kurz = %{y}, lang = %{x}: %{z:.3f}<extra></extra>"))
    if zelle["gegenbeispiele"]:
        fig.add_trace(go.Scatter(x=[g[1] for g in zelle["gegenbeispiele"]], y=[g[0] for g in zelle["gegenbeispiele"]], mode="markers",
                                 marker=dict(symbol="x", size=9, color="#111111"), name="Gegenbeispiel (z < −3)", hoverinfo="skip"))
    fig.update_layout(title="Mittlere Wartezeitdifferenz je Zustand: längere minus kürzere Schlange", xaxis_title="Anwesende in der längeren Schlange",
                      yaxis_title="Anwesende in der kürzeren Schlange", margin=_LAYOUT["margin"], height=470, legend=_LAYOUT["legend"])
    return _fest(fig)

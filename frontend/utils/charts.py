import plotly.graph_objects as go

COLORS = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#EC4899", "#06B6D4", "#84CC16"]


def line_chart(data: list[dict], x: str, y: str | list[str], title: str = "", y_label: str = "") -> go.Figure:
    fig = go.Figure()
    ys = y if isinstance(y, list) else [y]
    for i, col in enumerate(ys):
        fig.add_trace(go.Scatter(
            x=[d[x] for d in data],
            y=[d[col] for d in data],
            name=col.replace("_", " ").title(),
            line=dict(color=COLORS[i % len(COLORS)], width=2),
            mode="lines+markers",
        ))
    fig.update_layout(
        title=title, yaxis_title=y_label,
        template="plotly_white", height=400,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def bar_chart(data: list[dict], x: str, y: str, title: str = "", horizontal: bool = False) -> go.Figure:
    fig = go.Figure()
    if horizontal:
        fig.add_trace(go.Bar(
            y=[d[x] for d in data], x=[d[y] for d in data],
            orientation="h", marker_color=COLORS[0],
        ))
    else:
        fig.add_trace(go.Bar(
            x=[d[x] for d in data], y=[d[y] for d in data],
            marker_color=COLORS[0],
        ))
    fig.update_layout(
        title=title, template="plotly_white", height=400,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def pie_chart(labels: list, values: list, title: str = "") -> go.Figure:
    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        marker=dict(colors=COLORS[:len(labels)]),
        textinfo="label+percent", hole=0.4,
    ))
    fig.update_layout(
        title=title, template="plotly_white", height=400,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def forecast_chart(actuals: list[dict], predictions: list[dict], title: str = "") -> go.Figure:
    fig = go.Figure()
    if actuals:
        fig.add_trace(go.Scatter(
            x=[a["period"] for a in actuals],
            y=[a["actual"] for a in actuals],
            name="Real", line=dict(color=COLORS[0], width=2), mode="lines+markers",
        ))
        fig.add_trace(go.Scatter(
            x=[a["period"] for a in actuals],
            y=[a["predicted"] for a in actuals],
            name="Prediccion (test)", line=dict(color=COLORS[1], width=2, dash="dash"), mode="lines+markers",
        ))
    if predictions:
        fig.add_trace(go.Scatter(
            x=[p["period"] for p in predictions],
            y=[p["predicted"] for p in predictions],
            name="Pronostico", line=dict(color=COLORS[2], width=2), mode="lines+markers",
        ))
        fig.add_trace(go.Scatter(
            x=[p["period"] for p in predictions] + [p["period"] for p in reversed(predictions)],
            y=[p["upper_bound"] for p in predictions] + [p["lower_bound"] for p in reversed(predictions)],
            fill="toself", fillcolor="rgba(245,158,11,0.15)",
            line=dict(width=0), name="Intervalo 80%", showlegend=True,
        ))
    fig.update_layout(
        title=title, template="plotly_white", height=450,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig

"""One function per chart. Each returns a Matplotlib figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

COLOR, ACCENT = "#1f6f78", "#e09f3e"
PALETTE = ["#1f6f78", "#e09f3e", "#9e2a2b", "#335c67", "#7a9e7e", "#8d6a9f"]
sns.set_theme(style="whitegrid", palette=PALETTE)


def nice(name):
    return name.replace("_", " ").title()


def canvas(title, x="", y=""):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.set(title=title, xlabel=x, ylabel=y)
    return fig, ax


def top(df, col, n=8):
    return df[col].astype(str).value_counts().head(n)


def pie(df, cat):
    data = top(df, cat, 5)
    other = len(df) - data.sum()
    if other:
        data.loc["Other"] = other
    fig, ax = canvas(f"Share of records by {nice(cat)}")
    ax.pie(data, autopct="%1.0f%%", colors=PALETTE)
    ax.legend(data.index, loc="center left", bbox_to_anchor=(1, 0.5))
    return fig


def histogram(df, num):
    fig, ax = canvas(f"Distribution of {nice(num)}", nice(num), "Records")
    sns.histplot(df[num], bins=40, color=COLOR, ax=ax)
    return fig


def monthly(df, date, num):
    return df.set_index(date)[num].resample("MS").mean().dropna()


def line(df, date, num):
    data = monthly(df, date, num)
    fig, ax = canvas(f"Monthly average {nice(num)}", "Month", nice(num))
    ax.plot(data.index, data.values, marker="o", color=COLOR)
    fig.autofmt_xdate()
    return fig


def bar(df, cat, num):
    data = df.groupby(cat)[num].mean().sort_values(ascending=False).head(10)
    fig, ax = canvas(f"Average {nice(num)} by {nice(cat)}", f"Average {nice(num)}", nice(cat))
    ax.barh(data.index.astype(str), data.values, color=COLOR)
    ax.invert_yaxis()
    return fig


def scatter(df, x, y):
    data = df.sample(min(len(df), 3000), random_state=1)
    fig, ax = canvas(f"{nice(y)} against {nice(x)}", nice(x), nice(y))
    sns.scatterplot(data=data, x=x, y=y, alpha=0.3, color=COLOR, ax=ax)
    return fig


def box(df, cat, num):
    order = top(df, cat, 6).index
    fig, ax = canvas(f"Spread of {nice(num)} by {nice(cat)}", nice(cat), nice(num))
    sns.boxplot(x=df[cat].astype(str), y=df[num], order=order, color=ACCENT, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return fig


def heatmap(df, nums):
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.heatmap(df[nums].corr(), cmap="vlag", center=0, annot=True, fmt=".1f",
                annot_kws={"size": 7}, ax=ax)
    ax.set(title="Correlation between numerical columns", xlabel="Column", ylabel="Column")
    return fig


def area(df, date):
    data = df.set_index(date).resample("MS").size().cumsum()
    fig, ax = canvas("Cumulative records over time", "Month", "Total records")
    ax.fill_between(data.index, data.values, color=COLOR, alpha=0.6)
    fig.autofmt_xdate()
    return fig


def count(df, cat):
    order = top(df, cat).index
    fig, ax = canvas(f"Frequency of {nice(cat)}", "Records", nice(cat))
    sns.countplot(y=df[cat].astype(str), order=order, color=COLOR, ax=ax)
    return fig


def violin(df, cat, num):
    order = top(df, cat, 5).index
    limit = df[num].quantile(0.99)
    data = df[df[num] <= limit]
    fig, ax = canvas(f"Density of {nice(num)} by {nice(cat)}", nice(cat), nice(num))
    sns.violinplot(x=data[cat].astype(str), y=data[num], order=order, color=ACCENT, cut=0, ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return fig

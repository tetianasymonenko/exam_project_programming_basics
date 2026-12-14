"""
Chart functions. Every chart is saved to results/ and then shown on screen.

"""

import os
import matplotlib.pyplot as plt


def plot_bar_chart(df, x_cols, y_col, title=None):
    """
    Bar chart of y_col by one or more category columns.
    With several x_cols the labels are joined, e.g. "September - Monday".
    """

    df = df.copy()

    if len(x_cols) == 1:
        x_col = x_cols[0]
    else:
        # combine several category columns into one label
        df["x_label"] = df[x_cols].astype(str).agg(" - ".join, axis=1)
        x_col = "x_label"

    df.plot(
        kind="bar",
        x=x_col,
        y=y_col,
        legend=False
    )

    plt.title(title or f"{y_col} by {' and '.join(x_cols)}")
    plt.xlabel(" / ".join(x_cols))
    plt.ylabel(y_col)
    plt.xticks(rotation=45,  ha="right")
    plt.tight_layout()

    # Create results folder in the project root (if it doesn't exist)
    os.makedirs("results", exist_ok=True)

    # Save the chart
    filename = f"{y_col}_by_{'_'.join(x_cols)}.png"
    plt.savefig(os.path.join("results", filename), dpi=300, bbox_inches="tight")

    plt.show()
    plt.close()


def plot_histogram(df, column, bins=20, title=None):
    """
    Plots a histogram for a numerical column and saves it to the results folder.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        column (str): Name of the numerical column to plot.
        bins (int): Number of histogram bins.
        title (str): Optional chart title.

    """

    # Remove missing values
    data = df[column].dropna()

    # Create the chart
    plt.figure(figsize=(10, 6))
    plt.hist(data, bins=bins, edgecolor="black")

    plt.title(title or f"Distribution of {column}")
    plt.xlabel(column)
    plt.ylabel("Frequency")
    plt.tight_layout()

    # Create results folder in the project root (if it doesn't exist)
    os.makedirs("results", exist_ok=True)

    # Save the chart
    filename = f"histogram_{column}.png"
    plt.savefig(os.path.join("results", filename), dpi=300, bbox_inches="tight")

    plt.show()
    plt.close()


def plot_scatter(df, x_col, y_col, title=None):
    """
    Creates a scatter plot for two numerical columns
    and saves it to the results folder.

    Parameters:
        df (pd.DataFrame): DataFrame containing the data.
        x_col (str): Column for the X-axis.
        y_col (str): Column for the Y-axis.
        title (str): Optional chart title.
    """

    # Remove rows with missing values in either column
    data = df[[x_col, y_col]].dropna()

    # Create scatter plot
    plt.figure(figsize=(10, 6))

    plt.scatter(
        data[x_col],
        data[y_col],
        alpha=0.5
    )

    plt.title(title or f"{y_col} vs {x_col}")
    plt.xlabel(x_col)
    plt.ylabel(y_col)

    plt.tight_layout()

    # Create results folder in the project root (if it doesn't exist)
    os.makedirs("results", exist_ok=True)

    # Save chart
    filename = f"scatter_{x_col}_vs_{y_col}.png"
    plt.savefig(os.path.join("results", filename), dpi=300, bbox_inches="tight")

    plt.show()
    plt.close()

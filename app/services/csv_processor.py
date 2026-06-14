import pandas as pd


def clean_csv(file_path):

    df = pd.read_csv(file_path)

    raw_rows = len(df)

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    df["amount"] = (
        df["amount"]
        .astype(str)
        .str.replace("$", "", regex=False)
    )

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["currency"] = (
        df["currency"]
        .astype(str)
        .str.upper()
    )

    df["status"] = (
        df["status"]
        .astype(str)
        .str.upper()
    )

    df["category"] = (
        df["category"]
        .fillna("Uncategorised")
    )

    df = df.drop_duplicates()

    clean_rows = len(df)

    return df, raw_rows, clean_rows
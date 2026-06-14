DOMESTIC_BRANDS = [
    "SWIGGY",
    "OLA",
    "IRCTC"
]


def detect_anomalies(df):

    anomalies = {}

    for idx, row in df.iterrows():

        account_data = df[
            df["account_id"] ==
            row["account_id"]
        ]

        median_amount = (
            account_data["amount"]
            .median()
        )

        reasons = []

        if row["amount"] > median_amount * 3:
            reasons.append(
                "Amount exceeds 3x account median"
            )

        if (
            row["currency"] == "USD"
            and str(
                row["merchant"]
            ).upper()
            in DOMESTIC_BRANDS
        ):
            reasons.append(
                "Domestic merchant using USD"
            )

        if reasons:
            anomalies[idx] = reasons

    return anomalies
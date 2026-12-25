def check_specific_humidity(ds):

    negative_q = ds["q"] < 0

    print("Negative q values", int(negative_q.sum()))
    print("Total grid values", ds["q"].size)

    print(
        "Percentage:",
        float(negative_q.sum()) / ds["q"].size * 100
    )

    print("Zero q values", int((ds["q"] == 0).sum()))

    q_clean = ds["q"].where(ds["q"] > 0)

    print("Negative values:", int((q_clean < 0).sum()))
    print("Missing values:", int(q_clean.isnull().sum()))
    print("Minimum q:", float(q_clean.min()))

    return q_clean
from src.pipeline import run_pipeline


def main():
    theta_e_ds = run_pipeline()

    print("\nProcessing completed successfully.")
    print(theta_e_ds)


if __name__ == "__main__":
    main()
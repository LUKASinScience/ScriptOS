"""Demo: mean, min and max of numbers. Standard library only."""
import argparse
import statistics


def main():
    parser = argparse.ArgumentParser(description="Print basic statistics of a list of numbers")
    parser.add_argument("--numbers", required=True, help="Comma-separated numbers, e.g. 1,2,3.5")
    parser.add_argument("--decimals", type=int, default=2, help="Decimal places in the output")
    parser.add_argument("--verbose", action="store_true", help="Also print the median")
    args = parser.parse_args()
    values = [float(x) for x in args.numbers.split(",") if x.strip()]
    d = args.decimals
    print(f"count={len(values)} mean={statistics.mean(values):.{d}f} min={min(values):.{d}f} max={max(values):.{d}f}")
    if args.verbose:
        print(f"median={statistics.median(values):.{d}f}")


if __name__ == "__main__":
    main()

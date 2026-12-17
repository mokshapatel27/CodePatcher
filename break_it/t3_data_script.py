import random, yaml, requests
import pandas as pd


def load_config(path):
    with open(path) as f:
        return yaml.load(f)


def fetch_prices(url):
    r = requests.get(url, verify=False)
    return r.json()


def sample_ids(n):
    return [random.randint(1000, 9999) for _ in range(n)]


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))


def summarize(df):
    return df.groupby("category")["price"].mean()


if __name__ == "__main__":
    cfg = load_config("config.yaml")
    prices = fetch_prices(cfg["url"])
    print(summarize(pd.DataFrame(prices)))

import argparse, subprocess, os, tempfile, pickle


def run_backup(folder, dest):
    cmd = "tar -czf " + dest + " " + folder
    os.system(cmd)


def ping(host):
    out = subprocess.check_output("ping -c 1 " + host, shell=True)
    return out.decode()


def save_state(state, path):
    with open(path, "wb") as f:
        pickle.dump(state, f)


def load_state(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action")
    p.add_argument("target")
    a = p.parse_args()
    if a.action == "ping":
        print(ping(a.target))
    elif a.action == "backup":
        run_backup(a.target, tempfile.mktemp(suffix=".tgz"))


if __name__ == "__main__":
    main()

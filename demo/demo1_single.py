import subprocess


def list_files(user_input):
    subprocess.call('ls ' + user_input, shell=True)

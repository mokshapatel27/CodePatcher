"""Short, human-written explanations for every rule CodePatcher can flag.

Why this exists: a fix alone does not teach anything. For each finding the developer also gets
(1) what the problem is, (2) why it is dangerous and (3) how to avoid it next time, with a tiny
bad/good example. This is a fixed knowledge base keyed by the Bandit rule id, so it is instant,
works offline and never depends on an LLM key.
"""
from __future__ import annotations

# rule id -> (title, why it is dangerous, how to avoid it, bad example, good example)
_L = {
    "SYNTAX": ("Syntax error",
        "Python cannot parse the file, so nothing in it can run and no security scan can read it.",
        "Close every bracket/quote and run the file or an editor lint before committing.",
        "data = f.read(", "data = f.read()"),
    "B101": ("assert used",
        "assert statements are removed when Python runs with -O, so any check written with assert disappears in production.",
        "Use assert only in tests. For real checks raise an exception (ValueError, PermissionError).",
        "assert user.is_admin", "if not user.is_admin:\n    raise PermissionError('admin only')"),
    "B102": ("exec used",
        "exec runs any string as code. If part of the string comes from a user, they can run their own code on your machine.",
        "Avoid exec. Use a dictionary of allowed functions or a proper parser instead.",
        "exec(user_input)", "ACTIONS = {'start': start, 'stop': stop}\nACTIONS[user_input]()"),
    "B103": ("Overly permissive file permissions",
        "chmod 777 lets every user on the machine read, change or replace the file.",
        "Give the minimum permissions: 0o600 for private files, 0o644 for public read-only ones.",
        "os.chmod(path, 0o777)", "os.chmod(path, 0o600)"),
    "B104": ("Binding to all network interfaces",
        "0.0.0.0 makes the service reachable from every network the machine is on, not only your own computer.",
        "Bind to 127.0.0.1 while developing. In production put it behind a reverse proxy or firewall on purpose.",
        "app.run(host='0.0.0.0')", "app.run(host='127.0.0.1')"),
    "B105": ("Hardcoded password",
        "A password in the source code is copied to git history, backups and every developer machine, so anyone with the code has the password.",
        "Read secrets from environment variables or a secrets manager, and rotate any secret that was committed.",
        "SECRET_KEY = 'dev-secret-123'", "SECRET_KEY = os.environ['SECRET_KEY']"),
    "B106": ("Hardcoded password in a function argument",
        "Same risk as a hardcoded password: it is visible to anyone who can read the code or the git history.",
        "Pass the secret in from configuration or the environment instead of writing it in the call.",
        "connect(user='admin', password='admin123')", "connect(user='admin', password=os.environ['DB_PASSWORD'])"),
    "B107": ("Hardcoded password as a default value",
        "A default password in a function signature quietly becomes the real password whenever the caller forgets to pass one.",
        "Make the argument required, or default to None and fail loudly if it is missing.",
        "def login(pw='admin123'): ...", "def login(pw):\n    ..."),
    "B108": ("Insecure temporary file or directory",
        "Fixed names in /tmp can be guessed, pre-created or replaced by another user (symlink attacks).",
        "Use the tempfile module, which creates unique files with safe permissions.",
        "open('/tmp/report.txt', 'w')", "with tempfile.NamedTemporaryFile('w', suffix='.txt') as f: ..."),
    "B110": ("try / except / pass",
        "Swallowing every error hides failures, including security failures, so problems go unnoticed.",
        "Catch the specific exception you expect and log it or handle it.",
        "try:\n    risky()\nexcept Exception:\n    pass", "try:\n    risky()\nexcept ValueError as e:\n    logger.warning('bad value: %s', e)"),
    "B113": ("Request without a timeout",
        "Without a timeout one slow or malicious server can hang your program forever.",
        "Always pass a timeout to requests calls.",
        "requests.get(url)", "requests.get(url, timeout=10)"),
    "B201": ("Flask running in debug mode",
        "The Werkzeug debugger lets anyone who reaches the page run Python code on the server.",
        "Never run debug=True outside your own machine. Turn it on only through an environment variable.",
        "app.run(debug=True)", "app.run(debug=os.environ.get('FLASK_DEBUG') == '1')"),
    "B301": ("Pickle deserialization",
        "Unpickling data can run arbitrary code chosen by whoever made the data.",
        "Do not unpickle data you did not create. Use JSON or another data-only format.",
        "pickle.loads(data)", "json.loads(data)"),
    "B302": ("marshal deserialization",
        "marshal is not safe for untrusted data and can crash or run unexpected code.",
        "Use JSON for data that comes from outside.",
        "marshal.loads(data)", "json.loads(data)"),
    "B303": ("Weak hash (MD5/SHA1)",
        "MD5 and SHA1 can be broken, so attackers can forge matching hashes.",
        "Use SHA-256 or stronger. For passwords use bcrypt, scrypt or argon2.",
        "hashlib.md5(data)", "hashlib.sha256(data)"),
    "B306": ("mktemp is insecure",
        "mktemp only returns a name, and another process can create that file before you do (race condition).",
        "Use tempfile.mkstemp or NamedTemporaryFile, which create the file safely.",
        "tempfile.mktemp()", "fd, path = tempfile.mkstemp()"),
    "B307": ("eval used",
        "eval runs any string as Python code, so user input can take over your program.",
        "Use ast.literal_eval for plain data, or a real parser for expressions.",
        "eval(expression)", "ast.literal_eval(expression)"),
    "B308": ("mark_safe used",
        "mark_safe turns off HTML escaping, so user text can inject scripts into the page (XSS).",
        "Let the template escape the text. Use mark_safe only on HTML you wrote yourself.",
        "mark_safe(user_text)", "{{ user_text }}  # auto-escaped"),
    "B310": ("urlopen with unchecked scheme",
        "urlopen also opens file:// and custom schemes, so a user-supplied URL can read local files.",
        "Check the URL starts with https:// (or http://) before opening it.",
        "urlopen(user_url)", "if not user_url.startswith(('https://', 'http://')):\n    raise ValueError('bad url')"),
    "B311": ("Predictable random numbers",
        "random is not secure: its output can be predicted, so tokens or codes made with it can be guessed.",
        "Use the secrets module for tokens, passwords and one-time codes.",
        "token = str(random.randint(0, 999999))", "token = secrets.token_hex(16)"),
    "B312": ("Telnet used",
        "Telnet sends everything, including passwords, as plain text.",
        "Use SSH (for example paramiko) instead.",
        "telnetlib.Telnet(host)", "paramiko.SSHClient()"),
    "B320": ("Unsafe XML parsing",
        "Untrusted XML can expand into huge data (billion laughs) or read local files (XXE).",
        "Use the defusedxml package to parse XML from outside.",
        "xml.etree.ElementTree.parse(f)", "defusedxml.ElementTree.parse(f)"),
    "B324": ("Weak hash (MD5/SHA1)",
        "MD5 and SHA1 are broken for security use, so attackers can create collisions or reverse short inputs.",
        "Use SHA-256 or better. For passwords use bcrypt, scrypt or argon2, not a plain hash.",
        "hashlib.md5(password.encode())", "hashlib.sha256(data).hexdigest()"),
    "B501": ("TLS certificate check turned off",
        "verify=False accepts any certificate, so an attacker on the network can read and change the traffic (man-in-the-middle).",
        "Keep verify=True. If you use a private CA, point verify to its certificate file.",
        "requests.get(url, verify=False)", "requests.get(url, timeout=10)"),
    "B502": ("Insecure SSL/TLS version",
        "Old protocol versions have known attacks.",
        "Use ssl.create_default_context() and let Python choose a modern version.",
        "ssl.wrap_socket(s, ssl_version=ssl.PROTOCOL_SSLv3)", "ctx = ssl.create_default_context()"),
    "B506": ("Unsafe YAML loading",
        "yaml.load can create arbitrary Python objects, which can run code embedded in the file.",
        "Use yaml.safe_load for any YAML you did not write yourself.",
        "yaml.load(text)", "yaml.safe_load(text)"),
    "B602": ("subprocess with shell=True",
        "With shell=True the text is run by the shell, so input like '; rm -rf ~' becomes a second command (command injection).",
        "Pass the command as a list and leave shell off. Validate any user value.",
        "subprocess.run(f'ls {path}', shell=True)", "subprocess.run(['ls', path])"),
    "B603": ("subprocess call (advisory)",
        "Running an external program is fine on its own, but the arguments must never be built from unchecked user input.",
        "Pass arguments as a list, use fixed program names and validate user values.",
        "subprocess.run(cmd_from_user)", "subprocess.run(['git', 'status'])"),
    "B605": ("Shell command via os.system",
        "os.system hands the text to the shell, so user input can add extra commands.",
        "Use subprocess.run with a list of arguments instead.",
        "os.system('ping ' + host)", "subprocess.run(['ping', '-c', '1', host])"),
    "B607": ("Partial executable path (advisory)",
        "A bare program name is searched in PATH, so a fake program earlier in PATH could run instead.",
        "Use the full path for sensitive programs, or make sure PATH is controlled.",
        "subprocess.run(['git', 'status'])", "subprocess.run(['/usr/bin/git', 'status'])"),
    "B608": ("SQL injection through string building",
        "Putting user text into a query string lets an attacker change the query, for example to read or delete the whole table.",
        "Use parameterised queries: the database treats the values as data, never as SQL.",
        "cur.execute(f\"SELECT * FROM users WHERE name = '{name}'\")", "cur.execute('SELECT * FROM users WHERE name = ?', (name,))"),
    "B701": ("Jinja2 autoescape off",
        "Without autoescape, user text is put into the page as HTML, which allows script injection (XSS).",
        "Create the environment with autoescape=True (or select_autoescape()).",
        "Environment(autoescape=False)", "Environment(autoescape=True)"),
}


def _row(test_id: str, test_name: str = ""):
    row = _L.get(test_id)
    if row:
        return row
    name = (test_name or test_id).replace("_", " ")
    return (name,
            "Bandit marked this line as a possible security problem.",
            "Read the rule description, avoid building commands/queries/paths from user input and keep secrets out of the code.",
            "", "")


def tip(test_id: str, test_name: str = "") -> str:
    """One short line shown on hover: how to avoid it next time."""
    return _row(test_id, test_name)[2]


def lesson(test_id: str, test_name: str = "") -> dict:
    title, why, avoid, bad, good = _row(test_id, test_name)
    return {"rule": test_id, "title": title, "why": why, "avoid": avoid, "bad": bad, "good": good}


def lesson_markdown(test_id: str, test_name: str = "") -> str:
    d = lesson(test_id, test_name)
    out = [f"# {d['title']}  ({d['rule']})", "", "**Why it is dangerous**", "", d["why"], "",
           "**How to avoid it next time**", "", d["avoid"], ""]
    if d["bad"]:
        out += ["**Risky**", "", "```python", d["bad"], "```", "", "**Safer**", "", "```python", d["good"], "```", ""]
    return "\n".join(out)

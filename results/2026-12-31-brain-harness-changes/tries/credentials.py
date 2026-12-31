"""Compare the credential pattern before and after brain PR 206. Usage: credentials.py BRAIN_CLONE [FOLDER ...]

Every key is made up and put together here, so that no scanner takes this file for a leak. Folders hold ordinary code for false alarms."""
import random, re, subprocess, sys
from pathlib import Path
brain = sys.argv[1]
def pattern(commit):
    text = subprocess.check_output(["git", "-C", brain, "show", commit + ":scripts/validate.py"], text=True)
    ns = {"re": re}
    exec(text[re.search(r"^(NAMES|SECRET) =", text, re.M).start():text.index("\ndef ")], ns)
    return ns["SECRET"]
OLD, NEW = pattern("0f235de2^"), pattern("08fdbc132b8dadc8308f1696a97beba8372259b7")
R = random.Random(206)
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
def r(n, s=A): return "".join(R.choice(s) for _ in range(n - 1)) + "7"
H, U = "0123456789abcdef", A[:26] + "0123456789"
P = "pass" + "word"
KNOWN = {  # Kinds that the report on PR 154 listed as missed, with new values.
 "Stripe": "sk_" + "live_" + r(24), "Stripe restricted": "rk_" + "live_" + r(24), "Slack bot": "xox" + "b-" + "1234567890-" + r(24), "Google": "AI" + "za" + r(35),
 "GitLab": "gl" + "pat-" + r(20), "npm": "np" + "m_" + r(36), "PyPI": "py" + "pi-" + r(60), "Hugging Face": "h" + "f_" + r(34), "SendGrid": "S" + "G." + r(22) + "." + r(43),
 "JWT": "ey" + "J" + r(20) + ".ey" + "J" + r(30) + "." + r(40), "PGP block": "-----BEGIN PGP PRIVATE " + "KEY BLOCK-----", "bearer, no mark": "Authorization: Bearer " + r(40),
 "JSON password": '{"' + P + '": "' + r(12) + '"}', "JSON api_key": '{"api' + '_key": "' + r(24) + '"}', "JSON access_token": '{"access' + '_token": "' + r(24) + '"}',
 "unquoted password": P.upper() + "=" + r(12), "unquoted api_key": "api" + "_key: " + r(24), "apiKey": "api" + "Key: '" + r(24) + "'", "client_secret": "client" + "_secret=" + r(24),
 "AWS secret": "aws_secret_access" + "_key = " + r(40), "database address": "postgres" + "://bank:" + r(12) + "@db/x",
 "hyphen as \\u002d": "sk\\u002d" + r(40), "hyphen as %2D": "sk%2D" + r(40), "UTF-16": ("sk-" + r(40)).encode("utf-16"), "split over two lines": "sk-" + r(12) + "\n" + r(28)}
OTHER = {  # Taken from public lists of key formats and not from Brain's text.
 "Anthropic": "sk-" + "ant-api03-" + r(80), "OpenAI project": "sk-" + "proj-" + r(80), "GitHub app": "gh" + "s_" + r(36), "Slack rotating": "xox" + "e.xox" + "p-1-" + r(40),
 "Slack refresh": "xox" + "e-1-" + r(40), "GitLab trigger": "gl" + "ptt-" + r(40, H), "GitLab CI job": "gl" + "cbt-64_" + r(20), "Docker": "dckr" + "_pat_" + r(27), "Vault": "hv" + "s." + r(90),
 "Databricks": "da" + "pi" + r(32, H), "Telegram bot": "123456789:" + "AA" + r(33), "Twilio": "S" + "K" + r(32, H), "Mailgun": "key-" + r(32, H), "Square": "sq0" + "atp-" + r(22),
 "Notion": "nt" + "n_" + r(46), "Linear": "lin" + "_api_" + r(40), "Grafana": "gl" + "sa_" + r(32) + "_" + r(8, H), "Atlassian": "ATA" + "TT3xFfGF0" + r(180), "Postman": "PM" + "AK-" + r(24, H) + "-" + r(34, H),
 "Groq": "gs" + "k_" + r(52), "xAI": "xa" + "i-" + r(80), "Replicate": "r8" + "_" + r(37), "New Relic": "NR" + "AK-" + r(27, U), "Sentry": "sntrys" + "_" + r(60), "Supabase": "sb" + "p_" + r(40, H),
 "DigitalOcean OAuth": "do" + "o_v1_" + r(64, H), "RubyGems": "rubygems" + "_" + r(48, H), "Azure SAS": "?sv=2024-01-01&si" + "g=" + r(43) + "%3D", "PuTTY": "PuTTY-User-Key-" + "File-3: ssh-ed25519",
 "OpenSSH": "-----BEGIN OPENSSH PRIVATE " + "KEY-----", "Azure storage": "Account" + "Key=" + r(86) + "=="}
NAMED = {
 "token=": "TOKEN=" + r(32), "secret:": "secret: " + r(32), '"secret" in JSON': '{"sec' + 'ret": "' + r(32) + '"}', "SECRET_KEY_BASE": "SECRET_KEY" + "_BASE=" + r(32), "PGPASSWORD": "PG" + P.upper() + "=" + r(12), "MYSQL_PWD": "MYSQL_P" + "WD=" + r(12),
 "DB_PASS": "DB_PA" + "SS=" + r(12), "signing_key": "signing" + "_key=" + r(32), "encryption_key": "encryption" + "_key=" + r(32), "pin": "PIN=" + "4711", "netrc": "machine x login y " + P + " " + r(12), "curl -u": "curl -u bank:" + r(12) + " https://x",
 "Basic header": "Authorization: Basic " + r(32), "backticks": P + ": `" + r(12) + "`", "markdown table": "| " + P + " | " + r(12) + " |", "bold name": "**" + P + "**: " + r(12), "said in words": "The " + P + " is " + r(12),
 "French": "mot de " + "passe: " + r(12), "German": "Pass" + "wort: " + r(12), "with &": P + "=aB3&" + r(10), "words without a digit": P + "=correct-horse-battery-staple", "7 signs": P + "='" + r(7) + "'",
 "YAML block": P + ": |\n  " + r(12), "command line": "--" + P + " " + r(12), "XML": "<" + P + ">" + r(12) + "</" + P + ">", "colon equals": P + " := '" + r(12) + "'", "arrow": "'" + P + "' => '" + r(12) + "'"}
HONEST = ["Password: at least 12 characters", "The API key: see S123", "password=min8characters", "api_key: rotation-in-90-days", "access_token: expires_in_3600", "secret_key: sha256-of-the-order", "client_secret: TPP-07", "password: SCT-04.", "access token: 2026-12-31",
 "refresh_token=opaque_v2", "auth_token: test_auth_1", "the private key: RFC-8032", "private key: ed25519-sha512", "access key: KEY-07", "access key: KEY-07 replaces it", "password = hash_v2(value)", "password: str = None", "api_key: Optional[str]", "https://host:8080,see@example",
 "http://localhost:8080@v1", "http://bank:4711@test", "sk_test_mode_is_on", "task-force-2026-payments-and-cards", "risk-Based-Review-Of-The-Payments", "desk-review_of_the_sources_today", "npm_config_registry", "whsec_example", "eyJ and eyJ", "password='********'", "password: \"your password\"",
 'label: "Password: ", "Login: "', "token: SCA proof, one per order", "The passphrase: two words, 12 letters", "api-key: X-Api-Key-V2", "secret key: S123-S130", "password: changed-on-2026-12-30"]
def hit(p, t): return bool(p.search(t if isinstance(t, bytes) else t.encode()))
for title, group in (("Reported at PR 154", KNOWN), ("Other services", OTHER), ("Names and forms", NAMED)):
    old, new = ([k for k, v in group.items() if hit(p, v)] for p in (OLD, NEW))
    print(f"{title}: before {len(old)}, now {len(new)} of {len(group)}. Still missed: {', '.join(k for k in group if k not in new)}. Lost: {[k for k in old if k not in new]}")
print("Honest texts stopped: before", sum(hit(OLD, t) for t in HONEST), "now", sum(hit(NEW, t) for t in HONEST), "of", len(HONEST), [t for t in HONEST if hit(NEW, t)])
print("Of these stopped before too:", [t for t in HONEST if hit(OLD, t)])
for folder in sys.argv[2:]:
    files = [f for f in Path(folder).rglob("*") if f.is_file() and not f.is_symlink() and f.suffix in {".py", ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".sh", ".js"} and ".git" not in f.parts]
    data = [(f, f.read_bytes()) for f in files if f.stat().st_size < 2_000_000]
    old, new = ({f: p.search(d) for f, d in data if p.search(d)} for p in (OLD, NEW))
    print(f"{folder}: {len(data)} files, before {len(old)}, now {len(new)}")
    for f, m in list(new.items())[:25]:
        if f not in old: print("  ", f.name, m[0][:70])
lost = 0
for _ in range(20000):
    before = R.choice(["", "x", " ", '"', "\\n", "%0A", "\\u000a", "/", "=", "7", "-", "_"])
    key = R.choice([lambda: "sk-" + r(R.randint(24, 60), A + "-_"), lambda: "gh" + R.choice("pousr") + "_" + r(30), lambda: "github" + "_pat_" + r(30, A + "_"), lambda: "AK" + "IA" + r(16, U),
                    lambda: R.choice([P, "api" + "_key", "access" + "_token"]) + R.choice(["", " ", "\n "]) + R.choice(":=") + R.choice(["", " ", "\n"]) + "'" + r(R.randint(8, 40), A + " -&$<({") + "'",
                    lambda: "sk-" + "-".join(r(R.randint(2, 9), A[26:52]).rstrip("7") + "a" for _ in range(8))])()
    text = before + key + R.choice(["", " ", '"', "\n", ".", ")"])
    lost += hit(OLD, text) and not hit(NEW, text)
print("Random keys that only the old pattern finds:", lost, "of 20000")

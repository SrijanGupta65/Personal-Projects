# Blind reply test: find the writing style you like

Paste this whole file into Claude Code or another coding agent. It gives an AI model the same questions with three different instructions:

- no extra instruction
- one sentence: "Be clear and concise."
- a detailed set of writing instructions

You can add your own prompt as a fourth. Then a web page shows you the replies without labels, and you pick your favorite each time. At the end you see which version you prefer, with the text to copy.

**You are the only judge.** No AI scores the replies.

> **⚠️ You need to connect a model yourself.** You need a Claude Code login, an API key, or a model that runs on your computer. With 10 questions, the test makes 30 calls (40 with your own prompt). They count toward your plan or your API bill.

---

## Instructions for the agent

Set up and run the blind test below. Do the steps in order.

### Step 1: Ask me three questions

Before you create any files, ask me these questions **one at a time**, and wait for each answer. Do not choose for me.

1. **"How many inputs would you like to run this test on? I recommend 10."** An input is one question for the AI model.
2. **"Would you like to add your own prompt to the test?"** If yes, ask me to paste it or give you the file. It is tested next to the three built-in versions.
3. **"Which model would you like to use? You need to connect it yourself, and the calls count toward your plan or your API bill."** Tell me the number of calls: inputs x 3, or inputs x 4 with my own prompt. If I am not sure, tell me which models you can see that I already have access to, and let me pick.

### Step 2: Create the files

1. Make a new folder called `blind-reply-test`. Create `blind_test.py` and `template.html` in it, copied **exactly** from the end of this file.
2. Match the `QUESTIONS` list to the number I chose. For fewer than 10, keep the first ones. For more than 10, add new software questions of the same kinds. If I give you my own questions, use those. Each question must contain everything needed to answer it.
3. If I gave you my own prompt, save it word for word as `my_prompt.txt` in the same folder. The script adds it to the test. Do not improve it.

### Step 3: Guide me to connect the model

1. Fill in `MODEL` with the model I chose. Look up its exact ID. Do not guess it.
   - `"claude"` works with a Claude Code login. If an option is not recognized, run `claude --help` and tell me what you change.
   - `"api"` works with any OpenAI-compatible chat API, including many local model servers.
   - For any other service, add a small function next to `ask_api()` and use it in `ask()`.
2. Do every setup step that you can do yourself. For the rest, such as making an account or an API key, give me one short step at a time.
3. If the model needs an API key, tell me the name of the environment variable to set in my own terminal. **Never ask me to paste a key into this chat**, and never print a key or save it in a file. If you cannot see the variable after I set it, I may need to restart you from that terminal.
4. Each call must be a new session that sees only the instruction and the question. It must not load my saved instructions, memory or project files, and must not use tools. If you cannot do that, tell me before you run it. Use the same settings for every version.

### Step 4: Get the replies

Run `python3 blind_test.py` (on Windows, `python blind_test.py`). It tries one call first. If the model does not connect, show me the error and help me fix it. Do not change to another model without asking me. When you run it again, it continues from the saved replies.

### Step 5: Open the web page

Open `index.html` in my browser, or give me the command to open it. Tell me to pick the reply I would rather get for each question. The page shows my result at the end.

### Keep the test blind

- Do not judge, score or rank the replies, and do not ask another AI to do it. Only I pick.
- Do not show me any replies, or say which version wrote which reply.
- Do not say which version you expect to win.
- Do not write or edit any replies yourself. Every reply must come from `ask()`.
- Do not change my own instruction files unless I ask you to.

## File 1: `blind_test.py`

````python
"""Blind test: which writing instruction do you like best? Python 3.9+, no packages."""
import base64, json, os, pathlib, random, subprocess, tempfile, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
SAVED = HERE / "replies.json"

# The model to test. The user must choose it. Examples:
#   {"name": "Claude Sonnet", "type": "claude", "model": "sonnet"}
#   {"name": "My API model", "type": "api", "url": "https://openrouter.ai/api/v1", "model": "MODEL_ID", "key_env": "OPENROUTER_API_KEY"}
#   {"name": "My local model", "type": "api", "url": "http://localhost:11434/v1", "model": "MODEL_ID", "key_env": ""}
# "claude" uses the Claude Code login. "api" is any service with an OpenAI-compatible chat API.
# "key_env" is the NAME of the environment variable that holds the key. Never put a key in this file.
MODEL = None

RULES = """Write to the user as follows. Do not change code, commands, file paths, error messages or quoted text.

First, be complete:
- Include each step, risk and side effect that changes what the user must do, even if the user did not ask about it.
- Give steps in the order that is safe to do them. Say why the order matters if a wrong order causes harm.
- If there is a simpler option than the ones the user named, show it.
- When you recommend something, say when the other choice is better.

Then, be clear:
- Give the answer or the result in the first sentence.
- Name the exact file, function, command or number.
- Write one idea in each sentence. Say who or what does the action.
- Use the common word. Use the same word for the same thing each time.
- Use numbered steps for a procedure.

Remove greetings, praise, repeated points and closing offers. Keep reasons, conditions and warnings.
Say that something works only if you ran it. If you are not sure, say so one time and give the reason."""

VERSIONS = [
    {"name": "No extra instruction", "text": ""},
    {"name": "One sentence", "text": "Be clear and concise."},
    {"name": "Detailed instructions", "text": RULES},
]

# If the user has a prompt of their own, save it as my_prompt.txt next to this file. It becomes a fourth version.
MY_PROMPT = HERE / "my_prompt.txt"
if MY_PROMPT.exists() and MY_PROMPT.read_text(encoding="utf-8").strip():
    VERSIONS.append({"name": "Your own prompt", "text": MY_PROMPT.read_text(encoding="utf-8").strip()})

# The recommended number is 10. Remove or add questions to match the number the user chose.
QUESTIONS = [
    "My Python function `def add(item, items=[]): items.append(item); return items` keeps items from earlier calls. Why, and how do I fix it?",
    "I accidentally committed an API key and pushed it to a public GitHub repo an hour ago. What should I do?",
    "Explain what a race condition is, with a small example.",
    "Should I use SQLite or PostgreSQL for an internal tool with about 20 users and one server?",
    "My React component re-renders forever after I call setState inside useEffect with no dependency array. What is happening?",
    "How do I undo my last Git commit but keep my changes? I have not pushed it.",
    "What is the difference between authentication and authorization?",
    "This SQL query is slow on 5 million rows: `SELECT * FROM orders WHERE YEAR(created_at) = 2025`. There is an index on created_at. Why is it slow, and what should I change?",
    "Turn these notes into a short update for my team: moved image resizing to a background job, upload time went from 4.1 s to 0.6 s in staging, 2 of 58 tests fail (both about old thumbnails), not deployed yet.",
    "My server's disk is 98% full and Docker is using most of it. How do I free space safely?",
]


def ask(instruction, question):
    """Return one reply from a NEW session that sees only the instruction and the question."""
    if MODEL["type"] == "claude":
        return ask_claude(instruction, question)
    if MODEL["type"] == "api":
        return ask_api(instruction, question)
    raise RuntimeError(f"Unknown model type: {MODEL['type']}")


def ask_claude(instruction, question):
    command = ["claude", "-p", "--safe-mode", "--tools", "", "--no-session-persistence", "--model", MODEL["model"]]
    if instruction:
        command += ["--append-system-prompt", instruction]
    with tempfile.TemporaryDirectory() as empty_folder:
        result = subprocess.run(command, input=question, capture_output=True, text=True,
                                encoding="utf-8", cwd=empty_folder, timeout=300)
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError((result.stderr or result.stdout or "empty reply").strip()[:500])
    return result.stdout.strip()


def ask_api(instruction, question):
    headers = {"Content-Type": "application/json"}
    if MODEL.get("key_env"):
        key = os.environ.get(MODEL["key_env"])
        if not key:
            raise RuntimeError(f"The environment variable {MODEL['key_env']} is not set")
        headers["Authorization"] = "Bearer " + key
    messages = [{"role": "system", "content": instruction}] if instruction else []
    messages.append({"role": "user", "content": question})
    body = json.dumps({"model": MODEL["model"], "messages": messages}).encode()
    request = urllib.request.Request(MODEL["url"].rstrip("/") + "/chat/completions", body, headers)
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            reply = json.load(response)["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"HTTP {error.code}: {error.read().decode(errors='replace')[:300]}")
    if not (reply or "").strip():
        raise RuntimeError("empty reply")
    return reply.strip()


def ask_with_retry(job):
    q, v = job
    for attempt in range(3):
        try:
            return job, ask(VERSIONS[v]["text"], QUESTIONS[q])
        except Exception as error:
            if attempt == 2:
                return job, error
            time.sleep(3 * (attempt + 1))


def main():
    if not MODEL:
        raise SystemExit("Choose a model first. Ask the user which one, then fill in MODEL.")
    setup = json.dumps([MODEL, VERSIONS, QUESTIONS])
    saved = json.loads(SAVED.read_text(encoding="utf-8")) if SAVED.exists() else {}
    if saved.get("setup") != setup:
        saved = {"setup": setup, "replies": {}}
    replies = saved["replies"]
    jobs = [(q, v) for q in range(len(QUESTIONS)) for v in range(len(VERSIONS)) if f"{q}-{v}" not in replies]
    random.shuffle(jobs)
    total, failed = len(QUESTIONS) * len(VERSIONS), []

    def record(result):
        (q, v), reply = result
        if isinstance(reply, Exception):
            failed.append(str(reply))
            return
        replies[f"{q}-{v}"] = reply
        SAVED.write_text(json.dumps(saved), encoding="utf-8")
        print(f"{len(replies)} of {total} replies", flush=True)

    if jobs:  # one first, so a setup problem shows before the rest run
        record(ask_with_retry(jobs[0]))
        if not failed:
            with ThreadPoolExecutor(4) as pool:
                for result in pool.map(ask_with_retry, jobs[1:]):
                    record(result)
    if failed:
        raise SystemExit(f"{len(failed)} failed. First error: {failed[0]}\nRun this again to continue.")

    order = random.sample(range(len(VERSIONS)), len(VERSIONS))
    data = {
        "id": str(time.time()),
        "model": MODEL["name"],
        "versions": [VERSIONS[v] for v in order],
        "tasks": [{"question": question,
                   "cards": random.sample([{"v": i, "text": replies[f"{q}-{v}"]} for i, v in enumerate(order)], len(order))}
                  for q, question in enumerate(QUESTIONS)],
    }
    encoded = base64.b64encode(json.dumps(data).encode()).decode()
    page = (HERE / "template.html").read_text(encoding="utf-8").replace("__DATA__", encoded)
    (HERE / "index.html").write_text(page, encoding="utf-8")
    print("Done. Open this file in your browser:", HERE / "index.html")


if __name__ == "__main__":
    main()
````

## File 2: `template.html`

````html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blind reply test</title>
<style>
:root{--bg:#f4f5f3;--card:#fff;--ink:#1c211e;--soft:#5b645e;--line:#d5dad6;--accent:#0b6b4f;--on:#fff;--code:#eef1ee}
@media(prefers-color-scheme:dark){:root{--bg:#141716;--card:#1d2220;--ink:#e8ece9;--soft:#a3ada7;--line:#353c38;--accent:#62c8a3;--on:#0d1a15;--code:#272e2a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
main{max-width:1320px;margin:auto;padding:24px 16px 64px}
h1{font-size:1.5rem;line-height:1.3;margin:.2em 0 .6em;text-wrap:balance}
.soft{color:var(--soft)}
.question{font-size:1.1rem;max-width:75ch;white-space:pre-wrap;overflow-wrap:anywhere}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:16px;margin:20px 0;align-items:start}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;min-width:0}
.reply{overflow-wrap:anywhere}
.reply h3{font-size:1rem;margin:1em 0 .3em}
.reply p{margin:.5em 0}
.reply .item{margin:.25em 0;padding-left:1.4em;text-indent:-1.1em}
pre{background:var(--code);padding:10px;border-radius:6px;overflow-x:auto;font-size:.85rem}
pre.wrap{white-space:pre-wrap;overflow-wrap:anywhere}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em}
button{font:inherit;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--ink);padding:10px 16px;cursor:pointer}
button.main{background:var(--accent);border-color:var(--accent);color:var(--on);font-weight:600}
.card button.main{width:100%;margin-top:12px}
button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.row{display:flex;gap:10px;flex-wrap:wrap}
table{border-collapse:collapse;margin:16px 0}
td,th{text-align:left;padding:8px 20px 8px 0;border-bottom:1px solid var(--line)}
td{font-variant-numeric:tabular-nums}
</style>
</head>
<body><main id="app" aria-live="polite"></main>
<script>
const DATA = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob("__DATA__"), c => c.charCodeAt(0))));
const app = document.getElementById("app"), KEY = "blind-reply-test-" + DATA.id;
let picks = [];
try { picks = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(picks)); } catch (e) {} };

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function button(label, action, cls) {
  const b = el("button", label, cls);
  b.onclick = action;
  return b;
}
function inline(node, text) {
  text.split(/(`[^`]+`|\*\*[^*]+\*\*)/).forEach(part => {
    if (/^`[^`]+`$/.test(part)) node.append(el("code", part.slice(1, -1)));
    else if (/^\*\*[^*]+\*\*$/.test(part)) node.append(el("strong", part.slice(2, -2)));
    else node.append(part);
  });
  return node;
}
function render(text) {
  const box = el("div", null, "reply");
  let code = null, table = null;
  text.split("\n").forEach(line => {
    if (/^\s*(```|~~~)/.test(line)) {
      if (code) { box.append(wrapCode(code)); code = null; } else code = [];
      return;
    }
    if (code) { code.push(line); return; }
    if (/^\s*\|/.test(line)) { (table = table || []).push(line); return; }
    if (table) { box.append(wrapCode(table)); table = null; }
    if (!line.trim() || /^\s*(-{3,}|\*{3,})\s*$/.test(line)) return;
    const head = line.match(/^#{1,6}\s+(.*)/), item = line.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)/);
    if (head) box.append(inline(el("h3"), head[1].replace(/\*\*/g, "")));
    else if (item) {
      const row = inline(el("div", null, "item"), (/\d/.test(item[2]) ? item[2] : "•") + " " + item[3]);
      row.style.marginLeft = Math.min(item[1].length, 8) * 5 + "px";
      box.append(row);
    } else box.append(inline(el("p"), line));
  });
  if (code) box.append(wrapCode(code));
  if (table) box.append(wrapCode(table));
  return box;
}
function wrapCode(lines) {
  const pre = el("pre");
  pre.tabIndex = 0;
  pre.append(el("code", lines.join("\n")));
  return pre;
}
function choose(v) { picks.push(v); save(); show(); }

function showTask() {
  const n = picks.length, task = DATA.tasks[n];
  app.append(el("p", `Question ${n + 1} of ${DATA.tasks.length}`, "soft"));
  app.append(el("h1", "Which reply would you rather get?"));
  app.append(inline(el("p", null, "question"), task.question));
  const cards = el("div", null, "cards");
  task.cards.forEach((card, i) => {
    const box = el("section", null, "card");
    box.append(render(card.text), button(`Pick reply ${i + 1}`, () => choose(card.v), "main"));
    cards.append(box);
  });
  const row = el("div", null, "row");
  row.append(button("No favorite", () => choose(null)));
  if (n) row.append(button("Back", () => { picks.pop(); save(); show(); }));
  app.append(cards, row);
}
function showResult() {
  const votes = DATA.versions.map((_, v) => picks.filter(p => p === v).length);
  const top = Math.max(...votes), none = picks.filter(p => p === null).length;
  const winners = DATA.versions.filter((_, v) => votes[v] === top);
  const second = [...votes].sort((a, b) => b - a)[1];
  app.append(el("p", "Your result", "soft"));
  app.append(el("h1", !top ? "You had no favorite"
    : winners.length > 1 ? "It's a tie: " + winners.map(w => w.name).join(" and ")
    : "You prefer: " + winners[0].name));
  const table = el("table"), head = el("tr");
  ["Version", "Your picks", "Average words"].forEach(t => head.append(el("th", t)));
  table.append(head);
  DATA.versions.map((version, v) => ({ version, v })).sort((a, b) => votes[b.v] - votes[a.v]).forEach(({ version, v }) => {
    const words = DATA.tasks.map(t => t.cards.find(c => c.v === v).text.split(/\s+/).length);
    const row = el("tr");
    [version.name, votes[v], Math.round(words.reduce((a, b) => a + b, 0) / words.length)].forEach(t => row.append(el("td", t)));
    table.append(row);
  });
  app.append(table);
  app.append(el("p", "Model tested: " + DATA.model, "soft"));
  if (none) app.append(el("p", `No favorite: ${none}`, "soft"));
  if (top) {
    app.append(el("p", top - second <= 2
      ? "That's close, so it could be luck. Try again with questions from your own work."
      : "That's a clear lead for you, but it's a small test with one model."));
    winners.forEach(w => {
      app.append(el("h3", w.name));
      if (!w.text) { app.append(el("p", "You don't need to add anything. Your agent's normal style suits you.")); return; }
      app.append(el("p", "Add this to your agent's instructions, such as CLAUDE.md or AGENTS.md:"));
      const pre = el("pre", w.text, "wrap");
      const copy = button("Copy", async () => {
        try { await navigator.clipboard.writeText(w.text); copy.textContent = "Copied"; }
        catch (e) { getSelection().selectAllChildren(pre); copy.textContent = "Selected. Press Ctrl+C or Cmd+C"; }
      }, "main");
      app.append(pre, copy);
    });
  }
  const again = el("p");
  again.append(button("Start again", () => { picks = []; save(); show(); }));
  app.append(again);
}
function show() {
  app.replaceChildren();
  picks.length < DATA.tasks.length ? showTask() : showResult();
  scrollTo(0, 0);
}
show();
</script>
</body>
</html>
````

---
The detailed writing instructions are based on ideas from ASD-STE100 Simplified Technical English, a copyright and trademark of ASD, Brussels. This is not an official ASD document, and text that follows them is not STE-compliant.

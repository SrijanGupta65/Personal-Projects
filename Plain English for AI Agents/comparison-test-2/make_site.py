"""Build the blind preference test page.

Usage: uv run --with markdown-it-py python make_site.py
"""

import json
import pathlib
import random

from markdown_it import MarkdownIt

TASKS = 10

# html=False shows any HTML inside a reply as text instead of running it.
markdown = MarkdownIt("commonmark", {"html": False}).enable("table")


def main():
    questions = {t["id"]: t["prompt"] for t in json.loads(pathlib.Path("tasks.json").read_text())}
    replies = {}
    for line in pathlib.Path("results/replies.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["ok"]:
            replies[(r["task"], r["prompt"], r["run"])] = r["text"]

    pages = []
    for task in random.sample(sorted(questions), TASKS):
        run = random.choice([1, 2])  # all three replies come from the same run
        cards = [{"key": key, "html": markdown.render(replies[(task, key, run)])} for key in "XYZ"]
        pages.append({"question": markdown.render(questions[task]), "cards": cards})

    # A new id for each build, so old picks are not applied to new tasks.
    data = {"id": str(random.randrange(10**9)), "pages": pages}
    # "<" is escaped so that reply text cannot close the script tag.
    text = json.dumps(data).replace("<", "\\u003c")

    out = pathlib.Path("site/index.html")
    out.parent.mkdir(exist_ok=True)
    out.write_text(TEMPLATE.replace("__DATA__", text))
    print(f"Wrote {out} with {len(pages)} tasks")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blind preference test</title>
<style>
  body { font: 15px/1.5 system-ui, sans-serif; margin: 0; padding: 24px; background: #f4f4f5; color: #18181b; }
  #question, #end { background: #fff; border-radius: 8px; padding: 4px 16px; }
  #cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; margin-top: 16px; }
  .card { background: #fff; border: 2px solid #d4d4d8; border-radius: 8px; padding: 4px 16px; cursor: pointer; min-width: 0; }
  .card:hover, .card:focus { border-color: #2563eb; }
  pre { background: #f4f4f5; padding: 10px; overflow-x: auto; border-radius: 6px; }
  code { font: 13px ui-monospace, monospace; }
  table { border-collapse: collapse; display: block; overflow-x: auto; }
  td, th { border: 1px solid #d4d4d8; padding: 4px 8px; }
  button { font: inherit; padding: 6px 14px; margin: 12px 8px 12px 0; cursor: pointer; }
</style>
</head>
<body>
<h2 id="progress"></h2>
<div id="question"></div>
<div id="cards"></div>
<div id="end" hidden></div>
<button id="back">Back</button>
<button id="restart">Start over</button>
<script>
const data = __DATA__;
const storageKey = "preference-test-" + data.id;

function shuffle(list) {
  for (let i = list.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [list[i], list[j]] = [list[j], list[i]];
  }
  return list;
}

// The card order is saved too, so a reload does not move the cards.
function newState() {
  return { picks: [], order: data.pages.map(() => shuffle([0, 1, 2])) };
}

let state = JSON.parse(localStorage.getItem(storageKey)) || newState();

function save() {
  localStorage.setItem(storageKey, JSON.stringify(state));
}

function show() {
  const number = state.picks.length;
  const done = number === data.pages.length;
  const question = document.getElementById("question");
  const cards = document.getElementById("cards");
  const end = document.getElementById("end");

  question.hidden = done;
  end.hidden = !done;
  cards.innerHTML = "";
  document.getElementById("back").disabled = number === 0;
  document.getElementById("progress").textContent =
    done ? "Done" : "Task " + (number + 1) + " of " + data.pages.length + ": click the reply you like best";

  if (done) {
    end.innerHTML = ["X", "Y", "Z"].map(key =>
      "<p>" + key + ": picked " + state.picks.filter(p => p === key).length + " times</p>").join("");
    return;
  }

  const page = data.pages[number];
  question.innerHTML = page.question;
  for (const index of state.order[number]) {
    const card = document.createElement("div");
    card.className = "card";
    card.tabIndex = 0;
    card.innerHTML = page.cards[index].html;
    const pick = () => {
      state.picks.push(page.cards[index].key);
      save();
      show();
      window.scrollTo(0, 0);
    };
    // Selecting text to copy it does not count as a pick.
    card.onclick = () => { if (!String(window.getSelection())) pick(); };
    card.onkeydown = event => { if (event.key === "Enter") pick(); };
    cards.appendChild(card);
  }
}

document.getElementById("back").onclick = () => { state.picks.pop(); save(); show(); };
document.getElementById("restart").onclick = () => {
  if (confirm("Delete your picks and start over?")) { state = newState(); save(); show(); }
};

save();
show();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()

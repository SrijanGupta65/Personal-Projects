# AI Reply Blind Test

**Find out which writing instruction gives you the AI replies you like best, without knowing which one you are picking.**

Many people add long instructions to make AI agents write better. This test shows whether those instructions work for you. An AI model answers the same questions under different instructions, and you pick your favorite replies on a web page with no labels. At the end, the page shows which version you prefer.

You are the only judge. No AI scores the replies.

## What it compares

1. **No extra instruction**
2. **One sentence:** "Be clear and concise."
3. **Detailed instructions,** based on ideas from ASD-STE100 Simplified Technical English
4. **Your own prompt** (optional)

## How to run it

You need:

- Claude Code or another coding agent
- Python 3.9 or later
- Access to one AI model: a Claude Code login, an API key, or a model on your computer

Steps:

1. Open [`blind-reply-test-prompt.md`](blind-reply-test-prompt.md) and copy the whole file.
2. Open your agent in an empty folder and paste it in.
3. Answer three questions: how many inputs to test (10 is recommended), whether to add your own prompt, and which model to use.
4. Pick your favorite reply to each question on the web page.
5. See your result, and copy the instruction you preferred.

With 10 inputs, the test makes 30 model calls, or 40 with your own prompt. They count toward your plan or your API bill. Do not paste an API key into the chat. The agent tells you how to set it in your terminal.

## Why I made it

I wrote a detailed prompt to make AI agents write more clearly, then tested it against "Be clear and concise." Qwen3 Coder 480B wrote the replies.

| Version | Important information kept (AI judge, 20 questions) | My blind picks (10 questions) |
|---|---|---|
| "Be clear and concise." | 78% | **7** |
| My detailed prompt | 74% | 2 |
| No extra instruction | 84%* | 1 |

The judge was gpt-oss-120b, a model from a different family, and it did not know which version wrote each reply. The gap between 78% and 74% could be luck.

\* The judge compared each reply with a reply that had no extra instruction. The 84% is a second reply with no extra instruction, so it shows the normal difference between two replies.

I preferred the one sentence. This was a small test with one model and one person, so your result may be different. That is why I made this version for you to run.

## Credits

The detailed instructions are based on ideas from ASD-STE100 Simplified Technical English, a copyright and trademark of ASD, Brussels. This is not an official ASD project, and text that follows the instructions is not STE-compliant.

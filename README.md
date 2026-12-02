# terminal-research-assistant

[Arabic version](README.ar.md)

## About

A terminal chat assistant built with the Gemini API. It remembers the conversation, answers your questions, and can save and list research notes in a SQLite database.

A second script, `extract.py`, reads a `.txt` file and saves each person's name, company, and email into a CSV file.

## Setup

1. Create and activate a virtual environment.
2. Install the libraries: `pip install -r requirements.txt`
3. Create a `.env` file in the project folder and add your key: `GEMINI_API_KEY=your_key`

## Run

```
python main.py
python extract.py
```

`extract.py` reads `s.txt` and writes `info.csv`.

## Commands

- `/reset`: clears the conversation, so the model forgets it.
- `/cost`: shows how many tokens you used so far and the estimated price.
- `/quit`: closes the app.

## How the cost is calculated

The API charges by tokens. A token is a small piece of text, about 4 letters. Input and output have separate prices, quoted per 1 million tokens:

- **Input tokens:** everything you send, including the whole conversation history.
- **Output tokens:** the model's reply, including its thinking tokens.

```
cost = input_tokens / 1,000,000 x input price + output_tokens / 1,000,000 x output price
```

Example with `gemini-3.5-flash-lite` ($0.30 input and $2.50 output per 1M tokens), using 1,200 input tokens and 300 output tokens:

```
1,200 / 1,000,000 x 0.30 = 0.00036
  300 / 1,000,000 x 2.50 = 0.00075
total                    = $0.00111
```

Notes:

- On the free tier you pay nothing. The number shows what the same usage would cost on a paid plan.
- Prices can change, so check the official Gemini pricing page.
- The whole history is sent with every message, so long chats cost more.

## AI assistance

I used Claude as a learning assistant: explaining ideas, reviewing code, correcting my English, and suggesting some code. I wrote most of the code myself and tested it.
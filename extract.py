from google import genai
from google.genai import types
from dotenv import load_dotenv
import json
import csv

load_dotenv()
client = genai.Client()

# promant : https://usepromptup.com
RULES = ('Extract every person from the text the user gives you.\n'
         'Rules:\n'
         '- Return ONLY a JSON list, with one object per person.\n'
         '- Each object has exactly these keys, in lowercase: name, company, email.\n'
         '- Use only information written about that same person. '
         'Never take an email or company from another person.\n'
         '- If a value is not clearly stated, use null. Do not guess.\n'
         '- No explanation, only JSON.')


def read_text_file(path):

    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def extract_people(text):

    response = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=text,
        config=types.GenerateContentConfig(
            temperature=0,
            system_instruction=RULES,
            response_mime_type='application/json'
        )
    )
    return json.loads(response.text)


def save_csv(people, path='info.csv'):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'company', 'email'])
        writer.writeheader()
        writer.writerows(people)


people = extract_people(read_text_file('s.txt'))
save_csv(people)

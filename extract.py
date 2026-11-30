from google import genai
from google.genai import types
from dotenv import load_dotenv
import json 
import csv

load_dotenv()
clint = genai.Client()
def file(file):

    with open(file,'r',encoding='utf-8') as f : 
        return f.read()

def extract(read):

    # promant : https://usepromptup.com
    RULES = ('Extract every person from the text the user gives you.\n'
         'Rules:\n'
         '- Return ONLY a JSON list, with one object per person.\n'
         '- Each object has exactly these keys, in lowercase: name, company, email.\n'
         '- Use only information written about that same person. '
         'Never take an email or company from another person.\n'
         '- If a value is not clearly stated, use null. Do not guess.\n'
         '- No explanation, only JSON.')

    
    respone = clint.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=read,
        config=types.GenerateContentConfig(
            temperature=0,
            system_instruction=RULES,
            response_mime_type='application/json'
        )
    )
    return json.loads(respone.text)
extract(file('s.txt'))

def save_csv(people, file='info.csv'):
    with open(file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'company', 'email'])
        writer.writeheader()
        writer.writerows(people)


people = extract(file('s.txt'))
save_csv(people)

    

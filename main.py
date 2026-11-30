from dotenv import load_dotenv
from google import genai
from google.genai import types
import os
from cost import count_tokens

load_dotenv()
clint = genai.Client()
# for cartin from the if API work!
# key = os.getenv('GEMINI_API_KEY')
# if key:
#     print(key[:3])
# else:
#     print('your API WON\'t work')



def get_tokens(respones):
    u = respones.usage_metadata
    token_in = u.prompt_token_count or 0
    token_out = (u.candidates_token_count or 0) +(u.thoughts_token_count or 0)
    return token_in,token_out

def ask_model(history):

    respones=clint.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=history,
        config=types.GenerateContentConfig(
            temperature=0,
            system_instruction='your wife\'s sultan be obey for him ',
            max_output_tokens=100

        )
        
    )
    history.append(respones.candidates[0].content)
    
    t_in,t_out = get_tokens(respones)
    return respones.text,t_in,t_out

def control():
    history=[]
    total_in=0
    total_out=0
    while True:

        text = input('you: ').strip()
        if text=='/quit':
            break

        if text=='':#'for avoid mistkes the empaty latter'
            continue

        if text=='/reset':#'for reset the conirciton'
            history.clear()
            continue

        if text=='/cost':
            print(f'total_in: {total_in} and total_out: {total_out} | cost:  ${count_tokens(total_in,total_out)}')
            continue
     
        history.append(types.Content(role='user',parts=[types.Part(text=text)]))
        reply,t_in,t_out = ask_model(history)
        total_in+=t_in
        total_out+=t_out
        print(reply)
        

control()
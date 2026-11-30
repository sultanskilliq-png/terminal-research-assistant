from dotenv import load_dotenv
from google import genai
from google.genai import types
import os
from cost import request_cost
from db import save_notes,list_notes


load_dotenv()
clint = genai.Client()

# for cartin from the if API work!
# key = os.getenv('GEMINI_API_KEY')
# if key:
#     print(key[:3])
# else:
#     print('your API WON\'t work')

parameters = types.Schema(
    type=types.Type.OBJECT,
    properties={
        'topic': types.Schema(type=types.Type.STRING),
        'content': types.Schema(type=types.Type.STRING)

    },
    required=['topic','content']
)



list_parameters = types.Schema(
    type=types.Type.OBJECT,
    properties={
        'topic': types.Schema(type=types.Type.STRING)
    }
)

save_declaration = types.FunctionDeclaration(
    name='save_notes',
    description='save save note for topic and its contant',
    parameters= parameters
)

list_declaration = types.FunctionDeclaration(
    name='list_notes',
    description='if the uer only return a topic return the topic otherwhaise return all ',
    parameters=list_parameters

)

tool = types.Tool(function_declarations=[save_declaration,list_declaration])




def get_tokens(respones):
    u = respones.usage_metadata
    token_in = u.prompt_token_count or 0
    token_out = (u.candidates_token_count or 0) +(u.thoughts_token_count or 0)
    return token_in,token_out

def function_call(history):

    respones = clint.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=history,
                config=types.GenerateContentConfig(
            temperature=0,
            system_instruction='You are a research assistant. Call save_notes only when the user explicitly asks you to save or remember something.',
            tools=[tool]
        )
    )
    history.append(respones.candidates[0].content)
    ava = {
        'save_notes':save_notes,
        'list_notes':list_notes
    }
    parts = []
    for fc in respones.function_calls or []:
        try:
            
            if fc.name=='save_notes':
                if input('y or n ? ').lower()=='y':
                    result = ava[fc.name](**fc.args)
                else:
                    result = 'canceld by user'
            elif fc.name=='list_notes':
                rows = ava[fc.name](**fc.args)
                result = [dict(row)for row in rows ]
            else:# for we add some fubnction!
                result = ava[fc.name](**fc.args)
        except Exception as e:
            result = f'Error: {e}'
        
        parts.append(types.Part.from_function_response(
            name=fc.name,
            response={'result':result}
        ))
    if parts:
        history.append(types.Content(role='user',parts=parts))
    return respones




def ask_model(history):

    final=clint.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=history,
        config=types.GenerateContentConfig(
        
            temperature=0,
            system_instruction='be frindly model with clint ',
            max_output_tokens=1000

        )
        
    )
    history.append(final.candidates[0].content)
    
    t_in,t_out = get_tokens(final)
    return final.text,t_in,t_out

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
            print(f'total_in: {total_in} and total_out: {total_out} | cost:  ${request_cost(total_in,total_out):.6f}')
            continue
     
        history.append(types.Content(role='user',parts=[types.Part(text=text)]))
        respones = function_call(history)
        t_in,t_out = get_tokens(respones)
        total_in+=t_in
        total_out+=t_out

        if respones.function_calls:
            reply,t_in,t_out = ask_model(history)
            total_in+=t_in
            total_out+=t_out
            print(reply)
        else:
            print(respones.text)
        
if __name__=='__main__':
    control()
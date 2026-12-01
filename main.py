from dotenv import load_dotenv
from google import genai
from google.genai import types
import os
from cost import request_cost
from db import save_notes, list_notes


load_dotenv()
client = genai.Client()

# for cartin from the if API work!
# key = os.getenv('GEMINI_API_KEY')
# if key:
#     print(key[:3])
# else:
#     print('your API WON\'t work')

save_parameters = types.Schema(
    type=types.Type.OBJECT,
    properties={
        'topic': types.Schema(type=types.Type.STRING),
        'content': types.Schema(type=types.Type.STRING)

    },
    required=['topic', 'content']
)


list_parameters = types.Schema(
    type=types.Type.OBJECT,
    properties={
        'topic': types.Schema(type=types.Type.STRING)
    }
)

save_declaration = types.FunctionDeclaration(
    name='save_notes',
    description='Save a note with a topic and its content',
    parameters=save_parameters
)

list_declaration = types.FunctionDeclaration(
    name='list_notes',
    description='List saved notes. If the user names a topic, return only that topic. Otherwise return all notes.',
    parameters=list_parameters
)

tool = types.Tool(function_declarations=[save_declaration, list_declaration])


def get_tokens(response):
    u = response.usage_metadata
    token_in = u.prompt_token_count or 0
    token_out = (u.candidates_token_count or 0) + (u.thoughts_token_count or 0)
    return token_in, token_out


def ask_with_tools(history):

    response = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=history,
        config=types.GenerateContentConfig(
            temperature=0,
            system_instruction='You are a research assistant. Call save_notes only when the user explicitly asks you to save or remember something.',
            tools=[tool]
        )
    )
    history.append(response.candidates[0].content)
    available_functions = {
        'save_notes': save_notes,
        'list_notes': list_notes
    }
    parts = []
    for fc in response.function_calls or []:
        try:

            if fc.name == 'save_notes':
                if input('y or n ? ').lower() == 'y':
                    result = available_functions[fc.name](**fc.args)
                else:
                    result = 'canceled by user'
            elif fc.name == 'list_notes':
                rows = available_functions[fc.name](**fc.args)
                result = [dict(row) for row in rows]
            else:  # for we add some function!
                result = available_functions[fc.name](**fc.args)
        except Exception as e:
            result = f'Error: {e}'

        parts.append(types.Part.from_function_response(
            name=fc.name,
            response={'result': result}
        ))
    if parts:
        history.append(types.Content(role='user', parts=parts))
    return response


def write_final_answer(history):

    final = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=history,
        config=types.GenerateContentConfig(

            temperature=0,
            system_instruction='Be a friendly assistant.',
            max_output_tokens=1000

        )

    )
    history.append(final.candidates[0].content)

    t_in, t_out = get_tokens(final)
    return final.text, t_in, t_out


def chat_loop():
    history = []
    total_in = 0
    total_out = 0
    while True:

        text = input('you: ').strip()
        if text == '/quit':
            break

        if text == '':  # 'for avoid mistkes the empaty latter'
            continue

        if text == '/reset':  # 'for reset the conirciton'
            history.clear()
            continue

        if text == '/cost':
            print(f'total_in: {total_in} and total_out: {total_out} | cost:  ${request_cost(total_in, total_out):.6f}')
            continue

        history.append(types.Content(role='user', parts=[types.Part(text=text)]))
        response = ask_with_tools(history)
        t_in, t_out = get_tokens(response)
        total_in += t_in
        total_out += t_out

        if response.function_calls:
            reply, t_in, t_out = write_final_answer(history)
            total_in += t_in
            total_out += t_out
            print(reply)
        else:
            print(response.text)


if __name__ == '__main__':
    chat_loop()
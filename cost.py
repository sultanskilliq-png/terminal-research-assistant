def request_cost(t_in,t_out):
    if t_in <0 or t_out<0:
        raise ValueError('input must be 0 or more ')
    #'I dabanding here on price of model 'gemini-3.5-flash-lite''
    return t_in/1000000*0.30 + t_out/1000000*2.5




from colorama import Fore ,Style


def color_text( value:str,color:Fore = Fore.LIGHTBLUE_EX)->str:
    return f"{color}  {value} {Style.RESET_ALL}"




def print_result(message,value)-> None:
    message = color_text(message, Fore.LIGHTMAGENTA_EX)
    value = color_text(value, Fore.LIGHTBLUE_EX)

    print(f"{message} :\n"
          f"    └──-> {value}")

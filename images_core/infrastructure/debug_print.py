from colorama import Fore ,Style


def color_text( value:str,color:Fore = Fore.LIGHTBLUE_EX)->str:
    return f"{color}  {value} {Style.RESET_ALL}"




def print_result(message,value,)-> None:
    message = color_text(message, Fore.LIGHTMAGENTA_EX)
    value = color_text(value, Fore.LIGHTBLUE_EX)

    print(f"{message} :\n"
          f"    └──-> {value}")
def print_result_erreur(message,value)-> None:
    message = color_text(message, Fore.LIGHTMAGENTA_EX)
    value = color_text(value, Fore.LIGHTRED_EX)

    print(f"{message} :\n"
          f"    └──-> {value}")

def format_error(step: str, label: str,) -> str:
    error = format_info_error("ERROR")
    step_f = format_info_error(step)
    label = f"{ Fore.LIGHTWHITE_EX }{ label }{Style.RESET_ALL}"
    return f" {step_f} {label}"

    return f"{error} {step_f} {label}"

def format_info_error(text: str) -> str:
    value = f"{Fore.LIGHTMAGENTA_EX}{text}{Style.RESET_ALL}"
    return f"{Fore.RED}[{Style.RESET_ALL}{value}{Fore.RED}]{Style.RESET_ALL}"
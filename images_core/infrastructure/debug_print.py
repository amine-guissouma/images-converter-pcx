from colorama import Fore ,Style


def color_text( value:str,color:Fore = Fore.LIGHTBLUE_EX)->str:
    return f"{color}{value}{Style.RESET_ALL}"

def color_text_error( value:str,color:Fore = Fore.RED)->str:
    return f"{color}{value}{Style.RESET_ALL}"

def print_section(txt):
    print("")
    print(color_text(f'{"-" * 70}', Fore.LIGHTGREEN_EX))
    print(color_text(f"{" " * 15}{txt.upper()}", Fore.LIGHTWHITE_EX))
    print(color_text(f'{"-" * 70}', Fore.LIGHTGREEN_EX))

def print_result(message,value,message_info_color:Fore = Fore.LIGHTMAGENTA_EX)-> None:
    message = color_text(message, message_info_color)
    value = color_text(value, Fore.LIGHTBLUE_EX)

    print(f"[ {message} ] :\n"
          f"    └──-> {value}")

def print_result_ok(message, value,submessage:str="" ) -> None:
    print(format_print_result(color_info_message =Fore.LIGHTGREEN_EX,
                              color_value=Fore.BLUE,
                              info="OK",
                              message=message,
                              submessage=submessage,
                              value=value))




def print_result_erreur(message:str, value:str, submessage:str="")-> None:
    print(format_print_result(color_info_message =Fore.LIGHTRED_EX,
                              color_value=Fore.MAGENTA,
                              info="ERROR",
                              message=message,
                              submessage=submessage,
                              value=value))





def format_print_result(color_info_message: str,color_value:str, info: str, message: str, submessage: str, value: str) -> str:

    value = color_text(value, color_value)
    message = color_text(message, color_info_message)
    info  = color_text(info, color_info_message)

    if submessage != "":
        submessage = f"{color_text(submessage, color_info_message)}"
        formatedstring = (
            f"[ {info} | {message} → {submessage} ]\n"
            f"    └──-> {value}")
    else:
        formatedstring = (
            f"[ {info} | {message} ]\n"
            f"    └──-> {value}")
    return formatedstring


def format_error(step: str, label: str,) -> str:
    error = format_info_error("ERROR")
    step_f = format_info_error(step)
    label = f"{ Fore.LIGHTWHITE_EX }{ label }{Style.RESET_ALL}"
    return f" {step_f} {label}"


def format_info_error(text: str) -> str:
    value = f"{Fore.LIGHTMAGENTA_EX}{text}{Style.RESET_ALL}"
    return f"{Fore.RED}[{Style.RESET_ALL}{value}{Fore.RED}]{Style.RESET_ALL}"
import importlib
import pkgutil

def auto_register(package_name: str):
    package = importlib.import_module(package_name)

    if not hasattr(package, "__path__"):
        return

    for _, module_name, is_pkg in pkgutil.walk_packages(package.__path__, package.__name__ + "."):

        #  ignore unwanted namespaces
        if ".tests" in module_name:
            continue

        importlib.import_module(module_name)
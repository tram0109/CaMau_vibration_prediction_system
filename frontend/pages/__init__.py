from importlib import import_module
import pkgutil

for loader, module_name, is_pkg in pkgutil.walk_packages(__path__, __name__ + "."):
    import_module(module_name)
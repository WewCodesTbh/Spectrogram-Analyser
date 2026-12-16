try:
    import importlib
except ModuleNotFoundError:
    print("importlib package missing")
    input("press enter to exit")
    quit()
try:
    import subprocess
except ModuleNotFoundError:
    print("subprocess package missing")
    input("press enter to exit")
    quit()
try:
    import sys
except ModuleNotFoundError:
    print("sys package missing")
    input("press enter to exit")
    quit()

imported_modules = dict()

def import_list(modules):
    '''Imports a list of tuples (module name, aliais) and returns all modules
that fail to import, if you don't wish to use an aliais simply include the
module name.

Returns True if all modules import without issue, false otherwise'''
    failed_imports = []
    failed_import_names = []
    for i in modules:
        try:
            module, name = [i[0], i[1]]
        except IndexError: #if no alias is specified
            module = i
            name = module
        try:
            globals()[name] = importlib.import_module(module)
            imported_modules[name] = module
        except ModuleNotFoundError:
            failed_imports.append(i)
            failed_import_names.append(module)
    if failed_imports:
        print(f"The following modules failed to import {failed_import_names}")
        return False, failed_imports
    return True, failed_imports #flag to determine if all modules succesfully imported

def import_and_install(modules, install = None):
    '''Runs import_list and automatically installs missing modules
       if the install name is different to the module name (e.g. Pillow and PIL)
       then you can add the install name as a third component in the tuple
       Install being None prompts the user to chose to install, False doesn't install, True force installs'''
    _, failed_imports = import_list(modules)
    if failed_imports:
        try:
            if install is None:
                install = {"y" : True, "n" : False}[input("Would you like to install the missing modules? (y/n)").lower()[0]]
        except (IndexError, KeyError):
            return False, [], "invalid selection"
        if not install:
            return False, [], "no selected"
        failed_installs = []
        for i in failed_imports:
            if type(i) == str:
                module, name, install_name = [i]*3
            else:
                try:
                    module, name, install_name = i
                except ValueError:
                    try:
                        module, name, install_name = [i[0], i[1], i[0]]
                    except IndexError:
                        try:
                            module, name, install_name = [i[0]]*3
                        except:
                            failed_installs.append(install_name)
            res = subprocess.run([sys.executable, "-m", "pip", "install", install_name])
            if res.returncode:
                failed_installs.append(install_name)
        if failed_installs:
            print(f"Failed to install {failed_installs}")
            return False, failed_installs, "failed installs"
        else:
            print("Installed all packages successfully, reattempting to import")
            _, failed_imports = import_list(modules)
            if not failed_imports:
                return True, [], "installed"
            if failed_imports:
                print(f"Unable to import {failed_imports}")
                try:
                    retry = {"y" : True, "n" : False}[input("Retry? (y/n)").lower()[0]]
                except (IndexError, KeyError):
                    return False, failed_imports, "failed installs, invalid retry selection"
                if not retry:
                    return False, failed_imports, "failed installs"
                import_and_install(failed_imports, True)
     
    return True, [], "loaded"


if __name__ == "__main__":
    import_and_install(["smartimport"])
        
                
        
    

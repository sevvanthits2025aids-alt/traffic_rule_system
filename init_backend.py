import os, pathlib
p = pathlib.Path(r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend")
[d.mkdir(exist_ok=True) for d in [p, p/"models", p/"utils", p/"routes", p/"middleware"]]
exec(open(r"C:\Users\Sevvanthi\Desktop\RS_FOLDER\quick_build.py").read())

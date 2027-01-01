import json
src=open("check.py").read()
md=lambda s:{"cell_type":"markdown","metadata":{},"source":s.splitlines(True)}
co=lambda s:{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s.splitlines(True)}
nb={"nbformat":4,"nbformat_minor":0,"metadata":{"accelerator":"GPU","colab":{"provenance":[],"gpuType":"L4","machine_shape":"hm"},
"kernelspec":{"name":"python3","display_name":"Python 3"},"language_info":{"name":"python"}},"cells":[
md("# GTA Kerala: Colab check\nPress **Runtime > Run all**. Google asks once to connect your Drive, where the result is saved. When it says FINISHED, tell Claude. The last cell then switches the machine off so it stops using units."),
co("from google.colab import drive\ndrive.mount('/content/drive')"),
co(src),
co("# Save everything to Drive, then switch the machine off.\ndrive.flush_and_unmount()\nfrom google.colab import runtime\nruntime.unassign()")]}
json.dump(nb,open("GTA-Kerala-Colab-check.ipynb","w"),indent=1)

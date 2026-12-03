from casecommit import __version__
from casecommit.demo import run_demo

assert __version__ == "0.1.0rc2"
result = run_demo()
assert result["metrics"]["resolution_rate"] == 1.0
print("installed-wheel smoke passed")

"""benchmarks/reproduce_all.py — M9.1 regenerate all tests + benchmarks with logs.
Run: python3 benchmarks/reproduce_all.py   (writes results/reproduction/*.log)
Preserves all existing tests and benchmark scripts; does not modify them.
"""
import sys, pathlib, subprocess, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT/"results/reproduction"; OUT.mkdir(parents=True, exist_ok=True)
TESTS = ["tests/verify_core.py","tests/verify_membrane_base.py","tests/verify_viscoelastic.py",
         "tests/verify_compaction.py","tests/verify_layered.py"]
BENCH = ["benchmarks/elastic_two_layer.py","benchmarks/visco_relaxation.py",
         "benchmarks/history_dependence.py","benchmarks/layered_history.py"]
SLOW  = ["benchmarks/convergence_study.py","benchmarks/selective_layer_sensitivity.py"]
def run(rel):
    t0=time.time()
    r=subprocess.run([sys.executable,str(ROOT/rel)],capture_output=True,text=True,cwd=str(ROOT))
    log=OUT/(pathlib.Path(rel).stem+".log")
    log.write_text(r.stdout+("\nSTDERR:\n"+r.stderr if r.stderr else ""))
    ok=r.returncode==0
    print(f"{'OK ' if ok else 'FAIL'} {rel:45s} {time.time()-t0:6.1f}s -> {log.relative_to(ROOT)}")
    return ok
if __name__=="__main__":
    allok=True
    print("== TEST SUITES ==");  allok &= all([run(t) for t in TESTS])
    print("== BENCHMARKS ==");   allok &= all([run(b) for b in BENCH])
    if "--slow" in sys.argv:
        print("== SLOW STUDIES =="); allok &= all([run(s) for s in SLOW])
    else:
        print("(skip slow studies; add --slow to run convergence_study + selective_layer_sensitivity)")
    print("ALL PASS" if allok else "SOME FAILED — inspect logs")
    sys.exit(0 if allok else 1)

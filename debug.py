import traceback
import sys
try:
    import pgm_engine.bayesian_model
    print("SUCCESS")
except BaseException as e:
    traceback.print_exc()

import warnings
import pandas as pd
from pgmpy.estimators import MaximumLikelihoodEstimator, BayesianEstimator
from pgmpy.inference import VariableElimination
import os

try:
    from pgmpy.models import DiscreteBayesianNetwork
    BayesianNetwork = DiscreteBayesianNetwork
except ImportError:
    from pgmpy.models import BayesianNetwork
    DiscreteBayesianNetwork = BayesianNetwork


def build_job_fit_network():
    # 1. Define the network structure (Nodes and Edges)
    try:
        model = DiscreteBayesianNetwork([
            ('Education', 'JobFit'),
            ('Experience', 'JobFit'),
            ('SkillsMatch', 'JobFit'),
            ('DomainMatch', 'JobFit')
        ])
    except Exception:
        model = BayesianNetwork([
            ('Education', 'JobFit'),
            ('Experience', 'JobFit'),
            ('SkillsMatch', 'JobFit'),
            ('DomainMatch', 'JobFit')
        ])

    # 2. Learn CPTs from the Dataset (Parameter Learning)
    dataset_path = os.path.join(os.path.dirname(__file__), '..', 'real_dataset.csv')
    if os.path.exists(dataset_path):
        data = pd.read_csv(dataset_path)
        model.fit(data, estimator=BayesianEstimator, prior_type="BDeu", equivalent_sample_size=10)
        model.check_model()
    else:
        print(f"WARNING: Dataset not found at {dataset_path}. Model uninitialized.")
    
    return model

# Global model instance
model = build_job_fit_network()
inference = VariableElimination(model)

def predict_job_fit(evidence: dict) -> dict:
    valid_evidence = {k: v for k, v in evidence.items() if k in model.nodes()}
    
    if not valid_evidence:
        q = inference.query(variables=['JobFit'])
    else:
        try:
            q = inference.query(variables=['JobFit'], evidence=valid_evidence)
            predictions = {
                state: float(q.values[i]) for i, state in enumerate(q.state_names['JobFit'])
            }
            return predictions
        except Exception as e:
            print("Inference error:", e)
            return {"Low": 0.33, "Medium": 0.33, "High": 0.33}

try:
    from pgmpy.models import DiscreteBayesianNetwork as BayesianNetwork
except ImportError:
    from pgmpy.models import BayesianNetwork

from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

class CoverLetterDecisionNetwork:
    """
    A Probabilistic Graphical Model (Simple Bayesian Decision approximation)
    to determine the rhetorical structure and tone of a cover letter
    given the MatchScore Evidence.
    """
    def __init__(self):
        self.model = self._build_model()
        self.inference = VariableElimination(self.model)

    def _build_model(self):
        # Nodes: MatchScore (Evidence) -> Tone (Decision) -> Structure (Output Strategy)
        model = BayesianNetwork([
            ('MatchScore', 'Tone'),
            ('MatchScore', 'Structure'),
            ('Tone', 'Structure')
        ])

        # MatchScore States: High, Medium, Low
        cpd_match = TabularCPD(variable='MatchScore', variable_card=3, 
                               values=[[0.33], [0.33], [0.34]],
                               state_names={'MatchScore': ['High', 'Medium', 'Low']})

        # Tone States: Confident, Enthusiastic, Humble
        # If MatchScore is High -> High probability of Confident
        # If MatchScore is Medium -> High probability of Enthusiastic
        # If MatchScore is Low -> High probability of Humble
        cpd_tone = TabularCPD(variable='Tone', variable_card=3,
                              values=[
                                  # High Match
                                  [0.7, 0.2, 0.1], # Confident
                                  [0.2, 0.6, 0.3], # Enthusiastic
                                  [0.1, 0.2, 0.6], # Humble
                              ],
                              evidence=['MatchScore'],
                              evidence_card=[3],
                              state_names={'Tone': ['Confident', 'Enthusiastic', 'Humble'],
                                           'MatchScore': ['High', 'Medium', 'Low']})

        # Structure States: AggressivePitch, BalancedPitch, LearningFocused
        # This depends on both MatchScore and Tone.
        # To simplify, we provide a deterministic-like dense matrix.
        cpd_structure = TabularCPD(variable='Structure', variable_card=3,
                                   values=[
                                       # High-Conf, High-Enth, High-Hum, Med-Conf, Med-Enth, Med-Hum, Low-Conf, Low-Enth, Low-Hum
                                       [0.8, 0.6, 0.3, 0.6, 0.4, 0.1, 0.2, 0.1, 0.05], # AggressivePitch
                                       [0.1, 0.3, 0.5, 0.3, 0.5, 0.4, 0.3, 0.4, 0.25], # BalancedPitch
                                       [0.1, 0.1, 0.2, 0.1, 0.1, 0.5, 0.5, 0.5, 0.70], # LearningFocused
                                   ],
                                   evidence=['MatchScore', 'Tone'],
                                   evidence_card=[3, 3],
                                   state_names={'Structure': ['AggressivePitch', 'BalancedPitch', 'LearningFocused'],
                                                'MatchScore': ['High', 'Medium', 'Low'],
                                                'Tone': ['Confident', 'Enthusiastic', 'Humble']})

        model.add_cpds(cpd_match, cpd_tone, cpd_structure)
        model.check_model()
        return model

    def determine_strategy(self, match_category: str):
        """
        Query the PGM to get probability distribution over the best 'Tone' and 'Structure'
        based on the observed match_category ('High', 'Medium', 'Low').
        """
        try:
            res_tone = self.inference.query(variables=['Tone'], evidence={'MatchScore': match_category})
            res_structure = self.inference.query(variables=['Structure'], evidence={'MatchScore': match_category})
            
            # Extract Max Probable Category
            best_tone = res_tone.state_names['Tone'][res_tone.values.argmax()]
            best_structure = res_structure.state_names['Structure'][res_structure.values.argmax()]
            
            return {
                "Tone": best_tone,
                "Structure": best_structure
            }
        except:
            return {"Tone": "Enthusiastic", "Structure": "BalancedPitch"}

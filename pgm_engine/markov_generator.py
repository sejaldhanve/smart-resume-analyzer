import random
from collections import defaultdict

class MarkovCoverLetterGenerator:
    def __init__(self, n_gram=2):
        self.n_gram = n_gram
        self.transitions = defaultdict(list)
        self.start_states = []
        self._build_model()

    def _build_model(self):
        # A tiny corpus of professional cover letter phrases to seed the Markov Chain transition matrix.
        corpus = [
            "I am incredibly excited to submit my application for the open position.",
            "With my strong background in the field, I am confident I bring immediate value to your team.",
            "Throughout my career, I have consistently demonstrated a passion for solving complex problems.",
            "I thrive in fast-paced environments and love collaborating with cross-functional teams.",
            "Although I am still growing my skills in certain areas, I am a very fast learner.",
            "My experience has prepared me to tackle the technical challenges this role demands.",
            "I am highly motivated to contribute to your company's mission and future success.",
            "I look forward to the opportunity to discuss how my background aligns with your needs.",
            "Thank you for considering my application and reviewing my resume.",
            "I am writing to express my enthusiasm for the opportunity to join your innovative company.",
            "As a dedicated professional, I constantly seek out new technologies to master.",
            "I welcome the chance to bring my unique perspective and drive to this role."
        ]
        
        for sentence in corpus:
            tokens = sentence.split()
            if len(tokens) < self.n_gram:
                continue
                
            # Create states
            for i in range(len(tokens) - self.n_gram):
                state = tuple(tokens[i:i + self.n_gram])
                next_word = tokens[i + self.n_gram]
                self.transitions[state].append(next_word)
                
                if i == 0:
                    self.start_states.append(state)

    def generate(self, max_length=50):
        if not self.start_states:
            return "Error initializing Markov Model."

        current_state = random.choice(self.start_states)
        output = list(current_state)

        for _ in range(max_length - self.n_gram):
            if current_state in self.transitions:
                next_word = random.choice(self.transitions[current_state])
                output.append(next_word)
                # Slide the state window
                current_state = tuple(output[-self.n_gram:])
            else:
                break # Reached a terminal state with no transitions

        return " ".join(output)

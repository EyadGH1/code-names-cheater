import numpy as np
import json

class SolverEngine:
    def __init__(self, json_path):
        with open(json_path, 'r') as f:
            raw_data = json.load(f)
        self.database = self._generate_rotations(raw_data)
        self.reset()

    def _generate_rotations(self, data):
        all_variants = []
        for card in data:
            matrix = np.array(card)
            for k in range(4):
                rotated = np.rot90(matrix, k)
                all_variants.append(rotated)
        return np.unique(np.array(all_variants), axis=0)

    def reset(self):
        self.current_state = np.full((5, 5), -1)
        self.matching_boards = self.database.copy()

    def update_square(self, r, c, val):
        self.current_state[r, c] = val
        mask = [board[r, c] == val for board in self.matching_boards]
        self.matching_boards = self.matching_boards[mask]

    def get_probabilities(self):
        num_matches = len(self.matching_boards)
        if num_matches == 0:
            return None, 0
        
        probs = np.zeros((5, 5, 5)) 
        for t in range(1, 5):
            probs[:, :, t] = np.sum(self.matching_boards == t, axis=0) / num_matches
        return probs, num_matches
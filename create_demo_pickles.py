import pickle

class DemoScaler:
    def transform(self, X):
        # Convert all values to floats and return a list of rows
        return [[float(v) for v in row] for row in X]

class DemoModel:
    def predict_proba(self, X):
        probs = []
        for row in X:
            bmi = float(row[6])
            chol = float(row[4])
            bp = float(row[3])
            score = 0.5 * (bmi / 40.0) + 0.3 * (chol / 400.0) + 0.2 * (bp / 200.0)
            score = max(0.0, min(1.0, score))
            probs.append([1.0 - score, score])
        return probs

if __name__ == '__main__':
    scaler = DemoScaler()
    model = DemoModel()
    with open('scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    with open('health_risk_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    print('Demo pickles created: scaler.pkl, health_risk_model.pkl')

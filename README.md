# Fraud Detection II

Inspect fraud indicators with the AdvancedApp interface and its companion backend.

See the [implementation guide](ADVANCED_IMPLEMENTATION_GUIDE.md), [Python backend](advanced_fraud_backend.py) and [React interface](AdvancedApp.jsx).

[Hosted project](https://fraude2-detection.vercel.app/)

## Local demo

Use a fresh Python environment and synthetic transactions.

```sh
python -m pip install -r requirements.txt
python advanced_fraud_backend.py
```

Check [API health](http://localhost:5001/health). In another terminal run `python -m http.server 8080 --bind 127.0.0.1` from the repository root. Visit http://localhost:8080. Both the standalone HTML page and the JSX example use port 5001 for the API. The model is simulated.

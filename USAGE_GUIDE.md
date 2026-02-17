Usage Guide

Quick Start

Installation

Clone repository:
git clone <repository-url>
cd causal-discovery-platform

Install dependencies:
pip install -r requirements.txt

Configure environment:
cp .env.example .env
(Edit .env with your settings)

Start Services

Using Docker (recommended):
docker-compose up -d

Or run locally:
python src/api/server.py

Get API Key

Contact administrator or generate:
python -c "import secrets; print(f'sk-{secrets.token_urlsafe(32)}')"

API Examples

Discover Causal Structure

import requests

url = "http://localhost:8000/api/v1/discover"
headers = {"X-API-Key": "sk-your-api-key"}

data = {
    "data": [
        [1.0, 2.1, 3.2],
        [1.5, 2.8, 4.1],
        [0.8, 1.9, 2.7],
    ],
    "algorithm": "pc",
    "alpha": 0.05,
    "variable_names": ["X1", "X2", "X3"]
}

response = requests.post(url, json=data, headers=headers)
result = response.json()

print(f"Discovered {result['n_edges']} edges")
print(f"Execution time: {result['execution_time']:.2f}s")
print(f"Graph:\n{result['graph']}")

Evaluate Results

url = "http://localhost:8000/api/v1/evaluate"
headers = {"X-API-Key": "sk-your-api-key"}

data = {
    "predicted_graph": [[0, 1, 0], [0, 0, 1], [0, 0, 0]],
    "true_graph": [[0, 1, 0], [0, 0, 1], [0, 0, 0]]
}

response = requests.post(url, json=data, headers=headers)
metrics = response.json()

print(f"SHD: {metrics['metrics']['shd']}")
print(f"F1 Score: {metrics['metrics']['f1_score']:.3f}")
print(f"Recommendation: {metrics['recommendation']}")

Algorithm Selection

PC Algorithm (Constraint-Based)

Best for small to medium datasets (under 50 variables), when you want interpretable independence tests, and linear or near-linear relationships.

Parameters:
alpha: Significance level (default 0.05). Lower values give fewer edges (more conservative), higher values give more edges (more liberal).

Example:
{
    "algorithm": "pc",
    "alpha": 0.05
}

GES Algorithm (Score-Based)

Best for medium to large datasets, when you want optimal scoring, and complex relationships.

Parameters:
score_func: Scoring function. Options are local_score_BIC (Bayesian Information Criterion) or local_score_BDeu (Bayesian Dirichlet equivalent uniform).

Example:
{
    "algorithm": "ges",
    "score_func": "local_score_BIC"
}

Real-World Datasets

Biology: Sachs Dataset

import pandas as pd

data = pd.read_csv("data/sachs.csv")

response = requests.post(
    "http://localhost:8000/api/v1/discover",
    json={
        "data": data.values.tolist(),
        "algorithm": "pc",
        "variable_names": data.columns.tolist()
    },
    headers=headers
)

Neuroscience: fMRI Data

data = pd.read_csv("data/fmri_sim.csv")

response = requests.post(
    "http://localhost:8000/api/v1/discover",
    json={
        "data": data.values.tolist(),
        "algorithm": "ges"
    },
    headers=headers
)

Best Practices

Data Preparation

import numpy as np
from sklearn.preprocessing import StandardScaler

data = data.dropna()

scaler = StandardScaler()
data_scaled = scaler.fit_transform(data)

Q1 = np.percentile(data_scaled, 25, axis=0)
Q3 = np.percentile(data_scaled, 75, axis=0)
IQR = Q3 - Q1

Parameter Tuning

alphas = [0.01, 0.05, 0.1]
results = []

for alpha in alphas:
    response = requests.post(url, json={
        "data": data.tolist(),
        "algorithm": "pc",
        "alpha": alpha
    }, headers=headers)
    results.append(response.json())

for i, result in enumerate(results):
    print(f"Alpha {alphas[i]}: {result['n_edges']} edges")

Evaluation with Interventional Data

eval_data = {
    "predicted_graph": predicted_graph,
    "true_graph": true_graph,
    "intervention_data": intervention_samples,
    "intervention_targets": [0, 2]
}

response = requests.post(
    "http://localhost:8000/api/v1/evaluate",
    json=eval_data,
    headers=headers
)

Error Handling

try:
    response = requests.post(url, json=data, headers=headers)
    response.raise_for_status()
    result = response.json()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        print("Invalid API key")
    elif e.response.status_code == 429:
        print("Rate limit exceeded")
    elif e.response.status_code == 400:
        print(f"Invalid input: {e.response.json()['detail']}")
    else:
        print(f"Error: {e}")

Performance Tips

Batch Processing

datasets = [data1, data2, data3]

for i, data in enumerate(datasets):
    response = requests.post(url, json={
        "data": data.tolist(),
        "algorithm": "pc"
    }, headers=headers)
    with open(f"result_{i}.json", "w") as f:
        json.dump(response.json(), f)

Async Processing

import asyncio
import aiohttp

async def discover_async(session, data):
    async with session.post(url, json=data, headers=headers) as response:
        return await response.json()

async def main():
    async with aiohttp.ClientSession() as session:
        tasks = [discover_async(session, d) for d in datasets]
        results = await asyncio.gather(*tasks)
    return results

results = asyncio.run(main())

Monitoring

Check System Health

curl http://localhost:8000/health
curl http://localhost:8000/metrics
docker-compose logs -f api

Performance Metrics

import time

start = time.time()
response = requests.post(url, json=data, headers=headers)
duration = time.time() - start

print(f"Request took {duration:.2f}s")
print(f"Algorithm took {response.json()['execution_time']:.2f}s")

Troubleshooting

Common Issues

"Too many variables" error: Reduce dataset size or increase MAX_VARIABLES in .env

"Rate limit exceeded": Wait before retrying or request higher rate limit

Slow performance: Use smaller alpha for PC, try GES instead of PC, reduce sample size

Poor results: Check data quality, try different algorithms, tune parameters, ensure sufficient samples

Support

Documentation: See README.md
Issues: GitHub Issues
Email: support@example.com

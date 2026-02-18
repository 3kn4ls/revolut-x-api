# Revolut X API Service

## ⚡ Quick Start (Interactive)

We provide an interactive setup script to help you configure your environment and deploy quickly.

```bash
# Run the setup assistant
python3 setup.py
```

## 🔄 Quick Deploy (Code Changes)

When you make changes to the code and want to redeploy immediately:

```bash
# Builds image, imports to k3s, and restarts pods
./buildAndDeploy.sh
```

---

A robust, Dockerized Python API service built with [FastAPI](https://fastapi.tiangolo.com/) to interact with the Revolut X crypto exchange platform. This service handles authentication, market data retrieval, order management, and balance checking.

## 🚀 Features

- **Secure Authentication**: Implements Revolut's required API Key + Ed25519 signature authentication.
- **Modular Architecture**: Clean separation of concerns with Routers, Models, and Service layers.
- ** comprehensive Endpoints**:
  - `Market Data`: Tickers, Order Books, Trades history.
  - `Orders`: Create, Cancel, and Retrieve orders.
  - `Account`: Check balances and transaction history.
- **Production Ready**:
  - Dockerized with a lightweight image.
  - Kubernetes (k3s) manifests included.
  - Health checks and structured logging.

## 🛠️ Prerequisites

- **Python**: 3.10+
- **Docker**: For containerization.
- **Kubernetes (k3s)**: For the recommended deployment.
- **Revolut X Credentials**: You need an API Key and an Ed25519 private key generated from your Revolut Business account.

## ⚙️ Configuration

The application is configured via environment variables. Copy `.env.example` to `.env` for local development.

| Variable | Description | Default |
|----------|-------------|---------|
| `REVOLUT_X_API_KEY` | Your Revolut X API Key | *Required* |
| `REVOLUT_X_PRIVATE_KEY_PATH` | Path to your Ed25519 private key file | `./private.pem` |
| `REVOLUT_X_BASE_URL` | Revolut API Base URL | `https://app.revolut.com` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |

## 💻 Local Development

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd revolut-x-api
   ```

2. **Set up Python environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -r requirements-dev.txt # For testing
   ```

3. **Configure credentials:**
   - Place your `private.pem` file in the root directory (or update the path in `.env`).
   - Create a `.env` file:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and add your `REVOLUT_X_API_KEY`.

4. **Run the application:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   Access the interactive API docs at `http://localhost:8000/docs`.

5. **Run Tests:**
   ```bash
   pytest -v
   ```

## 🐳 Docker Deployment

You can run the service locally using Docker Compose:

```bash
docker compose up --build -d
```
The API will be available at `http://localhost:8000`.

## ☸️ k3s Deployment Guide

This section explains exactly how to deploy this service on a **k3s** cluster.

### 1. Build the Image
Since k3s often uses the local container runtime (containerd/docker), you can build the image directly on the node to avoid pushing to a registry during development.

```bash
docker build -t revolut-x-api:latest .
```

*Note: If using a multi-node cluster, you must push the image to a registry or use a local registry.*

### 2. Prepare Secrets
Kubernetes requires your sensitive data (API Key and Private Key content) to be base64 encoded.

**Generate Base64 values:**
```bash
# API Key
echo -n "your-real-api-key-here" | base64

# Private Key Content
cat private.pem | base64 -w0
```

**Update `k8s/secret.yaml`:**
Replace the placeholders in `k8s/secret.yaml` with your generated base64 strings.

```yaml
apiVersion: v1
kind: Secret
...
data:
  REVOLUT_X_API_KEY: <YOUR_BASE64_API_KEY>
  private.pem: <YOUR_BASE64_PRIVATE_KEY_CONTENT>
```

### 3. Deploy to k3s
Apply the manifests in the correct order:

```bash
# 1. Create the Namespace
kubectl apply -f k8s/namespace.yaml

# 2. Create ConfigMaps and Secrets
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml

# 3. Deploy the Application
kubectl apply -f k8s/deployment.yaml

# 4. Expose the Service
kubectl apply -f k8s/service.yaml

# 5. Configure Ingress (Optional, for external access)
kubectl apply -f k8s/ingress.yaml
```

### 4. Verification

Check the status of your deployment:

```bash
# Check Pods
kubectl get pods -n revolut-x

# Check Service
kubectl get svc -n revolut-x

# View Logs
kubectl logs -f -l app=revolut-x-api -n revolut-x
```

### 5. Accessing the Service
If you deployed the Ingress, access via the configured host.
For quick testing without Ingress:

```bash
kubectl port-forward -n revolut-x svc/revolut-x-api 8000:8000
```
Then open `http://localhost:8000/docs`.

## 📂 Project Structure

```
.
├── app/
│   ├── models/       # Pydantic models for request/response
│   ├── routers/      # API endpoints (Orders, Market Data, etc.)
│   ├── auth.py       # Request signing & authentication logic
│   ├── client.py     # HTTP Client wrapper
│   ├── config.py     # Settings management
│   └── main.py       # FastAPI application entrypoint
├── k8s/              # Kubernetes manifests
├── tests/            # Pytest suite
├── Dockerfile        # Container definition
└── requirements.txt  # Python dependencies
```

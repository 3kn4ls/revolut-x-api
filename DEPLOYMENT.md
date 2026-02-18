# Deployment Guide - Revolut X API on k3s

## Prerequisites

- A server (or VM) with k3s installed ([k3s.io](https://k3s.io))
- `kubectl` configured to point to your k3s cluster
- Docker (or another OCI-compatible builder) for building the image
- Your Revolut X API key and Ed25519 private key (`private.pem`)

## 1. Install k3s (if not already installed)

```bash
curl -sfL https://get.k3s.io | sh -
```

k3s ships with Traefik as the default Ingress controller and a local container
runtime, so no extra setup is needed.

Verify:

```bash
kubectl get nodes
```

## 2. Build the Docker image

On the machine where k3s runs (so the image is available to the local runtime):

```bash
docker build -t revolut-x-api:latest .
```

If you use a private registry, push the image there and update
`k8s/deployment.yaml` accordingly (change `imagePullPolicy` to `Always` and add
`imagePullSecrets`).

## 3. Create the namespace

```bash
kubectl apply -f k8s/namespace.yaml
```

## 4. Create secrets

Encode your credentials and replace the placeholder values in `k8s/secret.yaml`:

```bash
# Encode your API key
echo -n "your-revolut-x-api-key" | base64

# Encode your private key
cat private.pem | base64 -w0
```

Edit `k8s/secret.yaml` with the encoded values, then apply:

```bash
kubectl apply -f k8s/secret.yaml
```

> **Security note**: Never commit the secret file with real values to version
> control. Consider using a tool like [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)
> or an external secrets operator for production.

## 5. Apply the remaining manifests

```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

## 6. Verify the deployment

```bash
# Check pods are running
kubectl -n revolut-x get pods

# Check the service
kubectl -n revolut-x get svc

# Health check through port-forward
kubectl -n revolut-x port-forward svc/revolut-x-api 8000:80 &
curl http://localhost:8000/health
# Expected: {"status":"ok"}
```

## 7. Configure the Ingress host

Edit `k8s/ingress.yaml` and replace `revolut-x-api.example.com` with your
actual domain. Point your DNS to the k3s node's IP address.

k3s's built-in Traefik will handle TLS termination if you configure a
certificate (e.g. via cert-manager).

## 8. (Optional) TLS with cert-manager

```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/latest/download/cert-manager.yaml
```

Then create a `ClusterIssuer` for Let's Encrypt and add the annotation
`cert-manager.io/cluster-issuer: letsencrypt-prod` to the Ingress.

## Quick reference - all in one command

```bash
kubectl apply -f k8s/
```

## Updating the application

```bash
docker build -t revolut-x-api:latest .
kubectl -n revolut-x rollout restart deployment/revolut-x-api
kubectl -n revolut-x rollout status deployment/revolut-x-api
```

## Local development

```bash
# Copy .env.example to .env and fill in your credentials
cp .env.example .env

# Run with docker-compose
docker compose up --build

# Or run directly
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Running tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

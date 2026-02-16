# My Microservice

A simple Python Flask microservice for learning GitOps with ArgoCD.

## What This Does

- Simple REST API with Flask
- Returns version and hostname information
- Health check endpoint
- Automatically builds Docker images on push
- Updates Helm repository with new image tags

## Endpoints

- `GET /` - Main endpoint (returns app info)
- `GET /health` - Health check
- `GET /version` - Returns current version

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python src/app.py
```

Visit: http://localhost:80

## Docker Build

```bash
docker build -t myapp:latest .
docker run -p 8080:80 myapp:latest
```

Visit: http://localhost:8080

## Setup for GitHub Actions

You need to set these secrets in your GitHub repository:

1. **DOCKER_USERNAME** - Your Docker Hub username
2. **DOCKER_PASSWORD** - Your Docker Hub password/token
3. **HELM_REPO_TOKEN** - GitHub Personal Access Token with repo access

### Creating GitHub Personal Access Token

1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Select scopes: `repo` (full control)
4. Copy the token
5. Add it to this repository as `HELM_REPO_TOKEN` secret

## Deployment Flow

```
1. Push code to main branch
   ↓
2. GitHub Actions builds Docker image
   ↓
3. Image pushed to Docker Hub with commit SHA as tag
   ↓
4. GitHub Actions updates Helm repo (values-dev.yaml)
   ↓
5. ArgoCD detects change in Helm repo
   ↓
6. ArgoCD syncs new version to Kubernetes
```

## Project Structure

```
my-microservice/
├── src/
│   └── app.py              # Flask application
├── .github/
│   └── workflows/
│       └── deploy.yml      # CI/CD pipeline
├── Dockerfile              # Container image definition
├── requirements.txt        # Python dependencies
└── README.md
```

## Configuration

Update `.github/workflows/deploy.yml`:
- Change `DOCKER_USERNAME` to your Docker Hub username
- Update Helm repo URL if different

## Testing

After deployment, test with:

```bash
# Port-forward to the service
kubectl port-forward svc/myapp-dev 8080:80 -n dev

# Test endpoints
curl http://localhost:8080/
curl http://localhost:8080/health
curl http://localhost:8080/version
```

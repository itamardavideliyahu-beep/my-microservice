# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Developer                                │
│                    (עושה שינויים בקוד)                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ git push
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  GitHub - Microservice Repo                      │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ • src/app.py                                               │  │
│  │ • Dockerfile                                               │  │
│  │ • .github/workflows/deploy.yml                            │  │
│  └───────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ triggers
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GitHub Actions                                │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐  │
│  │ 1. Build Image │─▶│ 2. Push Image  │─▶│ 3. Update Helm  │  │
│  └────────────────┘  └────────────────┘  └──────────────────┘  │
└────────────┬──────────────────────────────────────┬─────────────┘
             │                                       │
             │ push image                            │ commit & push
             ▼                                       ▼
┌──────────────────────┐              ┌─────────────────────────────┐
│    Docker Hub        │              │  GitHub - Helm Repo         │
│                      │              │  ┌───────────────────────┐  │
│ myapp:abc123        │              │  │ myapp-chart/          │  │
│ myapp:def456        │              │  │ ├── values-dev.yaml   │  │
│ myapp:latest        │              │  │ └── templates/        │  │
└──────────────────────┘              │  └───────────────────────┘  │
                                      │  ┌───────────────────────┐  │
                                      │  │ argocd/               │  │
                                      │  │ └── dev-app.yaml      │  │
                                      │  └───────────────────────┘  │
                                      └──────────┬──────────────────┘
                                                 │
                                                 │ watches & syncs
                                                 ▼
                        ┌────────────────────────────────────────────┐
                        │         ArgoCD (in Kubernetes)             │
                        │  ┌──────────────────────────────────────┐  │
                        │  │ Compares Git state vs Cluster state  │  │
                        │  │ Auto-syncs when difference detected  │  │
                        │  └──────────────────────────────────────┘  │
                        └────────────────┬───────────────────────────┘
                                         │
                                         │ applies manifests
                                         ▼
                        ┌────────────────────────────────────────────┐
                        │       Kubernetes Cluster (Minikube)        │
                        │  ┌──────────────────────────────────────┐  │
                        │  │ Namespace: dev                       │  │
                        │  │ ┌──────────────┐  ┌───────────────┐ │  │
                        │  │ │ Deployment   │  │   Service     │ │  │
                        │  │ │  ┌────────┐  │  │   ClusterIP   │ │  │
                        │  │ │  │  Pod   │  │  │   Port: 80    │ │  │
                        │  │ │  └────────┘  │  └───────────────┘ │  │
                        │  │ └──────────────┘                     │  │
                        │  └──────────────────────────────────────┘  │
                        └────────────────────────────────────────────┘
```

---

## Component Responsibilities

### 1. Microservice Repository
**Purpose:** Application source code and build configuration

**Contains:**
- Python Flask application code
- Dockerfile for containerization
- GitHub Actions workflow for CI/CD
- Dependencies (requirements.txt)

**Triggers:** Push to main branch

---

### 2. GitHub Actions (CI/CD Pipeline)
**Purpose:** Automated build and deployment pipeline

**Steps:**
1. **Build** - Creates Docker image from code
2. **Push** - Uploads image to Docker Hub with unique tag (git SHA)
3. **Update** - Modifies Helm values file with new image tag

**Secrets Required:**
- DOCKER_USERNAME
- DOCKER_PASSWORD
- HELM_REPO_TOKEN

---

### 3. Docker Hub (Image Registry)
**Purpose:** Stores container images

**Images:**
- Tagged with git commit SHA (e.g., `myapp:a1b2c3d`)
- Also tagged as `latest` for easy reference

---

### 4. Helm Repository
**Purpose:** Kubernetes deployment configurations

**Contains:**
- Helm chart templates (Deployment, Service, Ingress)
- Values files for different environments
- ArgoCD Application definitions

**Updated By:** GitHub Actions from microservice repo

---

### 5. ArgoCD
**Purpose:** GitOps continuous delivery

**Responsibilities:**
- Monitors Helm repository for changes
- Compares desired state (Git) vs actual state (Cluster)
- Automatically syncs differences
- Provides UI for visibility

**Configuration:**
- Auto-sync enabled
- Self-heal enabled
- Prune enabled (removes deleted resources)

---

### 6. Kubernetes Cluster
**Purpose:** Runtime environment

**Resources:**
- Namespace: `dev`
- Deployment: Manages pod replicas
- Service: Exposes application
- Ingress: External access (optional)

---

## Data Flow - Complete Cycle

```
┌──────────────────────────────────────────────────────────────────┐
│                        DEVELOPMENT CYCLE                          │
└──────────────────────────────────────────────────────────────────┘

1. Developer writes code
   └─▶ Edit: src/app.py

2. Developer commits & pushes
   └─▶ git add . && git commit -m "..." && git push

3. GitHub Actions triggered
   ├─▶ Checkout code
   ├─▶ docker build -t myapp:$SHA .
   ├─▶ docker push myapp:$SHA
   └─▶ Update values-dev.yaml with new tag

4. Helm repo updated
   └─▶ values-dev.yaml now has: tag: "$SHA"

5. ArgoCD detects change
   ├─▶ Polls Git every 3 minutes (or on refresh)
   └─▶ Sees image tag changed

6. ArgoCD syncs
   ├─▶ Renders Helm templates
   ├─▶ Generates Kubernetes manifests
   └─▶ Applies to cluster

7. Kubernetes updates
   ├─▶ Creates new ReplicaSet with new image
   ├─▶ Starts new pods
   ├─▶ Waits for readiness
   ├─▶ Terminates old pods (rolling update)
   └─▶ Service routes traffic to new pods

8. Application updated
   └─▶ New version running in cluster

⏱️ Total time: ~2-3 minutes
```

---

## Security Model

### Secrets & Credentials

```
┌─────────────────────────────────────────────────────────────┐
│                    Secrets Location                          │
├──────────────────────┬──────────────────────────────────────┤
│ Docker Hub           │ GitHub Secrets (microservice repo)   │
│ - DOCKER_USERNAME    │ - Used by GitHub Actions            │
│ - DOCKER_PASSWORD    │ - Encrypted at rest                 │
├──────────────────────┼──────────────────────────────────────┤
│ Helm Repo Access     │ GitHub Secrets (microservice repo)   │
│ - HELM_REPO_TOKEN    │ - Personal Access Token             │
│                      │ - Needs 'repo' scope                │
├──────────────────────┼──────────────────────────────────────┤
│ ArgoCD Admin         │ Kubernetes Secret                    │
│ - Initial Password   │ argocd-initial-admin-secret         │
│                      │ (Should be changed after first use) │
└──────────────────────┴──────────────────────────────────────┘
```

---

## Network Flow

```
Developer → ArgoCD UI
  │
  └─▶ kubectl port-forward svc/argocd-server 8080:443
      └─▶ https://localhost:8080


Developer → Application
  │
  └─▶ kubectl port-forward svc/myapp-dev-myapp-chart 8081:80
      └─▶ http://localhost:8081


ArgoCD → Helm Repo
  │
  └─▶ HTTPS to github.com (polling every 3 min)


GitHub Actions → Docker Hub
  │
  └─▶ HTTPS to hub.docker.com (docker push)


GitHub Actions → Helm Repo
  │
  └─▶ HTTPS to github.com (git push)


Kubernetes → Docker Hub
  │
  └─▶ HTTPS to hub.docker.com (image pull)
```

---

## State Management

### Who Owns What?

| Component | State Location | Managed By |
|-----------|---------------|------------|
| Application Code | Git (microservice repo) | Developers |
| Docker Images | Docker Hub | GitHub Actions |
| Desired Kubernetes State | Git (helm repo) | GitHub Actions + Developers |
| Actual Kubernetes State | Kubernetes API | ArgoCD + Kubernetes |
| Sync Status | ArgoCD | ArgoCD |

### Single Source of Truth: **Git** 🎯

---

## Rollback Strategy

### How to Rollback?

**Option 1: Git Revert**
```bash
cd helm-repo
git log  # find previous commit
git revert <commit-hash>
git push
# ArgoCD will auto-sync to previous state
```

**Option 2: ArgoCD UI**
- Go to Application
- Click "History and Rollback"
- Select previous revision
- Click "Rollback"

**Option 3: Manual Tag Change**
```bash
# Edit values-dev.yaml
image:
  tag: "previous-working-sha"
git commit && git push
```

---

## Monitoring & Observability

### What to Watch

```
┌────────────────────────────────────────────────────────────┐
│                     Monitoring Points                       │
├────────────────────────────────────────────────────────────┤
│ GitHub Actions  │ - Build/push success rate               │
│                 │ - Pipeline duration                      │
├─────────────────┼──────────────────────────────────────────┤
│ ArgoCD          │ - Sync status (Synced/OutOfSync)       │
│                 │ - Health status (Healthy/Degraded)      │
│                 │ - Sync frequency                        │
├─────────────────┼──────────────────────────────────────────┤
│ Kubernetes      │ - Pod status (Running/CrashLoopBackOff) │
│                 │ - Resource usage (CPU/Memory)           │
│                 │ - Events (warnings/errors)              │
├─────────────────┼──────────────────────────────────────────┤
│ Application     │ - HTTP response codes                   │
│                 │ - Response times                        │
│                 │ - Error logs                            │
└─────────────────┴──────────────────────────────────────────┘
```

---

## Best Practices Implemented

✅ **Separation of Concerns** - Code repo ≠ Config repo  
✅ **Immutable Infrastructure** - New images, not modified containers  
✅ **Declarative Configuration** - Desired state in Git  
✅ **Automated Testing** - CI/CD pipeline validation  
✅ **GitOps Principles** - Git as single source of truth  
✅ **Rolling Updates** - Zero-downtime deployments  
✅ **Observability** - ArgoCD UI for visibility  
✅ **Self-Healing** - ArgoCD auto-corrects drift  

---

## What Makes This GitOps?

1. **Git as Single Source of Truth** ✅
   - All configuration in Git repositories

2. **Declarative** ✅
   - Helm charts describe desired state

3. **Automated** ✅
   - ArgoCD continuously reconciles

4. **Auditable** ✅
   - All changes tracked in Git history

5. **Reversible** ✅
   - Easy rollbacks via Git

---

This is a production-grade GitOps setup! 🚀

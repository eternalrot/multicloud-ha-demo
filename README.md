# Multicloud High Availability Demo

Educational project for the topic **Multicloud deployment strategies for high availability**.

The demo shows a simple request path:

```text
Browser -> Frontend Service -> Frontend Pod -> Backend Service -> Backend Pods -> PostgreSQL Service -> PostgreSQL Pod
```

In Kubernetes, the backend is represented by three separate deployments that simulate different cloud providers:

```text
backend-aws   -> aws / eu-central-1
backend-azure -> azure / poland-central
backend-gcp   -> gcp / fra1
```

All backend pods share one Kubernetes Service named `backend-service`. Each request to the backend writes a log entry to PostgreSQL, so the frontend can show which pod, simulated cloud provider, and application instance handled the request.

## What Is Implemented

- FastAPI backend.
- Minimal HTML/CSS/JavaScript frontend served by Nginx.
- PostgreSQL as the stateful service.
- Docker Compose setup for local development.
- Kubernetes manifests for Minikube.
- Three backend pods, one per simulated cloud provider.
- Kubernetes Service load balancing across backend pods.
- PersistentVolumeClaim for PostgreSQL data.
- Readiness and liveness probes for backend, frontend, and PostgreSQL.
- Self-healing demo by deleting a backend pod.
- Request log persistence demo through backend restarts.

## What Is Not Implemented in Code

This project intentionally keeps the infrastructure small for an educational demo. It does not implement:

- PostgreSQL replication.
- PostgreSQL sharding.
- Automatic database failover.
- Real AWS, Azure, or GCP deployment.
- Cross-cloud networking.
- Production-grade secrets management.

These topics are better explained theoretically in the accompanying presentation.

## Project Structure

```text
multicloud-ha-demo/
|
|-- backend/
|   |-- app/
|   |   |-- database.py
|   |   |-- main.py
|   |   |-- models.py
|   |   `-- schemas.py
|   |-- Dockerfile
|   `-- requirements.txt
|
|-- frontend/
|   |-- app.js
|   |-- Dockerfile
|   |-- index.html
|   |-- nginx.conf
|   `-- style.css
|
|-- k8s/
|   |-- 00-namespace.yaml
|   |-- 01-postgres-secret.yaml
|   |-- 02-postgres-pvc.yaml
|   |-- 03-postgres-deployment.yaml
|   |-- 04-postgres-service.yaml
|   |-- 05-backend-deployment.yaml
|   |-- 06-backend-service.yaml
|   |-- 07-frontend-deployment.yaml
|   `-- 08-frontend-service.yaml
|
|-- docker-compose.yml
`-- README.md
```

## Prerequisites

For the Docker Compose demo:

- Docker
- Docker Compose

For the Kubernetes demo:

- Docker
- Minikube
- kubectl

## Run Locally with Docker Compose

From the project root:

```bash
docker compose up --build
```

Open the frontend:

```text
http://localhost:8080
```

Open the backend API documentation:

```text
http://localhost:8000/docs
```

Stop the services:

```bash
docker compose down
```

Remove PostgreSQL data as well:

```bash
docker compose down -v
```

In Docker Compose mode there is one backend container. The three-backend high availability demo is shown in Kubernetes.

## Run in Minikube

### 1. Start Minikube

```bash
minikube start
```

### 2. Build Docker Images Inside Minikube

Point Docker to Minikube's Docker daemon.

Linux/macOS:

```bash
eval $(minikube docker-env)
```

Windows PowerShell:

```powershell
minikube docker-env | Invoke-Expression
```

Build the images:

```bash
docker build -t multicloud-ha-demo-backend:1.0.0 ./backend
docker build -t multicloud-ha-demo-frontend:1.0.0 ./frontend
```

### 3. Apply Kubernetes Manifests

```bash
kubectl apply -f k8s/
```

Check the pods:

```bash
kubectl get pods -n multicloud-demo -o wide
```

Expected result:

```text
frontend-...       1/1 Running
backend-aws-...    1/1 Running
backend-azure-...  1/1 Running
backend-gcp-...    1/1 Running
postgres-...       1/1 Running
```

### 4. Open the Frontend

```bash
minikube service frontend-service -n multicloud-demo
```

Or open it manually:

```text
http://<minikube-ip>:30080
```

Get the Minikube IP:

```bash
minikube ip
```

## Demo Scenario

### 1. Show the Running Pods

```bash
kubectl get pods -n multicloud-demo -o wide
```

Explain the architecture:

- There is one frontend pod.
- There are three backend pods.
- Each backend pod simulates a different cloud provider.
- There is one PostgreSQL pod.
- The backend is the stateless layer.
- PostgreSQL is the stateful layer.

### 2. Send Requests from the Frontend

Open the frontend and click **Send request** several times.

The request table will show entries with:

```text
ID | Time | Pod | Instance ID | Cloud | Node
```

Different `Pod`, `Instance ID`, and `Cloud` values show that requests are handled by different backend pods.

### 3. Show Load Balancing

Click **Send request** 5 to 10 times.

The `backend-service` Kubernetes Service selects all pods with `app=backend` and distributes requests across the simulated AWS, Azure, and GCP backend pods.

You can also inspect the service:

```bash
kubectl get service backend-service -n multicloud-demo
kubectl get endpoints backend-service -n multicloud-demo
```

### 4. Show Self-Healing

List backend pods:

```bash
kubectl get pods -n multicloud-demo -l app=backend
```

Delete one backend pod:

```bash
kubectl delete pod -n multicloud-demo <backend-pod-name>
```

Watch Kubernetes recreate it:

```bash
kubectl get pods -n multicloud-demo -l app=backend -w
```

Kubernetes creates a new pod because each backend Deployment maintains its desired replica count.

### 5. Show That the Application Keeps Working

Return to the frontend and click **Send request** again.

The application continues to respond because other backend pods are still available through the shared Kubernetes Service.

### 6. Show PostgreSQL Persistence

Restart the backend deployments:

```bash
kubectl rollout restart deployment/backend-aws -n multicloud-demo
kubectl rollout restart deployment/backend-azure -n multicloud-demo
kubectl rollout restart deployment/backend-gcp -n multicloud-demo
```

Refresh the frontend table.

The request history remains available because request logs are stored in PostgreSQL, and PostgreSQL uses a PersistentVolumeClaim.

## Backend Endpoints

```text
GET /api/health
```

Checks whether the backend service is running.

```text
GET /api/db-health
```

Checks whether the backend can connect to PostgreSQL.

```text
GET /api/whoami
```

Returns information about the backend pod that handled the request and writes a request log entry to PostgreSQL.

```text
GET /api/requests?limit=20
```

Returns recent request logs from PostgreSQL.

```text
DELETE /api/requests
```

Deletes request logs. This is used to reset the demo table.

```text
GET /api/database-info
```

Returns an educational summary of what is and is not implemented in the database layer.

## Cleanup

Delete all Kubernetes resources for the project:

```bash
kubectl delete namespace multicloud-demo
```

Return Docker CLI to the local Docker daemon after using `minikube docker-env`.

Linux/macOS:

```bash
eval $(minikube docker-env -u)
```

Windows PowerShell:

```powershell
minikube docker-env -u | Invoke-Expression
```

## Presentation Summary

Short explanation:

> This project simulates a multicloud high availability architecture using Kubernetes and Minikube. The backend is stateless and runs as three pods that represent AWS, Azure, and GCP. Kubernetes distributes traffic between backend pods and recreates failed pods automatically. PostgreSQL is used as a stateful service to store request logs. Database replication and sharding are discussed theoretically, because implementing production-grade database high availability would require additional tools and infrastructure.

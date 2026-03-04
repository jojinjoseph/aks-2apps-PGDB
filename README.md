✅ STEP 1 — Create AKS Cluster

az group create --name aks-rg --location uaenorth

az aks create \
  --resource-group aks-rg \
  --name myakscluster \
  --node-count 2 \
  --generate-ssh-keys

az aks get-credentials --resource-group aks-rg --name myakscluster
Verify:

kubectl get nodes

✅ STEP 2 — Create 2 PostgreSQL Databases (Azure Portal)
Go to Azure Portal
Create → Azure Database for PostgreSQL – Flexible Server
Create:
🔹 DB Server 1
	• Server name: app1-postgres-server
	• Database name: app1db
	• Admin username: app1admin
	• Password: (note it)
	• Public access: Enable Azure services
🔹 DB Server 2
	• Server name: app2-postgres-server
	• Database name: app2db
	• Admin username: app2admin
After creation, copy:
	• Hostname
Example:

app1-postgres-server.postgres.database.azure.com
⚠️ Important:
Go to Networking → Firewall rules
Add:
	• Your local IP
	• Allow Azure services

✅ STEP 3 — Create Kubernetes Secrets (DB Credentials)
We don’t store passwords in YAML.
App1 Secret

kubectl create secret generic app1-db-secret \
  --from-literal=DB_USER=app1admin \
  --from-literal=DB_PASSWORD=yourpassword \
  --from-literal=DB_HOST=app1-postgres-server.postgres.database.azure.com \
  --from-literal=DB_NAME=app1db
App2 Secret

kubectl create secret generic app2-db-secret \
  --from-literal=DB_USER=app2admin \
  --from-literal=DB_PASSWORD=yourpassword \
  --from-literal=DB_HOST=app2-postgres-server.postgres.database.azure.com \
  --from-literal=DB_NAME=app2db

✅ STEP 4 — Create ConfigMaps (Non-Sensitive Data)
Example: Port, environment

kubectl create configmap app1-config \
  --from-literal=APP_ENV=production \
  --from-literal=APP_PORT=5000

kubectl create configmap app2-config \
  --from-literal=APP_ENV=production \
  --from-literal=APP_PORT=5000

✅ STEP 5 — Create Persistent Volume for Logs
AKS already has default storage class.
Create PVC:

apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: log-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
Apply:

kubectl apply -f pvc.yaml

✅ STEP 6 — Deploy Python App1
app1-deployment.yaml

apiVersion: apps/v1
kind: Deployment
metadata:
  name: app1
spec:
  replicas: 1
  selector:
    matchLabels:
      app: app1
  template:
    metadata:
      labels:
        app: app1
    spec:
      containers:
      - name: app1
        image: yourdockerhub/app1:latest
        envFrom:
        - configMapRef:
            name: app1-config
        - secretRef:
            name: app1-db-secret
        volumeMounts:
        - name: log-volume
          mountPath: /app/logs
      volumes:
      - name: log-volume
        persistentVolumeClaim:
          claimName: log-pvc
Deploy:

kubectl apply -f app1-deployment.yaml

✅ STEP 7 — Deploy App2 (Same Structure)
Change:
	• Name → app2
	• Secret → app2-db-secret
	• ConfigMap → app2-config

✅ STEP 8 — Create Services
app1-service.yaml

apiVersion: v1
kind: Service
metadata:
  name: app1-service
spec:
  selector:
    app: app1
  ports:
  - port: 80
    targetPort: 5000
Create same for app2.

✅ STEP 9 — Install NGINX Ingress Controller
Install official NGINX controller:

kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml
Wait:

kubectl get pods -n ingress-nginx

✅ STEP 10 — Create Ingress Routing

apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app-ingress
spec:
  ingressClassName: nginx
  rules:
  - http:
      paths:
      - path: /app1
        pathType: Prefix
        backend:
          service:
            name: app1-service
            port:
              number: 80
      - path: /app2
        pathType: Prefix
        backend:
          service:
            name: app2-service
            port:
              number: 80
Apply:

kubectl apply -f ingress.yaml
Get external IP:

kubectl get svc -n ingress-nginx
Access:

http://EXTERNAL-IP/app1
http://EXTERNAL-IP/app2


⚠️ Azure PostgreSQL requires sslmode='require'


CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    product VARCHAR(100),
    created_at TIMESTAMP DEFAU
    LT CURRENT_TIMESTAMP
);

Internet
   ↓
NGINX Ingress
   ↓
app1  → inserts into → app1db
app2  → inserts into → app2db
   ↓
Azure PostgreSQL Flexible Server

Testing url : http://4.172.18.112/app1/add_user/Jojin

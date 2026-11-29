# Azure Deployment Guide

This guide outlines how to deploy the Smart City Traffic & Accident Analytics Platform to Microsoft Azure.

## Prerequisites
- An active Azure subscription.
- Azure CLI installed locally.
- Docker installed locally (if testing the container).

## Architecture for Production
- **Database:** Azure Database for PostgreSQL (Flexible Server).
- **Application Hosting:** Azure App Service (Web App for Containers).

---

## Step 1: Set up Azure Database for PostgreSQL

1. **Create the Database Server:**
   ```bash
   az postgres flexible-server create \
     --name smartcity-pg-server \
     --resource-group myResourceGroup \
     --location eastus \
     --admin-user dbadmin \
     --admin-password <YourStrongPassword>
   ```

2. **Allow Access:**
   Configure firewall rules to allow access from Azure services and your local IP (for Power BI / ETL access).
   ```bash
   az postgres flexible-server firewall-rule create \
     --resource-group myResourceGroup \
     --name smartcity-pg-server \
     --rule-name AllowAllAzureIPs \
     --start-ip-address 0.0.0.0 \
     --end-ip-address 0.0.0.0
   ```

3. **Get the Connection String:**
   Format: `postgresql://dbadmin:YourStrongPassword@smartcity-pg-server.postgres.database.azure.com:5432/postgres`

---

## Step 2: Build and Push Docker Image

We will use Azure Container Registry (ACR) to store the Docker image.

1. **Create an ACR:**
   ```bash
   az acr create --resource-group myResourceGroup --name smartcityacr --sku Basic
   ```

2. **Login and Build:**
   ```bash
   az acr login --name smartcityacr
   
   # Build image locally
   docker build -t smartcityacr.azurecr.io/smartcityapp:latest -f azure_deployment/Dockerfile .
   
   # Push image
   docker push smartcityacr.azurecr.io/smartcityapp:latest
   ```

---

## Step 3: Deploy to Azure App Service

1. **Create an App Service Plan:**
   ```bash
   az appservice plan create --name smartcity-plan --resource-group myResourceGroup --sku B1 --is-linux
   ```

2. **Create the Web App:**
   ```bash
   az webapp create --resource-group myResourceGroup --plan smartcity-plan --name smartcity-app --deployment-container-image-name smartcityacr.azurecr.io/smartcityapp:latest
   ```

3. **Configure Environment Variables:**
   Set the `DATABASE_URL` so the app connects to your new PostgreSQL server instead of the local SQLite database.
   ```bash
   az webapp config appsettings set --resource-group myResourceGroup --name smartcity-app --settings DATABASE_URL="postgresql://dbadmin:YourStrongPassword@smartcity-pg-server.postgres.database.azure.com:5432/postgres"
   ```

## Step 4: Run ETL (One-Time)
Since the production database is empty, you need to populate it. 
Run the ETL pipeline locally, pointing to the production database:
1. Update your local `.env` with the production `DATABASE_URL`.
2. Run `python etl/pipeline.py` to create tables and load data.
3. Run `python models/train_models.py` (ensure you commit the generated `.pkl` files to your repo or build them into the container, or use blob storage).

Your Streamlit application is now live on Azure!

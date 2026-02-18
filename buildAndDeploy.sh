#!/bin/bash
set -e

# Configuration
APP_NAME="revolut-x-api"
NAMESPACE="revolut-x"
IMAGE_NAME="$APP_NAME:latest"
TAR_FILE="revolut-x-api.tar"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}🚀 Starting Build & Deploy process for $APP_NAME...${NC}"

# 1. Build Docker Image
echo -e "${YELLOW}🔨 Building Docker image...${NC}"
docker build -t $IMAGE_NAME .

# 2. Export Image (for k3s import)
echo -e "${YELLOW}📦 Exporting image to tar for k3s...${NC}"
docker save -o $TAR_FILE $IMAGE_NAME

# 3. Import into k3s
echo -e "${YELLOW}📥 Importing image into k3s containerd...${NC}"
# Try importing directly, if it fails (permissions), try with sudo
if k3s ctr images import $TAR_FILE > /dev/null 2>&1; then
    echo -e "${GREEN}✔ Image imported.${NC}"
else
    echo -e "${YELLOW}⚠️  Standard import failed (permission denied?), trying with sudo...${NC}"
    if sudo k3s ctr images import $TAR_FILE; then
        echo -e "${GREEN}✔ Image imported (with sudo).${NC}"
    else
        echo -e "${RED}✖ Failed to import image into k3s.${NC}"
        rm $TAR_FILE
        exit 1
    fi
fi

# Cleanup tar
rm $TAR_FILE

# 4. Restart Deployment
echo -e "${YELLOW}🔄 Triggering Rolling Restart...${NC}"
kubectl -n $NAMESPACE rollout restart deployment/$APP_NAME

# 5. Wait for rollout
echo -e "${YELLOW}⏳ Waiting for pods to restart...${NC}"
kubectl -n $NAMESPACE rollout status deployment/$APP_NAME

echo -e "${GREEN}🎉 Deployment updated successfully!${NC}"

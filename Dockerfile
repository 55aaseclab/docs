FROM node:24-bookworm-slim
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --no-audit --fund=false
COPY . .
RUN npm run build

# 产物在 /src/dist，由 deploy-docs.sh 提取（docker cp）

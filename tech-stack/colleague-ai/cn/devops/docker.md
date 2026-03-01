# Docker

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.docker.com/ |
| 官方文档 | https://docs.docker.com/ |
| GitHub | https://github.com/moby/moby |
| 项目中的版本 | Docker Compose v3.7 / v3.8；基础镜像 node:22-slim / node:22-alpine / node:20-alpine / nginx:stable-alpine |
| 所属层级 | DevOps |
| 许可证 | Apache-2.0 |

## 是什么？

Docker 是一个开源的容器化平台，允许开发者将应用及其依赖打包到轻量级、可移植的容器中。其核心特点：

- **环境一致性**：开发、测试、生产环境完全一致，消除"在我机器上能跑"的问题
- **轻量隔离**：容器共享宿主机内核，比虚拟机启动更快、资源占用更少
- **标准化交付**：通过 Dockerfile 定义构建流程，通过 Docker Compose 编排多服务

## 为什么选它？

Colleague AI 是一个多模块的微服务架构项目（FE、BE、Agent、PPTist、Processes、Connect），每个模块有不同的运行时依赖。Docker 提供了标准化的构建和部署方式。

| 特性 | Docker | Podman |
|------|--------|--------|
| 生态成熟度 | 极高，行业标准 | 逐步增长 |
| Compose 支持 | 原生支持 | 需要 podman-compose |
| K8s 集成 | 通过 Kaniko 构建 | 原生兼容 |
| 守护进程 | 需要 dockerd | 无守护进程 |
| 项目适用性 | 与 Jenkins + Kaniko + EKS 完美配合 | 需额外适配 |

## 在项目中怎么用的？

### 使用场景 1：多阶段构建生产镜像

项目中前端（colleague-fe）和 PPTist 使用多阶段构建，先在 Node 环境编译，再将产物复制到 Nginx 镜像中：

```dockerfile
# colleague-fe/Dockerfile
FROM node:22-alpine AS build-stage
WORKDIR /app
RUN apk update && apk upgrade && \
    apk add --no-cache git build-base g++ cairo-dev pango-dev giflib-dev
COPY package.json yarn.lock .yarnrc.yml ./
RUN corepack enable && yarn install --immutable
COPY . /app
ARG GIT_COMMIT=unknown
ENV GIT_COMMIT=$GIT_COMMIT
RUN NODE_OPTIONS=--max-old-space-size=5120 yarn build

FROM nginx:stable-alpine AS production-stage
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build-stage /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

后端（colleague-be）使用单阶段构建，直接在 node:22-slim 上运行：

```dockerfile
# colleague-be/Dockerfile
FROM node:22-slim
ARG APP_HOME=/usr/src/app
USER root
RUN apt-get update && apt-get install -y eot2ttf && rm -rf /var/lib/apt/lists/*
WORKDIR ${APP_HOME}
COPY package.json yarn.lock .yarnrc.yml ./
COPY scripts/fix-sharp-deps.js ./scripts/
RUN corepack enable && yarn install --immutable && node scripts/fix-sharp-deps.js
COPY . .
RUN yarn build
CMD [ "yarn", "start:stage" ]
```

Agent 模块的 Dockerfile 最复杂，包含 Python 环境、Puppeteer 浏览器依赖、ffmpeg 等：

```dockerfile
# colleague-agent/Dockerfile (精简)
FROM node:22-slim AS builder
# ... 构建阶段 ...
FROM node:22-slim
RUN apt-get install -y ca-certificates git python3 python3-pip \
    wget gnupg libnss3 libatk-bridge2.0-0 ... ffmpeg imagemagick poppler-utils
COPY --from=builder --chown=node:node /app/dist ./dist
COPY --from=builder --chown=node:node /app/node_modules ./node_modules
USER node
RUN npx puppeteer browsers install chrome
CMD ["node", "dist/index.js"]
```

### 使用场景 2：Docker Compose 本地开发与多实例部署

后端使用 Docker Compose 编排 Elasticsearch、Redis 和应用服务：

```yaml
# colleague-be/docker-compose.yml
version: "3.7"
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.17.1
    environment:
      - "ES_JAVA_OPTS=-Xms4g -Xmx4g"
      - "discovery.type=single-node"
    ports:
      - 9200:9200
  redis:
    image: redis:latest
    ports:
      - "6379:6379"
  webserver:
    build: .
    image: docker.hensuninnovations.com/colleague-be:v1.0
    ports:
      - "4007:4007"
    depends_on:
      - redis
      - elasticsearch
```

`docker-compose-multi.yml` 定义了三个后端实例（端口 4007/4008/4009），配合 Nginx 负载均衡使用。

Agent 模块通过外部网络连接到 BE 的 Redis 服务：

```yaml
# colleague-agent/docker-compose.yml
services:
  agent-worker:
    build: .
    user: "1001:1001"
    environment:
      - REDIS_HOST=redis://1cd-app-redis:6379
    volumes:
      - ./workspace:/workspace:rw
networks:
  colleague-be_1cd_es_net:
    external: true
```

## 关键概念

1. **多阶段构建（Multi-stage Build）**：FE 和 PPTist 使用 build-stage + production-stage 分离编译和运行环境，大幅缩减最终镜像体积
2. **基础镜像选择**：Alpine 用于前端/PPTist（体积小），Slim 用于 BE/Agent（需要更多系统依赖）
3. **依赖缓存层**：先 COPY package.json 再 install，利用 Docker 层缓存加速重复构建
4. **Compose 网络**：使用 bridge 网络隔离服务，Agent 通过 `external: true` 连接 BE 网络
5. **Corepack + Yarn**：所有模块统一使用 `corepack enable && yarn install --immutable` 确保依赖确定性

## 踩坑与经验

- **sharp 原生依赖**：BE 的 Dockerfile 中有 `fix-sharp-deps.js` 脚本专门处理 sharp 的原生二进制依赖，这是 Node.js 图像处理库在容器中的常见问题
- **Agent 的 UID 映射**：Agent Dockerfile 中将 node 用户 UID/GID 改为 1001:1001 以匹配宿主机用户，解决 Volume 权限问题
- **内存限制**：前端构建需要大量内存，Dockerfile 中设置 `NODE_OPTIONS=--max-old-space-size=5120` 防止 OOM
- **Elasticsearch 插件安装**：在 docker-compose 的 command 中链式安装插件（repository-s3、analysis-icu、analysis-smartcn），需要在 entrypoint 之前完成

## 延伸学习

- [Docker Multi-stage Builds](https://docs.docker.com/build/building/multi-stage/) - 多阶段构建最佳实践
- [Docker Compose Networking](https://docs.docker.com/compose/how-tos/networking/) - Compose 网络详解
- [Best practices for Dockerfile](https://docs.docker.com/build/building/best-practices/) - 官方 Dockerfile 最佳实践
- [Node.js Docker Best Practices](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md) - Node.js 容器化指南

## 关联技术

- [Kubernetes](./kubernetes.md) - 容器编排平台，Docker 镜像部署到 EKS
- [Jenkins](./jenkins.md) - CI/CD 流水线，使用 Kaniko 构建 Docker 镜像
- [Nginx](./nginx.md) - 前端多阶段构建的 production-stage 使用 Nginx 镜像

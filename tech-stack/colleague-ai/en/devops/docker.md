# Docker

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://www.docker.com/ |
| Documentation | https://docs.docker.com/ |
| GitHub | https://github.com/moby/moby |
| Version in Project | Docker Compose v3.7 / v3.8; Base images node:22-slim / node:22-alpine / node:20-alpine / nginx:stable-alpine |
| Layer | DevOps |
| License | Apache-2.0 |

## What Is It?

Docker is an open-source containerization platform that allows developers to package applications and their dependencies into lightweight, portable containers. Its core features:

- **Environment Consistency**: Development, testing, and production environments are identical, eliminating the "works on my machine" problem
- **Lightweight Isolation**: Containers share the host kernel, starting faster and consuming fewer resources than virtual machines
- **Standardized Delivery**: Define build processes through Dockerfiles, orchestrate multi-service setups through Docker Compose

## Why Was It Chosen?

Colleague AI is a multi-module microservices architecture project (FE, BE, Agent, PPTist, Processes, Connect), with each module having different runtime dependencies. Docker provides a standardized build and deployment approach.

| Feature | Docker | Podman |
|------|--------|--------|
| Ecosystem Maturity | Very high, industry standard | Growing |
| Compose Support | Native support | Requires podman-compose |
| K8s Integration | Build via Kaniko | Natively compatible |
| Daemon | Requires dockerd | Daemonless |
| Project Suitability | Perfect fit with Jenkins + Kaniko + EKS | Requires additional adaptation |

## How Is It Used in the Project?

### Use Case 1: Multi-stage Build for Production Images

The frontend (colleague-fe) and PPTist use multi-stage builds, first compiling in a Node environment, then copying the artifacts to an Nginx image:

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

The backend (colleague-be) uses a single-stage build, running directly on node:22-slim:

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

The Agent module's Dockerfile is the most complex, including a Python environment, Puppeteer browser dependencies, ffmpeg, and more:

```dockerfile
# colleague-agent/Dockerfile (simplified)
FROM node:22-slim AS builder
# ... build stage ...
FROM node:22-slim
RUN apt-get install -y ca-certificates git python3 python3-pip \
    wget gnupg libnss3 libatk-bridge2.0-0 ... ffmpeg imagemagick poppler-utils
COPY --from=builder --chown=node:node /app/dist ./dist
COPY --from=builder --chown=node:node /app/node_modules ./node_modules
USER node
RUN npx puppeteer browsers install chrome
CMD ["node", "dist/index.js"]
```

### Use Case 2: Docker Compose for Local Development and Multi-instance Deployment

The backend uses Docker Compose to orchestrate Elasticsearch, Redis, and the application service:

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

`docker-compose-multi.yml` defines three backend instances (ports 4007/4008/4009), used in conjunction with Nginx load balancing.

The Agent module connects to BE's Redis service through an external network:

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

## Key Concepts

1. **Multi-stage Build**: FE and PPTist use build-stage + production-stage to separate compilation and runtime environments, significantly reducing the final image size
2. **Base Image Selection**: Alpine for frontend/PPTist (smaller size), Slim for BE/Agent (requires more system dependencies)
3. **Dependency Cache Layer**: COPY package.json first then install, leveraging Docker layer caching to speed up repeated builds
4. **Compose Networking**: Using bridge networks to isolate services, Agent connects to the BE network via `external: true`
5. **Corepack + Yarn**: All modules uniformly use `corepack enable && yarn install --immutable` to ensure dependency determinism

## Pitfalls & Lessons Learned

- **sharp Native Dependencies**: The BE Dockerfile includes a `fix-sharp-deps.js` script specifically to handle sharp's native binary dependencies, a common issue with Node.js image processing libraries in containers
- **Agent UID Mapping**: The Agent Dockerfile changes the node user UID/GID to 1001:1001 to match the host machine user, resolving volume permission issues
- **Memory Limits**: Frontend builds require significant memory; the Dockerfile sets `NODE_OPTIONS=--max-old-space-size=5120` to prevent OOM errors
- **Elasticsearch Plugin Installation**: Plugins are chain-installed in docker-compose's command (repository-s3, analysis-icu, analysis-smartcn) and must be completed before the entrypoint

## Further Learning

- [Docker Multi-stage Builds](https://docs.docker.com/build/building/multi-stage/) - Multi-stage build best practices
- [Docker Compose Networking](https://docs.docker.com/compose/how-tos/networking/) - Compose networking in detail
- [Best practices for Dockerfile](https://docs.docker.com/build/building/best-practices/) - Official Dockerfile best practices
- [Node.js Docker Best Practices](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md) - Node.js containerization guide

## Related Technologies

- [Kubernetes](./kubernetes.md) - Container orchestration platform; Docker images are deployed to EKS
- [Jenkins](./jenkins.md) - CI/CD pipeline that uses Kaniko to build Docker images
- [Nginx](./nginx.md) - The frontend multi-stage build's production-stage uses an Nginx image

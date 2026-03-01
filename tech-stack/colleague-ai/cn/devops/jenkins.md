# Jenkins

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.jenkins.io/ |
| 官方文档 | https://www.jenkins.io/doc/ |
| GitHub | https://github.com/jenkinsci/jenkins |
| 项目中的版本 | Jenkins Pipeline（Declarative）；Kubernetes Plugin；Kaniko 构建 |
| 所属层级 | DevOps |
| 许可证 | MIT |

## 是什么？

Jenkins 是一个开源的持续集成/持续部署（CI/CD）自动化服务器，通过 Pipeline 脚本定义完整的构建、测试、部署流程。核心特点：

- **Pipeline as Code**：使用 Jenkinsfile 将 CI/CD 流程版本化管理
- **丰富的插件生态**：超过 1800 个插件覆盖各种 DevOps 工具链
- **分布式构建**：通过 Agent 节点分布式执行构建任务

## 为什么选它？

Colleague AI 需要一个灵活的 CI/CD 系统，能在 K8s 环境中动态创建构建 Pod、推送镜像到 ECR、通过 Helm 部署到 EKS。

| 特性 | Jenkins | GitHub Actions | GitLab CI |
|------|---------|----------------|-----------|
| 托管方式 | 自托管 | SaaS | 自托管/SaaS |
| K8s 集成 | Kubernetes Plugin | 需额外配置 | 内置 Runner |
| 构建环境 | Kaniko Pod 动态创建 | Runner VM | Docker/K8s Runner |
| Helm 部署 | 完全自定义 | 需 Action | 需 Template |
| 代码仓库 | 任意（Bitbucket） | GitHub 限定 | GitLab 限定 |
| 项目适用性 | Bitbucket 仓库 + EKS 部署 | 不适配 Bitbucket | 需迁移 |

## 在项目中怎么用的？

### 使用场景 1：Kaniko 容器内构建 Docker 镜像

项目使用 Kaniko 在 K8s Pod 中构建 Docker 镜像，而非传统的 Docker-in-Docker 方案。每个模块（FE、BE、PPTist）都有独立的 Jenkinsfile：

```groovy
// colleague-fe/Jenkinsfile - Build with Kaniko 阶段
stage('Build with Kaniko') {
  agent {
    kubernetes {
      defaultContainer 'kaniko'
      yaml """
apiVersion: v1
kind: Pod
metadata:
  namespace: jenkins
spec:
  serviceAccountName: jenkins-user
  tolerations:
  - key: "dedicated"
    operator: "Equal"
    value: "jenkins"
    effect: "NoSchedule"
  containers:
  - name: kaniko
    image: gcr.io/kaniko-project/executor:debug
    env:
    - name: AWS_SDK_LOAD_CONFIG
      value: true
    resources:
      requests:
        memory: 5Gi
        cpu: 1.0
      """
    }
  }
  steps {
    container(name: 'kaniko', shell: '/busybox/sh') {
      script {
        withCredentials([string(credentialsId: 'FE_ENV', variable: 'ENV_FILE')]) {
          sh """#!/busybox/sh
          echo '{"credsStore":"ecr-login"}' > /kaniko/.docker/config.json
          echo '\$ENV_FILE' >> .env
          /kaniko/executor \
            --destination $registry:fe-$TAG_ENVIRONMENT-$BUILD_NUMBER \
            --insecure --skip-tls-verify \
            --context . \
            --dockerfile ./Dockerfile-k8 \
            --snapshot-mode=redo
          """
        }
      }
    }
  }
}
```

### 使用场景 2：Helm 部署到 EKS

构建完成后，流水线进入部署阶段。使用 `dtzar/helm-kubectl:3` 镜像执行 Helm 和 kubectl 命令：

```groovy
// colleague-be/Jenkinsfile - Deploy to EKS 阶段
stage('Deploy to EKS') {
  steps {
    container('helm') {
      script {
        // 1. 从 Bitbucket 拉取 DevOps 仓库
        checkout([
          $class: 'GitSCM',
          branches: [[name: "$HELMCHART_REPO_BRANCH"]],
          userRemoteConfigs: [[
            credentialsId: 'bitbucket-ssh-key',
            url: "git@bitbucket.org:hensuninnovations/colleague-devops.git"
          ]]
        ])
        // 2. 替换环境变量
        sh "sed -i 's|DOMAIN_NAME|$HOST_DOMAIN_NAME|g' env/helmchart/virtualservice/be.yaml"
        sh "sed -i 's|TAG_ENVIRONMENT|$TAG_ENVIRONMENT|g' env/helmchart/virtualservice/be.yaml"
        // 3. Helm 升级/安装
        sh "helm upgrade -i -f env/helmchart/values-be.yaml \
            --set fullnameOverride=\"be-app\",\
            image.repository=$registry,\
            image.tag=\"be-$TAG_ENVIRONMENT-$BUILD_NUMBER\" \
            be-app -n services env/helmchart"
        // 4. 应用 Istio 和 K8s 资源
        sh 'kubectl apply -f env/helmchart/virtualservice/be.yaml'
        sh 'kubectl apply -f env/helmchart/destinationrule/be-destinationrule.yaml'
        sh 'kubectl apply -f env/helmchart/service/be-service.yaml'
      }
    }
  }
}
```

### 使用场景 3：Slack 通知

所有 Jenkinsfile 都配置了 post 阶段的 Slack 通知，覆盖成功、失败、中止三种状态：

```groovy
post {
  success {
    slackSend(channel: "$SLACK_CHANNEL", color: 'good',
      message: "SUCESS: Job ${env.JOB_NAME} [${env.BUILD_NUMBER}] (${env.BUILD_URL})")
  }
  failure {
    slackSend(channel: "$SLACK_CHANNEL", color: 'danger',
      message: "FAILURE: Job ${env.JOB_NAME} [${env.BUILD_NUMBER}] (${env.BUILD_URL})")
  }
}
```

## 关键概念

1. **Kaniko**：在容器中构建 Docker 镜像的工具，不需要 Docker daemon，比 Docker-in-Docker 更安全
2. **Kubernetes Plugin**：Jenkins 插件，在 K8s 集群中动态创建 Pod 作为 Agent 执行构建任务
3. **Credentials 管理**：通过 Jenkins Credentials（`registry-fe`、`FE_ENV` 等）安全管理敏感信息
4. **镜像标签策略**：`fe-$TAG_ENVIRONMENT-$BUILD_NUMBER` 格式，包含模块名、环境标识和构建号
5. **ECR 认证**：Kaniko 配置 `ecr-login` 作为 Docker credential store，利用 AWS IAM ServiceAccount 鉴权

## 踩坑与经验

- **Kaniko 中注入 .env 文件**：通过 `withCredentials` 将环境变量以字符串形式注入 Kaniko 容器，再写入 .env 文件——这是因为 Kaniko 没有标准 shell 环境
- **构建资源差异**：FE 构建需要 5Gi 内存（React 构建非常耗内存），BE 只需 2Gi
- **Node Toleration 策略**：构建 Pod 调度到 `jenkins` 专用节点，部署 Pod 调度到 `services` 节点，避免构建任务影响生产服务
- **snapshot-mode=redo**：Kaniko 使用 redo 模式提高构建层的可靠性，虽然稍慢但避免缓存不一致

## 延伸学习

- [Jenkins Pipeline Syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) - 声明式流水线语法
- [Kaniko Documentation](https://github.com/GoogleContainerTools/kaniko) - 容器内构建工具
- [Jenkins Kubernetes Plugin](https://plugins.jenkins.io/kubernetes/) - K8s 动态 Agent 插件
- [Helm Chart Development](https://helm.sh/docs/chart_template_guide/) - Helm 模板开发指南

## 关联技术

- [Docker](./docker.md) - Jenkins 使用 Kaniko 构建 Docker 镜像
- [Kubernetes](./kubernetes.md) - Jenkins 运行在 K8s 中，部署到 EKS

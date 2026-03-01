# Jenkins

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://www.jenkins.io/ |
| Documentation | https://www.jenkins.io/doc/ |
| GitHub | https://github.com/jenkinsci/jenkins |
| Version in Project | Jenkins Pipeline (Declarative); Kubernetes Plugin; Kaniko builds |
| Layer | DevOps |
| License | MIT |

## What Is It?

Jenkins is an open-source continuous integration/continuous deployment (CI/CD) automation server that defines complete build, test, and deployment workflows through Pipeline scripts. Core features:

- **Pipeline as Code**: Version-control CI/CD workflows using Jenkinsfiles
- **Rich Plugin Ecosystem**: Over 1,800 plugins covering various DevOps toolchains
- **Distributed Builds**: Execute build tasks across distributed Agent nodes

## Why Was It Chosen?

Colleague AI needs a flexible CI/CD system that can dynamically create build Pods in a K8s environment, push images to ECR, and deploy to EKS via Helm.

| Feature | Jenkins | GitHub Actions | GitLab CI |
|------|---------|----------------|-----------|
| Hosting Model | Self-hosted | SaaS | Self-hosted/SaaS |
| K8s Integration | Kubernetes Plugin | Requires extra config | Built-in Runner |
| Build Environment | Kaniko Pods dynamically created | Runner VMs | Docker/K8s Runner |
| Helm Deployment | Fully customizable | Requires Action | Requires Template |
| Code Repository | Any (Bitbucket) | GitHub only | GitLab only |
| Project Suitability | Bitbucket repos + EKS deployment | Not compatible with Bitbucket | Requires migration |

## How Is It Used in the Project?

### Use Case 1: Building Docker Images Inside Kaniko Containers

The project uses Kaniko to build Docker images inside K8s Pods, rather than the traditional Docker-in-Docker approach. Each module (FE, BE, PPTist) has an independent Jenkinsfile:

```groovy
// colleague-fe/Jenkinsfile - Build with Kaniko stage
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

### Use Case 2: Helm Deployment to EKS

After the build completes, the pipeline enters the deployment stage. It uses the `dtzar/helm-kubectl:3` image to execute Helm and kubectl commands:

```groovy
// colleague-be/Jenkinsfile - Deploy to EKS stage
stage('Deploy to EKS') {
  steps {
    container('helm') {
      script {
        // 1. Pull the DevOps repo from Bitbucket
        checkout([
          $class: 'GitSCM',
          branches: [[name: "$HELMCHART_REPO_BRANCH"]],
          userRemoteConfigs: [[
            credentialsId: 'bitbucket-ssh-key',
            url: "git@bitbucket.org:hensuninnovations/colleague-devops.git"
          ]]
        ])
        // 2. Replace environment variables
        sh "sed -i 's|DOMAIN_NAME|$HOST_DOMAIN_NAME|g' env/helmchart/virtualservice/be.yaml"
        sh "sed -i 's|TAG_ENVIRONMENT|$TAG_ENVIRONMENT|g' env/helmchart/virtualservice/be.yaml"
        // 3. Helm upgrade/install
        sh "helm upgrade -i -f env/helmchart/values-be.yaml \
            --set fullnameOverride=\"be-app\",\
            image.repository=$registry,\
            image.tag=\"be-$TAG_ENVIRONMENT-$BUILD_NUMBER\" \
            be-app -n services env/helmchart"
        // 4. Apply Istio and K8s resources
        sh 'kubectl apply -f env/helmchart/virtualservice/be.yaml'
        sh 'kubectl apply -f env/helmchart/destinationrule/be-destinationrule.yaml'
        sh 'kubectl apply -f env/helmchart/service/be-service.yaml'
      }
    }
  }
}
```

### Use Case 3: Slack Notifications

All Jenkinsfiles are configured with post-stage Slack notifications, covering success, failure, and abort statuses:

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

## Key Concepts

1. **Kaniko**: A tool for building Docker images inside containers without requiring a Docker daemon, more secure than Docker-in-Docker
2. **Kubernetes Plugin**: A Jenkins plugin that dynamically creates Pods in the K8s cluster as Agents to execute build tasks
3. **Credentials Management**: Securely manage sensitive information through Jenkins Credentials (`registry-fe`, `FE_ENV`, etc.)
4. **Image Tag Strategy**: `fe-$TAG_ENVIRONMENT-$BUILD_NUMBER` format, including the module name, environment identifier, and build number
5. **ECR Authentication**: Kaniko configures `ecr-login` as the Docker credential store, leveraging AWS IAM ServiceAccount for authentication

## Pitfalls & Lessons Learned

- **Injecting .env Files in Kaniko**: Environment variables are injected into the Kaniko container as strings via `withCredentials`, then written to a .env file -- this is because Kaniko does not have a standard shell environment
- **Build Resource Differences**: FE builds require 5Gi memory (React builds are very memory-intensive), while BE only needs 2Gi
- **Node Toleration Strategy**: Build Pods are scheduled to dedicated `jenkins` nodes, deployment Pods to `services` nodes, preventing build tasks from impacting production services
- **snapshot-mode=redo**: Kaniko uses redo mode to improve build layer reliability; although slightly slower, it avoids cache inconsistencies

## Further Learning

- [Jenkins Pipeline Syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) - Declarative pipeline syntax
- [Kaniko Documentation](https://github.com/GoogleContainerTools/kaniko) - In-container build tool
- [Jenkins Kubernetes Plugin](https://plugins.jenkins.io/kubernetes/) - K8s dynamic Agent plugin
- [Helm Chart Development](https://helm.sh/docs/chart_template_guide/) - Helm template development guide

## Related Technologies

- [Docker](./docker.md) - Jenkins uses Kaniko to build Docker images
- [Kubernetes](./kubernetes.md) - Jenkins runs within K8s and deploys to EKS

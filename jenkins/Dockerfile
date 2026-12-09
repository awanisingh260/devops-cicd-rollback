FROM jenkins/jenkins:lts-jdk21
USER root
# Docker command-line client, so that pipelines can build and run containers.
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker
RUN jenkins-plugin-cli --plugins workflow-aggregator git pipeline-stage-view

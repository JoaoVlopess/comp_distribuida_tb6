FROM maven:3.9.11-eclipse-temurin-21 AS build
WORKDIR /workspace/java
COPY java/pom.xml .
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp dependency:go-offline
COPY protos/music_service.proto ../protos/
COPY results/validation/music.wsdl results/validation/openapi.json ../results/validation/
COPY java/src src/
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp verify

FROM build AS test
RUN --mount=type=cache,target=/root/.m2 cp -a /root/.m2/repository /opt/maven-repository
CMD ["mvn", "-B", "-ntp", "-o", "-Dmaven.repo.local=/opt/maven-repository", "test"]

FROM eclipse-temurin:21.0.9_10-jre-jammy
WORKDIR /opt/music
COPY --from=build /workspace/java/target/music-service-1.0.0.jar service.jar
USER 10001
ENTRYPOINT ["java", "-jar", "/opt/music/service.jar"]

FROM eclipse-temurin:17-jdk@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9 AS build
WORKDIR /build
COPY --chmod=0555 mvnw ./
COPY .mvn/wrapper/maven-wrapper.properties .mvn/wrapper/
COPY pom.xml ./
COPY src/main/ src/main/
RUN --mount=type=cache,target=/root/.m2 ./mvnw -B -ntp package -DskipTests

FROM eclipse-temurin:17.0.12_7-jre-alpine@sha256:8bc1d9babb88b2ca206b3cb3533e15cd90bce3d6e7c49baf09c456538b95c65d
# Appliquer les correctifs de la branche Alpine de cette image avant de perdre les privilèges.
RUN apk upgrade --no-cache
WORKDIR /app
COPY --from=build --chown=0:10001 --chmod=0440 /build/target/*.jar /app/ebank.jar
USER 10001:10001
EXPOSE 8081
HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 \
  CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8081/"]
ENTRYPOINT ["java", "-jar", "/app/ebank.jar"]

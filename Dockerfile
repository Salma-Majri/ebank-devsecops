FROM eclipse-temurin:17-jdk@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9 AS build
WORKDIR /build
COPY --chmod=0555 mvnw ./
COPY .mvn/wrapper/maven-wrapper.properties .mvn/wrapper/
COPY pom.xml ./
COPY src/main/ src/main/
RUN --mount=type=cache,target=/root/.m2 ./mvnw -B -ntp package -DskipTests

FROM eclipse-temurin:17-jre-alpine@sha256:2b4113ae80e31f103b284dd3bc3e008add670cf8555417b5b289fa1128f2f0a3
# Appliquer les correctifs de la branche Alpine de cette image avant de perdre les privilèges.
RUN apk upgrade --no-cache
WORKDIR /app
COPY --from=build --chown=0:10001 --chmod=0440 /build/target/*.jar /app/ebank.jar
# S6 : l’UID et le GID doivent correspondre à la politique Docker Security.
USER 10001:10001
EXPOSE 8081
HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 \
  CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8081/"]
ENTRYPOINT ["java", "-jar", "/app/ebank.jar"]

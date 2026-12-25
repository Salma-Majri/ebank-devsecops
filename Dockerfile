FROM eclipse-temurin:17-jdk
WORKDIR /app
COPY . .
RUN sed -i 's/\r$//' mvnw && chmod +x mvnw && ./mvnw -B package -DskipTests
EXPOSE 8081
CMD ["sh", "-c", "java -jar target/*.jar"]
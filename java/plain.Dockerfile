ARG MAVEN_IMAGE=maven:3.8.5-openjdk-17-slim
FROM ${MAVEN_IMAGE}
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn clean package -DskipTests && cp /app/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]

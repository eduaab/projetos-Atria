# Imagem da Atria para hospedar o modo roteiro (teste com usuários). Ver docs/hospedagem.md.

# 1) Compila o projeto com o Maven.
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /app
COPY pom.xml .
RUN mvn -q -B dependency:go-offline
COPY src ./src
RUN mvn -q -B -DskipTests package

# 2) Roda só o .jar, numa imagem menor.
FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /app/target/atria-*.jar app.jar

# Liga o modo roteiro. Para subir com os dados normais da demonstração, troque para "default".
ENV SPRING_PROFILES_ACTIVE=roteiro
# O serviço de hospedagem informa a porta pela variável PORT; o app já a usa (application.properties).
EXPOSE 8080
CMD ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]

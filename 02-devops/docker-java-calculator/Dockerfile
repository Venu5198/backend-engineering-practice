# Single-stage Dockerfile: compiles and runs inside the full JDK image.
# Simple to read, but ships javac and full build tools in the final image.

FROM eclipse-temurin:21-jdk

WORKDIR /app

COPY src/Calculator.java ./src/Calculator.java

RUN javac -d /app/out /app/src/Calculator.java

WORKDIR /app/out

ENTRYPOINT ["java", "Calculator"]

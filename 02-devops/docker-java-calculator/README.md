# Java Calculator — Single-Stage & Multi-Stage Docker

Beginner-friendly CLI calculator (`src/Calculator.java`) supporting:
- Addition (`addition` / `add` / `+`)
- Subtraction (`subtraction` / `subtract` / `-`)
- Multiplication (`multiplication` / `multiply` / `*`)
- Division (`division` / `divide` / `/`)
- Division-by-zero and invalid-input validation (exits with code `1`)

Supports **both** interactive stdin prompts and 3-argument CLI mode (`java Calculator 20 10 addition`).

> **Environment note:** Local JDK (`java`/`javac`) was not installed on this machine, so compilation and execution were verified inside Docker. To run locally on Windows, install Eclipse Temurin JDK 21: `winget install --id EclipseAdoptium.Temurin.21.JDK -e`.

## Build & Run (Windows PowerShell)

```powershell
Set-Location "C:\practice\backend-engineering-practice\02-devops\docker-java-calculator"

# Build single-stage (full JDK kept in image)
docker build -f Dockerfile -t java-calculator:single .

# Build multi-stage (JDK compiles -> Alpine JRE runs only Calculator.class as non-root)
docker build -f Dockerfile.multistage -t java-calculator:multistage .

# Compare actual image sizes
docker images java-calculator --format "table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}"

# Run interactive mode
"20`n10`naddition`n" | docker run --rm -i java-calculator:multistage

# Run all 5 test cases (argument mode)
docker run --rm java-calculator:multistage 20 10 addition
docker run --rm java-calculator:multistage 20 10 subtraction
docker run --rm java-calculator:multistage 20 10 multiplication
docker run --rm java-calculator:multistage 20 10 division
docker run --rm java-calculator:multistage 20 0 division
```

## Actual Comparison

| Metric | Single-Stage (`Dockerfile`) | Multi-Stage (`Dockerfile.multistage`) |
|---|---:|---:|
| Runtime base | `eclipse-temurin:21-jdk` | `eclipse-temurin:21-jre-alpine` |
| Image size | `724MB` | **`295MB`** (`429MB` / **59.3% smaller**) |
| `javac` present at runtime? | Yes | **No** (`javac NOT present`) |
| Source `.java` in final image? | Yes | **No** (only `Calculator.class`, `3781` bytes) |
| Runtime user | `root` | **`appuser` (`uid=100`)** |
| History lines | `33` | `18` |

## Verified Outputs

- `addition` (interactive & CLI): `Result: 30`
- `subtraction`: `Result: 10`
- `multiplication`: `Result: 200`
- `division`: `Result: 2`
- `division` by `0`: `Error: Cannot divide by zero.` (`ExitCode=1`)

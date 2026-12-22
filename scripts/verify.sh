#!/usr/bin/env bash

set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

TOOLS=".venv-security/bin"
SCAN_DIR="$(mktemp -d)"
TEST_PROJECT="brightshop-tests-$$"
TEST_STARTED=0

cleanup() {
    if [ "$TEST_STARTED" -eq 1 ]; then
        docker compose \
            -p "$TEST_PROJECT" \
            -f compose.test.yaml down || true
    fi

    rm -rf -- "$SCAN_DIR"
}

trap cleanup EXIT

mkdir -p reports

# Ensure staged code matches the working directory
if ! git diff --quiet || \
   [ -n "$(git ls-files --others --exclude-standard)" ]; then
    echo "Review and stage your changes before verification."
    exit 1
fi

echo "===== 1. RUFF LINTING ====="

"$TOOLS/ruff" check app/ tests/

echo "===== 2. CODE FORMATTING ====="

"$TOOLS/ruff" format --check app/ tests/

echo "===== 3. BANDIT SECURITY ====="

"$TOOLS/bandit" -r app/ -ll

echo "===== 4. PYTHON DEPENDENCY AUDIT ====="

"$TOOLS/pip-audit" \
    -r requirements.txt --no-deps --strict

echo "===== 5. GITLEAKS SECRET SCANNING ====="

git clone --no-local . "$SCAN_DIR/repo"

docker run --rm \
    --network none \
    --user "$(id -u):$(id -g)" \
    -v "$SCAN_DIR/repo:/repo:ro" \
    ghcr.io/gitleaks/gitleaks:v8.30.1 \
    git --redact --log-opts="--all" /repo

# Scan the staged code, including new changes
mkdir -p "$SCAN_DIR/staged"

git checkout-index --all \
    --prefix="$SCAN_DIR/staged/"

docker run --rm \
    --network none \
    -v "$SCAN_DIR/staged:/repo:ro" \
    ghcr.io/gitleaks/gitleaks:v8.30.1 \
    dir --redact /repo

echo "===== 6. INTEGRATION TESTS ====="

export BRIGHTSHOP_TEST_PASSWORD="$(openssl rand -hex 24)"
export BRIGHTSHOP_TEST_ADMIN_PASSWORD="$(openssl rand -hex 24)"

TEST_STARTED=1

docker compose \
    -p "$TEST_PROJECT" \
    -f compose.test.yaml \
    up --build --exit-code-from tests

echo "===== 7. BUILD APPLICATION IMAGE ====="

docker build --pull \
    --target production \
    -t brightshop:1.0.0 .

docker save brightshop:1.0.0 \
    -o "$SCAN_DIR/brightshop.tar"

trivy_scan() {
    docker run --rm \
        -v "$SCAN_DIR:/scan:ro" \
        -v brightshop-trivy-cache:/root/.cache/trivy \
        aquasec/trivy:0.77.0 image \
        --input /scan/brightshop.tar \
        --scanners vuln "$@"
}

echo "===== 8. FULL VULNERABILITY REPORT ====="

trivy_scan \
    --severity HIGH,CRITICAL \
    --exit-code 0 | tee reports/trivy-full.txt

echo "===== 9. CRITICAL VULNERABILITY GATE ====="

trivy_scan \
    --severity CRITICAL \
    --exit-code 1

echo "===== 10. FIXABLE VULNERABILITY GATE ====="

trivy_scan \
    --severity HIGH,CRITICAL \
    --ignore-unfixed \
    --exit-code 1

echo "========================================"
echo "BRIGHTSHOP VERIFICATION PASSED"
echo "========================================"

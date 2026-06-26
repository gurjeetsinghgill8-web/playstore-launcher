#!/bin/bash
# ============================================================
# PLAYSTORE LAUNCHER — Build Automation Script
# ============================================================
# Usage: ./scripts/build.sh [app_name] [package_name]
# Example: ./scripts/build.sh "Weather Live" "com.weatherlive.app"
# ============================================================

set -e

echo "🚀 PlayStore Launcher Build Script"
echo "===================================="

APP_NAME="${1:-Weather App}"
PACKAGE_NAME="${2:-com.weather.app}"
BUILD_DIR="builds/${APP_NAME// /_}_$(date +%Y%m%d_%H%M%S)"
ANDROID_SDK="${ANDROID_SDK_PATH:-$ANDROID_HOME}"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}App Name:${NC} $APP_NAME"
echo -e "${YELLOW}Package:${NC} $PACKAGE_NAME"
echo -e "${YELLOW}Output:${NC} $BUILD_DIR"
echo -e "${YELLOW}SDK:${NC} ${ANDROID_SDK:-'Not set (will use gradle properties)'}"
echo ""

# Step 1: Check prerequisites
echo -e "${YELLOW}[1/5] Checking prerequisites...${NC}"

if ! command -v java &> /dev/null; then
    echo -e "${RED}❌ Java not found. Install JDK 17+.${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Java: $(java -version 2>&1 | head -n 1)${NC}"

if [ ! -f "gradlew" ] && [ ! -f "gradlew.bat" ]; then
    echo -e "${YELLOW}⚠️  Gradle wrapper not found. Run 'gradle wrapper' first.${NC}"
fi

# Step 2: Generate Android Project
echo ""
echo -e "${YELLOW}[2/5] Generating Android project...${NC}"
python -m backend.app_generator --name "$APP_NAME" --package "$PACKAGE_NAME" --output "$BUILD_DIR"
echo -e "${GREEN}✅ Project generated at: $BUILD_DIR${NC}"

# Step 3: Copy keystore if available
echo ""
echo -e "${YELLOW}[3/5] Setting up signing...${NC}"
if [ -f "assets/keystore.jks" ]; then
    cp "assets/keystore.jks" "$BUILD_DIR/app/"
    echo -e "${GREEN}✅ Keystore copied${NC}"
else
    echo -e "${YELLOW}⚠️  No keystore found. Build will be unsigned (debug only).${NC}"
fi

# Step 4: Build with Gradle
echo ""
echo -e "${YELLOW}[4/5] Building with Gradle...${NC}"
cd "$BUILD_DIR"

if [ -f "gradlew" ]; then
    chmod +x gradlew
    export ANDROID_HOME="${ANDROID_SDK}"
    ./gradlew clean assembleDebug 2>&1 | tail -20
elif [ -f "gradlew.bat" ]; then
    # Windows
    cmd.exe /c "gradlew.bat clean assembleDebug" 2>&1 | tail -20
fi

cd - > /dev/null

# Step 5: Collect outputs
echo ""
echo -e "${YELLOW}[5/5] Collecting build outputs...${NC}"

# Find AAB/APK outputs
AAB_FILES=$(find "$BUILD_DIR" -name "*.aab" 2>/dev/null)
APK_FILES=$(find "$BUILD_DIR" -name "*.apk" 2>/dev/null)

if [ -n "$AAB_FILES" ]; then
    echo -e "${GREEN}✅ AAB Files:${NC}"
    echo "$AAB_FILES"
fi

if [ -n "$APK_FILES" ]; then
    echo -e "${GREEN}✅ APK Files:${NC}"
    echo "$APK_FILES"
fi

echo ""
echo -e "${GREEN}====================================${NC}"
echo -e "${GREEN}✅ Build Complete!${NC}"
echo -e "${GREEN}📁 Output: $BUILD_DIR${NC}"
echo -e "${GREEN}====================================${NC}"

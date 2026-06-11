#!/bin/bash
# ============================================================
# build_apk.sh — Compila APK firmado para Android
# Sistema Parroquial v5.0
# ============================================================
set -euo pipefail

APP_NAME="parroquial"
VERSION="5.0.0"
BUILD_NUMBER="1"
OUTPUT_DIR="build/releases"

echo "📱 Compilando APK Sistema Parroquial v$VERSION..."

# Verificar Flutter instalado
if ! command -v flutter &> /dev/null; then
    echo "❌ Flutter no encontrado. Instala Flutter primero:"
    echo "   https://docs.flutter.dev/get-started/install"
    exit 1
fi

# Verificar versión Flutter
flutter --version

# Limpiar build anterior
echo "🧹 Limpiando build anterior..."
flutter clean

# Obtener dependencias
echo "📦 Obteniendo dependencias..."
flutter pub get

# Análisis estático
echo "🔍 Análisis de código..."
flutter analyze --no-fatal-infos || echo "⚠️  Advertencias de análisis (no fatales)"

# Build APK release
echo "🔨 Compilando APK release..."
flutter build apk \
    --release \
    --build-name="$VERSION" \
    --build-number="$BUILD_NUMBER" \
    --target-platform android-arm64 \
    --obfuscate \
    --split-debug-info=build/debug-info/

# Copiar a releases
mkdir -p "$OUTPUT_DIR"
cp build/app/outputs/flutter-apk/app-release.apk \
   "$OUTPUT_DIR/${APP_NAME}_v${VERSION}.apk"

echo ""
echo "✅ APK generado exitosamente!"
echo "   📍 Ubicación: $OUTPUT_DIR/${APP_NAME}_v${VERSION}.apk"
echo "   📏 Tamaño: $(du -sh "$OUTPUT_DIR/${APP_NAME}_v${VERSION}.apk" | cut -f1)"
echo ""
echo "   Para instalar en dispositivo conectado:"
echo "   adb install $OUTPUT_DIR/${APP_NAME}_v${VERSION}.apk"

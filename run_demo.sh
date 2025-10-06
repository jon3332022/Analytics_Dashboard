#!/bin/bash

# Script para levantar el dashboard en modo DEMO
# No requiere Docker, PostgreSQL, Redis ni ninguna dependencia externa

echo "🎨 Iniciando Dashboard en Modo DEMO..."
echo "========================================"
echo ""
echo "📊 El dashboard usará datos simulados"
echo "🚀 No se requiere base de datos ni servicios externos"
echo ""

cd "$(dirname "$0")"

# Verificar que Python 3 esté instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 no está instalado"
    echo "Por favor instala Python 3.7 o superior"
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"
echo ""
echo "🌐 Iniciando servidor web en http://localhost:8080"
echo "💡 Abre tu navegador en: http://localhost:8080"
echo ""
echo "⏹️  Presiona Ctrl+C para detener el servidor"
echo "========================================"
echo ""

# Ejecutar el servidor simple
python3 simple_server.py

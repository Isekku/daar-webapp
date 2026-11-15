#!/bin/bash
# Script de lancement du serveur DAAR
# Permet l'accès depuis n'importe quel ordinateur ou smartphone sur le réseau local Wi-Fi

# Détection de l'IP locale pour la démo mobile
LOCAL_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo "127.0.0.1")

echo "=========================================================="
echo "   Lancement du Moteur de Recherche DAAR (GutenSearch)   "
echo "   Sekou Cissé & Marius Filaudeau                         "
echo "=========================================================="
echo ""
echo " Accès local (cet ordinateur) : http://localhost:8000"
echo "📱 Accès mobile (smartphone/autre PC) : http://${LOCAL_IP}:8000"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter le serveur."
echo "=========================================================="
echo ""

source .venv/bin/activate
exec uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload

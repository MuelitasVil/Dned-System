#!/bin/bash
set -e

# Ir a la raíz del monorepo
cd "$(dirname "$0")/.."

echo "========================================================"
echo "[0/4] Corrigiendo permisos de los backends..."
echo "========================================================"

if [ -d "system/BackEnd-DNED-Organization" ]; then
    sudo chown -R dned-admin:dned-admin system/BackEnd-DNED-Organization
fi

if [ -d "system/BackEnd-DNED-GAM" ]; then
    sudo chown -R dned-admin:dned-admin system/BackEnd-DNED-GAM
fi

echo "========================================================"
echo "Limpiando estado local del monorepo..."
echo "========================================================"

git merge --abort 2>/dev/null || true
git fetch origin main
git reset --hard origin/main
git clean -fd

sync_subtree_force() {
    local PREFIX=$1
    local REPO_URL=$2
    local BRANCH=$3

    # 1. Descargar la rama remota
    git fetch "$REPO_URL" "$BRANCH"

    # 2. Eliminar el contenido actual del prefijo
    if [ -d "$PREFIX" ]; then
        git rm -rf --ignore-unmatch "$PREFIX" > /dev/null
        rm -rf "$PREFIX"
    fi

    # 3. Cargar el árbol remoto dentro del prefijo
    git read-tree --prefix="$PREFIX/" -u FETCH_HEAD

    # 4. Crear el commit si hubo cambios
    if ! git diff --cached --quiet; then
        git commit -m "chore(sync): force sync $PREFIX from $BRANCH"
    else
        echo "Sin cambios nuevos en $PREFIX."
    fi
}

echo ""
echo "========================================================"
echo "[1/4] Sincronizando (Force): BackEnd-DNED-Organization..."
echo "========================================================"

sync_subtree_force \
    "system/BackEnd-DNED-Organization" \
    "https://github.com/MuelitasVil/BackEnd-DNED-Organization.git" \
    "main"

echo ""
echo "========================================================"
echo "[2/4] Sincronizando (Force): BackEnd-DNED-GAM..."
echo "========================================================"

sync_subtree_force \
    "system/BackEnd-DNED-GAM" \
    "https://github.com/MuelitasVil/BackEnd-DNED-GAM.git" \
    "main"

echo ""
echo "========================================================"
echo "[3/4] Sincronizando (Force): Front-Dned..."
echo "========================================================"

sync_subtree_force \
    "system/Front-Dned" \
    "https://github.com/MuelitasVil/Front-Dned.git" \
    "main"

echo ""
echo "========================================================"
echo "[4/4] Enviando cambios consolidados al Monorepo principal..."
echo "========================================================"

git push origin main

echo ""
echo "========================================================"
echo "¡Todos los módulos han sido actualizados y sincronizados!"
echo "========================================================"

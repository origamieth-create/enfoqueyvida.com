#!/bin/bash
# Sobe os vídeos da VSL /camino/ para o Cloudflare R2 (depósito videos-vsl)
set -e
BUCKET="videos-vsl"
ORIGEM="https://enfoqueyvida.com/camino"
PASTA=$(mktemp -d); cd "$PASTA"

echo ""; echo "▶ 1/3  Entrando na sua conta Cloudflare (vai abrir o navegador; clique em 'Allow')..."
npx --yes wrangler@latest login

echo ""; echo "▶ 2/3  Baixando os vídeos da página..."
for f in s1 s2 s3a s3b s3c s4 s5 s6 s7 fundo; do
  curl -sL --fail -o "$f.mp4" "$ORIGEM/$f.mp4"
  echo "   $f.mp4  $(du -h $f.mp4 | cut -f1)"
done

echo ""; echo "▶ 3/3  Enviando para o R2..."
for f in s1 s2 s3a s3b s3c s4 s5 s6 s7 fundo; do
  npx --yes wrangler@latest r2 object put "$BUCKET/camino/$f.mp4" --file "$f.mp4" \
    --content-type "video/mp4" --cache-control "public, max-age=31536000" --remote
done

echo ""
echo "======================================================================"
echo " ✅ PRONTO! Teste abrindo: https://video.lecturasdelcamino.com/camino/s1.mp4"
echo " Depois avise o Claude com \"subiu\"."
echo "======================================================================"

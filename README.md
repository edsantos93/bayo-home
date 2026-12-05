# Bayo — apresentação completa

Site responsivo publicado em https://edsantos93.github.io/bayo-home/, preservando a home aprovada e incorporando todas as 31 rotas publicadas encontradas no site oficial em 05/12/2026. O diretório adicional `/mapa-do-site/` permite consultar todas elas: 32 páginas na apresentação.

## Executar e verificar

Os arquivos publicáveis estão em `dist/`, em HTML, CSS e JavaScript sem framework. Python 3 e Node.js são necessários para as verificações.

```sh
pip install -r requirements-build.txt
npm start
# http://127.0.0.1:4173
npm run check
npm run verify
```

Para reconstruir a partir das fontes públicas:

```sh
python tools/capture_source.py
python tools/prepare_media.py
npm run build
npm run verify
python tools/verify_site.py --base-url https://edsantos93.github.io/bayo-home/
```

A captura pública deve ser revisada antes de reconstruir: alterações futuras no site oficial podem exigir ajustes no catálogo editorial. O snapshot bruto e os relatórios temporários de QA são ignorados pelo Git. A home aprovada, configurações editoriais, inventário, manifesto de mídia e auditoria de migração estão em `content/`.

## Conteúdo e experiência

- Home aprovada com o H1 em duas linhas: “Controle de Pragas” / “no Rio de Janeiro”.
- Todas as rotas originais mantidas, incluindo páginas anteriores com nomes semelhantes; nenhuma foi consolidada por redirecionamento.
- H1, descrição e headline próprios, conteúdos técnicos, navegação por assunto, serviços relacionados e CTAs contextuais.
- Menu responsivo, diálogo de contato e formulários que preparam uma conversa no WhatsApp, sem envio automático ou backend.
- Páginas de integridade, denúncias, políticas, Gambayo, materiais e apresentação institucional incluídas.
- Denúncias são encaminhadas ao canal oficial; esta prévia não coleta relatos.
- Fontes e mídia hospedadas localmente. Movimento reduzido respeitado.

O inventário reúne a API pública do WordPress, o sitemap de páginas e os links das 31 páginas públicas. Não havia posts publicados no inventário. A página empresarial originalmente vazia recebeu conteúdo baseado nas ofertas verificadas da Bayo. Material histórico sobre COVID-19 recebeu uma nota contextual. Um trecho de raticida copiado para a página de cupins foi substituído por orientação neutra de avaliação; a correção está registrada em `content/migration-audit.json`.

## Fontes e publicação

Conteúdos, serviços, documentos e contatos foram consultados no site oficial. Imagens originais e ilustrações reutilizadas estão descritas em `content/media-manifest.json`; as fontes da home e das famílias tipográficas constam em `asset-sources.json`. Não foram criados depoimentos, estatísticas ou selos. Fotografias ilustrativas não representam clientes ou equipe própria. Documentos históricos são apresentados como materiais institucionais sujeitos à confirmação de atualidade.

Todas as páginas têm `noindex,nofollow,noarchive` em robots e googlebot. A prévia permanece pública para apresentação. Não há analytics, publicidade ou cookies de rastreamento. O domínio oficial e o WordPress não foram alterados.

O GitHub Pages usa a raiz da branch `gh-pages`; o código e os arquivos estáticos estão na branch `main`. A publicação é feita por `git subtree split --prefix=dist`, seguido do push do resultado para `gh-pages`.

Antes de uma implantação definitiva, validar os conteúdos e direitos de uso com a empresa, integrar os formulários à plataforma escolhida, revisar os documentos vigentes e aprovar a remoção do noindex.

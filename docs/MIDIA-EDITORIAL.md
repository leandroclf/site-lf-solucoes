# Exemplos visuais do site

As ilustrações e os textos de cada exemplo estão associados à rota em
`data/editorial-media.json`. São exemplos conceituais, não telas reais,
dados de clientes ou demonstrações de disponibilidade comercial.

Para atualizar os diagramas e o HTML, rode
`python3 scripts/editorial_media.py` e `python3 scripts/build_product_catalog.py`.
Se mudar o roteiro de um vídeo, renderize novamente no macOS com
`swift scripts/render_editorial_clips.swift /caminho/ffmpeg`.
Os vídeos são MP4 H.264, têm 13,5 segundos e não têm faixa de áudio.
Mantenha no site a descrição textual do que aparece no vídeo.
O site publica os arquivos prontos; Swift e FFmpeg não são necessários no deploy.

O visitante escolhe qual etapa abrir e quando reproduzir o vídeo.
Sem reprodução automática, sem player externo, sem JavaScript adicional.
As referências foram [Impeccable: Animate](https://github.com/pbakaus/impeccable/blob/main/skill/reference/animate.md)
para feedback de interação, [Remotion Agent Skills](https://www.remotion.dev/docs/agents/skills)
para guiar a composição em cenas, [web.dev](https://web.dev/learn/performance/video-performance)
para dimensionamento, pôster e carregamento, e [W3C WAI](https://www.w3.org/WAI/media/av/planning/)
para o equivalente textual. O projeto não instala nem depende dessas skills.

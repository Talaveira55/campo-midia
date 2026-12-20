# campo-midia

Robô de publicação automática (GitHub Actions, grátis):

- **Story diário**: de segunda a sábado às 6h, busca as cotações do dia, gera a arte e publica.
- **Fila**: cada arquivo em `fila/*.json` é publicado na hora marcada (Reels, imagens ou stories), em alta qualidade, direto deste repositório.
- **Token**: renovado sozinho toda segunda.

Segredos necessários (Settings → Secrets and variables → Actions): `IG_TOKEN`, `IG_USER_ID` (opcional), `GH_PAT`.

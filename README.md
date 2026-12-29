# Stemly-backend

API em Python que separa uma música em faixas (voz, bateria, baixo e outros).

## Preparar o ambiente

Requer Python 3.12. No PowerShell, dentro desta pasta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

No Mac, o que muda é criar e ativar o ambiente:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

O `requirements.txt` escolhe o PyTorch pelo sistema: no Mac, a versão comum; no Windows
e no Linux, a versão para placa NVIDIA com CUDA 12.6. Em um computador com Windows ou
Linux sem placa NVIDIA, remova a linha `--extra-index-url` e o final `+cu126` das linhas
do `torch` e do `torchaudio`.

## Subir o banco, a fila, o MinIO e o MailHog

Requer o Docker Desktop aberto. Copie `.env.example` para `.env` e preencha as senhas e o
`JWT_SECRET`. Depois, com o `.venv` ativado, suba os serviços, crie as tabelas e o
bucket dos áudios:

```powershell
docker compose up -d --wait
alembic upgrade head
python -m app.services.music_storage.create_bucket
```

As tabelas são definidas em `app/database/models/`. Depois de mudar uma,
gere uma migration, revise o que foi criado em `migrations/versions/` e aplique:

```powershell
alembic revision --autogenerate -m "descreva a mudança"
alembic upgrade head
```

## Rodar a API e os workers

São três processos, cada um em um terminal com o `.venv` ativado. A API recebe os
pedidos:

```powershell
fastapi dev app/main.py
```

O worker separa as músicas. Reinicie-o depois de mudar o código, porque ele não
recarrega sozinho:

```powershell
celery -A app.celery_app worker --loglevel=INFO
```

Na primeira música, o worker baixa os modelos do Demucs e do Beat This!. O segundo tem
81 MB e vem de um servidor lento, então pode levar 20 minutos. Para baixar antes:

```powershell
python -c "from beat_this.inference import load_model; load_model()"
```

Outro worker envia os e-mails. Ele é separado para um e-mail não esperar uma música
terminar:

```powershell
celery -A app.celery_app worker -Q emails -n emails@%h --loglevel=INFO
```

Para detectar as batidas das músicas separadas antes de existir o metrônomo ou a contagem
dos compassos, ou das que falharam, rode uma vez:

```powershell
python -m app.features.detect_beats.detect_missing_beats
```

A documentação interativa fica em http://127.0.0.1:8000/docs.

Estas rotas confirmam o cadastro e não exigem login:

- `POST /auth/confirmation-email` envia outro link de confirmação. Responde 202 mesmo quando
  não envia nada, para não revelar quais e-mails têm conta.
- `POST /auth/confirm-email/check` diz de qual e-mail é o link, sem gastá-lo, e
  `POST /auth/confirm-email` confirma o cadastro com a senha e já entra. Um link que não vale
  mais responde 410.

Crie uma conta em `POST /auth/register`, confirme o e-mail e entre em `POST /auth/login`. O login grava
um token JWT em um cookie HttpOnly, que o navegador envia sozinho por 1 dia. As
rotas abaixo exigem login, e cada pessoa vê só as próprias músicas:

- `GET /auth/me` mostra quem está logado, e `POST /auth/logout` sai da conta.
- `PATCH /account` troca o nome e devolve o usuário, como em `/auth/me`.
- `GET /account/usage` conta as músicas e soma o tamanho dos arquivos, em bytes.
- `POST /account/delete` apaga a conta, as músicas e os arquivos, sem volta. Pede a senha, e
  responde 422 se ela estiver errada. Durante uma separação, responde 409 e não apaga.
- `GET /musics` lista as músicas com o andamento de cada uma. Se a separação falhou,
  `error_message` traz o motivo, pronto para mostrar.
- `GET /musics/{music_id}` detalha uma música, com as separações e as faixas. Para o
  metrônomo, `beats` traz o tempo de cada batida, em segundos, e `downbeats`, as que abrem
  cada compasso. Os dois são `null` sem análise, e `[]` em uma música sem batida.
  `beats_per_bar` diz quantos tempos há em cada compasso.
- `PUT /musics/{music_id}/beats-per-bar` corrige os tempos por compasso e devolve os novos
  `downbeats`. Aceita de 1 a 12.
- `DELETE /musics/{music_id}` apaga a música, as faixas e os arquivos, sem volta. Durante
  a separação, responde 409 e não apaga.
- `POST /musics/separate` recebe um arquivo `.mp3`, `.wav` ou `.flac` de até 50 MB,
  coloca o pedido na fila e responde na hora com o `separation_id`.
- `GET /separations/{separation_id}` mostra o andamento: `queued`, `processing`,
  `completed` ou `failed`.
- `GET /separations/{separation_id}/stems/{type}` toca uma faixa (`vocals`, `drums`,
  `bass` ou `other`) em MP3. Com `?download=true`, baixa a faixa em WAV, convertida do FLAC
  durante o envio.
- `GET /separations/{separation_id}/mix?vocals=0&drums=0.5` baixa a música em MP3 com os
  volumes pedidos, de 0 a 1. A faixa que não aparece no pedido fica em 1.

Todo erro responde `{"detail": "mensagem"}`. Os de validação trazem também uma lista
`errors`, com `field` e `message`. As mensagens e os status ficam em
`app/errors/handlers/app_errors.py`.

## Onde ficam os áudios

O `MUSIC_STORAGE`, no `.env`, escolhe o lugar. O banco guarda só o caminho do arquivo, como
`<music_id>/<separation_id>/bass.mp3`, que é o mesmo nos dois:

- `s3`: um bucket. Nesta máquina, é o do MinIO, que imita um armazenamento em nuvem. Para
  usar outro serviço compatível com S3, mude as variáveis `S3_` do `.env`.
- `local`: a pasta `storage/`.

Trocar essa opção não leva os arquivos de um lugar para o outro. Para passar de `local` para
`s3`, pare de enviar músicas e copie os arquivos. O comando confere cada um e não apaga a
pasta:

```powershell
python -m app.services.music_storage.copy_to_bucket
```

Depois troque a opção e reinicie a API e o worker, para os dois usarem o mesmo lugar.

Cada faixa é guardada em dois formatos: MP3, para tocar, e FLAC, para baixar e exportar. O
FLAC tem o mesmo som de um WAV de 16 bits, em pouco mais de um terço do espaço.

O bucket é privado. A rota que toca a faixa confere o dono da música e redireciona para uma
presigned URL, um link que vale por 5 minutos, e o navegador busca o MP3 direto do bucket. O
bucket precisa aceitar pedidos da página (CORS): no MinIO, isso vem da `FRONTEND_URL`. Só o
download em WAV passa pela API, porque ela converte o FLAC durante o envio.

A página http://127.0.0.1:9101 mostra os arquivos. Entre com a `S3_ACCESS_KEY` e a
`S3_SECRET_KEY`.

## E-mails

A API põe o pedido na fila `emails`, e o worker de e-mails monta a mensagem e a envia por
SMTP. Se o serviço estiver fora do ar, ele tenta mais 5 vezes, com esperas cada vez maiores.

Nesta máquina, quem recebe é o MailHog: ele não envia nada de verdade e mostra as mensagens em
http://127.0.0.1:8026. Elas somem quando o container para. Para testar:

```powershell
python -m app.services.mailer.send_test_email joao@email.com
```

Para enviar de verdade por um Gmail, preencha o bloco do Gmail no `.env` e reinicie os workers. A
conta precisa da verificação em duas etapas e de uma senha de app. Com isso, os links chegam
sozinhos, e qualquer pessoa com o endereço do site consegue criar uma conta.

Para criar um e-mail, faça um `.html` e um `.txt` em `app/services/mailer/templates/` e uma tarefa com
o `@email_task`, e inclua o módulo dela em `app/celery_app.py`. Em produção, mude as
variáveis `SMTP_` do `.env`.

## Confirmação do cadastro

Quem não confirmou o e-mail não entra: o login responde 403.

1. O cadastro grava um pedido em `tb_email_tokens` e põe o id dele na fila.
2. O worker de e-mails cria o token, guarda só o hash e envia o link.
3. A página do link pede a senha do cadastro. Abrir a página não gasta o link, porque alguns
   leitores de e-mail abrem os links sozinhos.

A senha é pedida porque o link só prova de quem é o e-mail. Sem ela, o dono de um e-mail
poderia liberar, sem perceber, a conta que outra pessoa abriu com ele.

- **Validade:** 24 horas e um uso. Um link novo cancela os anteriores.
- **Limite:** um envio por minuto e 5 por dia para cada e-mail. Fica em `app/services/email_tokens/sql_email_tokens.py`.
- **Cadastro repetido:** se o e-mail não foi confirmado, o novo substitui o antigo.
- **Sem o worker de e-mails:** o cadastro é aceito, mas o link só sai quando ele voltar.

O `SqlEmailTokens` serve para outros links, como o de recuperar a senha: basta outro `purpose`,
que também entra na restrição da tabela.

## Abrir para testadores

O `scripts/share.ps1` deixa o Stemly deste computador em um endereço HTTPS público, pelo
Tailscale Funnel. Requer o Tailscale instalado e conectado, e o `Stemly-frontend` ao lado
desta pasta. Feche antes a API e os workers:

```powershell
.\scripts\share.ps1
```

O endereço vale enquanto o comando estiver aberto. O Ctrl+C fecha o endereço, a API e os
workers. Para testar do mesmo jeito sem abrir ao público, use `-LocalOnly`: a página fica em
http://localhost:8080.

O nginx recebe tudo no mesmo endereço e divide os pedidos, conforme o
`nginx/default.conf.template`:

```text
navegador → Funnel (HTTPS) → nginx ─┬─ /api/*      API
                                    ├─ /stemly/*   MinIO, só com presigned URL
                                    └─ o resto     página do Stemly
```

Postgres, Redis, MailHog e a página do MinIO continuam acessíveis só neste computador.

O script troca três configurações, só para os processos que ele abre: `FRONTEND_URL` (os links
dos e-mails), `S3_PUBLIC_URL` (os links dos áudios) e `COOKIE_SECURE` (o cookie de login só
viaja por HTTPS). Os registros ficam em `logs/`.

Com o MailHog, o e-mail de confirmação não chega à pessoa: copie o link em
http://127.0.0.1:8026 e envie a ela. Assim, só entra quem você liberar.

## Limite de pedidos por IP

O nginx limita quantos pedidos cada IP pode fazer. O Funnel informa o IP real do visitante.

| Limite por IP | Ritmo | Folga |
| --- | --- | --- |
| Login | 30 por minuto | 20 |
| Cadastro e reenvio do e-mail | 6 por minuto | 30 |
| Envio de música e mixagem | 12 por minuto | 5 |
| API inteira | 10 por segundo | 40 |
| Conexões abertas | 40 | |

A folga são os pedidos que podem passar juntos antes de o ritmo valer. Quem passa do limite
recebe 429. Depois de mudar o `nginx/default.conf.template`, rode
`docker compose --profile share restart nginx`.

O `Caddyfile`, usado antes do nginx, continua no projeto. Para voltar a ele, troque os dois
perfis no `docker-compose.yml` e o nome no fim do `scripts/share.ps1`.

## Limite de tentativas de senha

Cada conta aceita 5 senhas erradas em 15 minutos, contados da primeira. Depois disso, a API
responde 429 até o prazo acabar, mesmo com a senha certa. Acertar a senha zera a contagem.

- **Onde vale:** no login, na confirmação do cadastro e na exclusão da conta.
- **Por conta, e não por IP:** quem usa o mesmo Wi-Fi chega com o mesmo IP, e uma pessoa
  bloquearia as outras. Em troca, quem souber um e-mail pode travar o login dele por
  15 minutos.
- **E-mails sem conta** também são contados, para o limite não revelar quais têm.
- **Onde fica:** no Redis, que apaga cada contagem no fim do prazo. Sem ele, ninguém entra.

Os números ficam em `app/services/password_attempts/redis_password_attempts.py`.

## Tempos por compasso

O detector dá a cada batida uma nota de 0 a 1: o quanto ela parece abrir um compasso.
Em um 4/4, as notas ficam mais ou menos assim:

```text
batida   1    2    3    4    1    2    3    4
nota    0.9  0.1  0.2  0.1  0.8  0.1  0.2  0.1
```

A nota alta volta a cada 4 batidas, então o Stemly sugere 4 tempos. Duas colunas de
`tb_musics` guardam isso:

- `beats_per_bar`: os tempos por compasso em uso, sugeridos ou corrigidos pela pessoa.
- `downbeat_scores`: as notas. Quando a pessoa corrige os tempos, a API usa as notas para
  achar onde cai o tempo 1, sem rodar o modelo de IA de novo.

Não há fórmula de compasso, como 6/8, porque o áudio não diz qual figura vale um tempo: 6/4 e
6/8 dariam o mesmo clique.

Limites conhecidos: há um só valor por música, e a sugestão vai de 2 a 7. Um 6/8 sentido em 2
pode sair com 2 tempos, e um 12/8, com 4.

## Verificar o código

```powershell
ruff check .
ruff format .
```

## Arquitetura

Clean architecture com um pacote por feature: tudo de uma funcionalidade fica
junto, em `app/features/<feature>/`, mesmo que outra feature também a use. Ao lado de
`features/` fica só o que não é de nenhuma, como senha, token, armazenamento e e-mail.

```text
app/
  main.py          cria a API
  routes/          as URLs e os controllers, um arquivo por domínio
  dependencies.py  os objetos criados uma vez e usados por várias features
  celery_app.py    configuração da fila
  config/          lê as configurações do .env
  database/        conexão e tabelas, uma por arquivo em models/
  errors/          erros que não são de uma feature só
    handlers/      transformam cada erro em resposta HTTP
  services/        uma pasta por serviço compartilhado, com os types/ dele
    jwt_token/             cria e lê o token de login
    password_attempts/     limita as senhas erradas
    email_tokens/          links de uso único enviados por e-mail
    music_storage/         guarda os áudios no bucket ou em storage/
    mailer/                monta e envia os e-mails
  utils/           demais funções e classes de apoio, como o hash de senha
  features/
    register_user/         cadastro
    request_confirmation/  envia o link para confirmar o cadastro
    confirm_email/         confirma o cadastro pelo link
    login_user/            login e logout
    get_profile/           dados de quem está logado
    update_profile/        troca o nome
    get_account_usage/     conta as músicas e o espaço usado
    delete_account/        apaga a conta, as músicas e os arquivos
    list_musics/           lista as músicas do usuário
    get_music/             detalha uma música
    change_beats_per_bar/  corrige os tempos por compasso
    delete_music/          apaga uma música e os arquivos
    separate_music/        recebe a música e publica o pedido na fila
    process_separation/    tarefa do worker: separa a música com o Demucs
    detect_beats/          detecta as batidas com o Beat This!, para o metrônomo
    get_separation/        consulta o andamento
    get_stem/              toca uma faixa ou a baixa em WAV
    download_mix/          mistura as faixas em um MP3
```

Por dentro, as features seguem o mesmo desenho:

```text
login_user/
  login_user_controller.py  traduz HTTP para o caso de uso
  login_user_request.py     o corpo do pedido
  login_user_use_case.py    a regra
  login_user_repository.py  fala com o banco
  types/                    interfaces e dados desta feature
  errors/                   erros desta feature
```

Cada arquivo tem uma classe ou uma função, com o mesmo nome dele. As exceções são a
pasta `routes/`, que junta as URLs e a montagem de cada domínio, os scripts que rodam com
`python -m` e a `utils/`, onde a interface fica no mesmo arquivo da classe.

Na API, uma requisição percorre `routes → controller → use_case → repository`. No
worker, a tarefa do Celery (`process_separation_task.py`) faz o papel do controller, e o
`build_process_separation_use_case.py` monta o caso de uso só na primeira música. Assim a
API não carrega o PyTorch.

Cada controller é criado uma vez, quando a API liga, e atende todos os pedidos. Por isso,
nenhuma classe dele pode guardar dados de um pedido.

O caso de uso não importa FastAPI, Celery, Demucs nem banco. Ele pede uma interface, uma
classe `ABC`, e o arquivo de rotas entrega a implementação, logo acima da URL. Assim dá
para testar a regra sozinha e trocar qualquer uma dessas peças sem mexer nela. Se faltar um
método na implementação, o Python dá erro ao criar o objeto.

# ROTTA — projeto Android (Capacitor)

Este projeto empacota o `www/index.html` como app Android e liga os recursos nativos
que um app HTML puro não consegue usar: **notificações com o app fechado, microfone,
localização, backup por arquivo/compartilhamento e login Google**.

## 1. Gerar o APK na nuvem (GitHub, sem instalar nada)

1. Envie **todos** os arquivos desta pasta para o seu repositório (inclusive a pasta oculta `.github`
   e as pastas `scripts` e `android-signing`). Se a `.github` não subir, use *Add file → Create new file*,
   digite `.github/workflows/build-apk.yml` e cole o conteúdo do arquivo.
2. Aba **Actions → Gerar APK do ROTTA → Run workflow** (leva de 5 a 8 minutos).
3. Abra a execução mais recente (a primeira da lista, com ✅), role até **Artifacts** e baixe **rotta-apk**.
   Dentro do zip está o `app-debug.apk`.

## 2. ⚠️ Primeira instalação desta versão: leia antes de instalar

Este projeto passa a assinar o APK com uma **chave fixa** (`android-signing/rotta-debug.keystore`).
Isso é necessário para as atualizações futuras funcionarem sempre e para o login Google reconhecer o app.
Mas a chave é diferente da do APK antigo, então o Android pode recusar a instalação por cima
("app não instalado / conflito com pacote existente"). Se isso acontecer:

1. **No app antigo**, abra ⚙️ e toque em **Copiar Save**. Cole o texto em um lugar seguro
   (por exemplo, uma conversa do WhatsApp com você mesmo, ou o app de Notas). **Confirme que colou mesmo.**
2. Desinstale o app antigo e instale o novo APK.
3. No app novo, entre com um perfil qualquer, abra ⚙️ → **Colar Save** e cole o texto. O progresso volta.

Depois disso, todas as atualizações são feitas **por cima**, sem perder nada.

## 3. Atualizar o app depois

Troque só o arquivo `www/index.html` no repositório (*Add file → Upload files*, dentro da pasta `www`),
confirme em *Commit changes*, espere o workflow e instale o novo APK por cima.

## 4. Permissões (o que o app pede e por quê)

| Permissão | Para quê | Onde ligar se negou |
|---|---|---|
| Notificações | avisos de agenda, água, fechar o dia, sono e colheita | Configurações → Apps → ROTTA → Notificações |
| Microfone | gravar áudio no chat | Configurações → Apps → ROTTA → Permissões → Microfone |
| Localização | clima da sua cidade (GPS) | Configurações → Apps → ROTTA → Permissões → Localização |
| Alarmes e lembretes | avisos no minuto exato (Android 12+) | Configurações → Apps → ROTTA → Alarmes e lembretes |

O problema "o Android nega o microfone e a opção nem aparece nas configurações" acontecia porque o APK antigo
não declarava a permissão `RECORD_AUDIO` no AndroidManifest. O script `scripts/patch-android.py`
(rodado pelo workflow) agora declara todas elas.

Dica: em Configurações → Apps → ROTTA → Bateria, escolha **Sem restrições**. Alguns celulares (Xiaomi, Samsung, Motorola)
adiam alarmes de apps em economia de bateria.

## 5. Login Google + Google Drive (configuração única)

O Google **bloqueia login por pop-up dentro de apps**, por isso o APK abre o navegador do sistema e volta para o app.
Isso exige um Client ID do tipo *Android*, que só você pode criar na sua conta:

1. Acesse https://console.cloud.google.com e crie um projeto (ex.: "ROTTA").
2. **APIs e serviços → Biblioteca →** pesquise **Google Drive API → Ativar**.
3. **APIs e serviços → Tela de consentimento OAuth:** tipo *Externo*, preencha nome do app e e-mail,
   e em **Usuários de teste** adicione o seu e-mail do Google.
   (O escopo usado é só `drive.file`: o app enxerga apenas os arquivos que ele mesmo criou.)
4. **APIs e serviços → Credenciais → Criar credenciais → ID do cliente OAuth → Tipo: Android:**
   - Nome do pacote: `app.capiplus.rotina`
   - Impressão digital SHA-1 do certificado: `63:90:23:8F:02:C2:FC:58:5A:71:7C:F5:E5:5C:3F:2E:5E:A3:9E:74`
5. **Passo que o Google esconde:** abra o cliente que você acabou de criar, vá em **Configurações avançadas**
   e ligue **Enable custom URI scheme**. Sem isso o login falha com
   *"Error 400: invalid_request – Custom URI scheme is not enabled for your Android client"*.
   O Google chama essa opção de "não recomendada" (ele prefere o SDK nativo dele), mas ela é permitida e funciona.
   Pode levar de 2 minutos a algumas horas para valer.
6. Copie o **ID do cliente** (termina em `.apps.googleusercontent.com`).
7. No app: ⚙️ → **Configurar Projeto Google** → cole o Client ID → **Salvar Client ID** → **Entrar com Google**.

O mesmo SHA-1 aparece nos logs do workflow (passo "Mostrar SHA-1"). Como a chave é fixa, ele não muda.
Enquanto o app estiver em modo "Testando" no Google, o login expira a cada 7 dias; para evitar isso, publique o app de
consentimento como "Em produção" (para uso pessoal não precisa passar por verificação com o escopo `drive.file`).

Sem essa configuração, o backup continua funcionando por **Compartilhar Arquivo**: na janela do Android escolha
"Drive" ou "Arquivos".

## 6. O que funciona onde

| Recurso | APK (este projeto) | Navegador / site |
|---|---|---|
| Notificações com app fechado | ✅ agendadas no sistema Android | ❌ só com a página aberta |
| Backup em arquivo / WhatsApp | ✅ folha de compartilhamento do Android | ⚠️ download pelo navegador |
| Login Google + Drive | ✅ com Client ID Android (seção 5) | ✅ com Firebase (JSON web no app) |
| Backup automático no Drive | ⚠️ só enquanto o app está aberto | ⚠️ só enquanto a página está aberta |
| Microfone / GPS | ✅ pedem permissão na 1ª vez | ✅ pede permissão do navegador |

Limites que nenhum app HTML contorna: o Android pode atrasar alarmes com economia de bateria agressiva; o backup automático
no Drive não roda com o app fechado (isso exigiria um serviço nativo ou servidor).

## 7. Se o workflow falhar

Abra o passo com ❌ na aba Actions e copie o texto do erro. Os pontos mais comuns: pasta `.github` ou `scripts`
não enviada, ou arquivo `rotta-debug.keystore` ausente em `android-signing`.

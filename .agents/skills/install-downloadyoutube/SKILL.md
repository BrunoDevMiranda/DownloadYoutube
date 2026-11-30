---
name: install-downloadyoutube
description: Instala e verifica o YouTube Downloader de BrunoDevMiranda/DownloadYoutube. Use quando pedirem para clonar o projeto, preparar suas dependências ou iniciar a interface gráfica no Windows.
---

# Instalar o DownloadYoutube

Prepare o aplicativo na máquina em que o usuário vai executá-lo. A referência é o [repositório DownloadYoutube](https://github.com/BrunoDevMiranda/DownloadYoutube). O ponto de entrada da interface é `main/youtube_downloader_gui.py`. `main/download_video.py` é um script legado.

## Obter o código e preparar o ambiente

1. Reutilize a pasta indicada pelo usuário se ela já contiver `requirements.txt` e `main/youtube_downloader_gui.py`. Para uma instalação nova, clone em uma pasta livre. Preserve alterações locais ao lidar com uma cópia existente.

   ```powershell
   git clone https://github.com/BrunoDevMiranda/DownloadYoutube.git DownloadYoutube
   Set-Location -LiteralPath .\DownloadYoutube
   ```

2. Confira os pré-requisitos antes de instalar o que estiver faltando.

   - Use Python 3.11 ou superior com Tkinter. Valide o executável real com `python --version` e `python -c "import tkinter; print(tkinter.TkVersion)"`. Se `python` apontar para um alias da Microsoft Store, use `py -3` ou o caminho do interpretador e valide a versão escolhida. [Python para Windows](https://www.python.org/downloads/windows/) · [Metadados do yt-dlp](https://pypi.org/project/yt-dlp/)
   - Confira `ffmpeg -version` e `ffprobe -version`. Os executáveis devem estar acessíveis no `PATH` da sessão que inicia a interface. O FFmpeg faz a conversão para MP3 e a junção de vídeo e áudio. [Distribuições de FFmpeg](https://ffmpeg.org/download.html)
   - Confira `node --version`. O backend detecta o Node.js e o habilita para o yt-dlp. Use uma versão LTS compatível com o mínimo indicado na documentação do EJS, atualmente Node 22.0.0. [Node.js](https://nodejs.org/en/download) · [Configuração do EJS](https://github.com/yt-dlp/yt-dlp/wiki/EJS#node)

3. Na raiz do projeto, crie `.venv` se ainda não existir. Se já houver um ambiente funcional, reutilize-o. Execute os comandos em ordem e resolva qualquer erro antes de avançar. Use o Python da `.venv` diretamente para dispensar a ativação por script.

   ```powershell
   python -m venv .venv
   $appPython = '.\.venv\Scripts\python.exe'
   & $appPython -m pip install -r requirements.txt
   & $appPython -m pip check
   ```

   Se o pip não encontrar uma versão exigida, confira a versão do Python e o índice de pacotes. Mantenha as versões mínimas do `requirements.txt` ao resolver o ambiente.

## Configurar a pasta de saída

Confira `BASE_PATH` em `main/youtube_downloader_gui.py`. A versão publicada usa `J:\tiktoke\dowloadsYoutube` como padrão, com as subpastas `videos` e `audio`. Valide que a pasta pode receber gravações. Se o caminho não servir nessa máquina, ajuste `BASE_PATH` na cópia local para a pasta escolhida pelo usuário ou, na falta de preferência, para um caminho local gravável como `os.path.join(os.path.expanduser("~"), "Downloads", "DownloadYoutube")`. Informe o caminho usado. A interface cria as subpastas quando ocorre um download.

## Validar e iniciar

Na raiz, com `$appPython` apontando para o Python da `.venv`, verifique as dependências e o backend antes de abrir a janela.

```powershell
& $appPython -c "import sys, tkinter, yt_dlp, yt_dlp_ejs; sys.path.insert(0, 'main'); import downloader_backend as app; print('Tk:', tkinter.TkVersion, '| Node:', app.find_node())"
& $appPython .\main\youtube_downloader_gui.py
```

Confirme que a janela **YouTube Downloader Pro (yt-dlp)** abriu. Em uma sessão sem desktop, relate que os imports foram verificados e que a abertura da janela ficou pendente. Uma URL só é necessária quando o usuário pedir um teste de download e fornecer mídia autorizada para o teste.

Cookies não fazem parte da instalação. Se a autenticação for necessária durante o uso, deixe o usuário escolher a opção **Usar sessão do navegador** na interface. Mantenha qualquer `cookies.txt` no dispositivo do usuário e fora do Git. Na entrega, informe a pasta do projeto, o comando de abertura, a pasta de saída e os resultados das verificações.

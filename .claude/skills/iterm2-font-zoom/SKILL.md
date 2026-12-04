---
name: iterm2-font-zoom
description: iterm2-font-zoom(⌘+ / ⌘- で変えた文字の大きさを iTerm2 のステータスバーに出す Python API スクリプト)を改修・調査するときに使う。仕組み、iTerm2 API のハマりどころ、動作確認の手順をまとめている。
---

# iterm2-font-zoom

## ファイル構成

| ファイル | 役割 |
|---|---|
| `font_zoom.py` | 本体。iTerm2 の AutoLaunch から起動される常駐スクリプト |
| `setup.sh` | AutoLaunch へのシンボリックリンクを張る/消す |

構成と `setup.sh` は姉妹プロジェクト `iterm2-ime-title` に揃えてある。AutoLaunch をコピーではなくリンクにしているのは、
`git pull` だけで更新を反映できるようにするため。

## 仕組み

1. ステータスバーの部品(`iterm2.StatusBarComponent`)を識別子 `com.huro3h.font-zoom` で登録する。
   コルーチンは引数で `id`(セッションID)を参照し、`update_cadence=UPDATE_SECONDS` で定期的に呼ばれる。
2. `main` で `iterm2.async_get_app` を1回だけ呼んで App を作り、それを使い回してセッションIDからセッションを引く。
   App は iTerm2 のレイアウト変更の通知を受けて自分で最新に保つので、新しいタブ・ペインも引ける。
3. 呼ばれるたびに `session.async_get_profile()` でセッションの今のフォント(`normal_font`、例 `"Monaco 14"`)を読み、
   元のプロファイルのフォントを `PartialProfile.async_query` で読んで、比を拡大率にする。
4. 戻り値は `["🔍 117% (14pt)", "117%"]` の配列。iTerm2 が幅に入るいちばん長いものを選ぶ。
5. 1回の呼び出しは `asyncio.wait_for` で `TIMEOUT_SECONDS`(2秒)までに打ち切り、超えたら `🔍 …` を返す。

**識別子 `com.huro3h.font-zoom` は変えない。** ステータスバーの設定がこの識別子で部品を探すため、
変えるとステータスバーの並べ直しが要る。表示名(「文字の拡大率」)は変えてもよい。

## ハマりどころ

- **呼び出しのたびに `iterm2.async_get_app` を呼ばない。** App がすでにあると、`async_get_app` は毎回
  `App.async_refresh`(全セッションの一覧の取り直し)をする。ライブラリはこの取り直しを1つずつ順に行うので、
  1回でも返事待ちのまま止まると、後の呼び出しがすべてその終わりを待ち続ける。ステータスバーは
  `UPDATE_SECONDS` ごとにセッションの数だけ呼ぶため、終わらない呼び出しが積み上がり、数日でメモリが約10GB、
  GC が CPU を約90%使う状態になり、表示も止まる。1回あたりの呼び出しではメモリは増えないので、短い試験では再現しない。
  App を使い回して取り直しをなくし、さらに `wait_for` の上限で、何かが止まっても呼び出しが積み上がらないようにしている。
  上限で打ち切ると、止まっていた取り直しもキャンセルされ、ライブラリの「取り直し中」の状態が解ける

- **⌘+ / ⌘- の変更はセッション専用の値になる。** プロファイル本体(Settings のフォント欄)は元のサイズのまま。
  `session.async_get_profile()` はセッション専用の値を反映した内容を返すので、今のサイズはこちらから読む。
- **`original_guid` は、セッション専用の値を一度も持っていないセッションでは `None`。** そのまま
  `PartialProfile.async_query(guids=[None])` に渡すと `TypeError: bad argument type` になる。
  `profile.original_guid or profile.guid` で元のプロファイルを引く。
- **フォント名には空白が入ることがある**(`"Hack Nerd Font Mono 14"` など)。サイズは `rsplit(" ", 1)` で末尾から取る。
- **変更の通知がない。** フォントの変更を受け取る Monitor が API にないので、`update_cadence` で読み直している。
  セッション変数にもフォントサイズは無い(`iterm2-ime-title` のように変数参照で呼び直させる手が使えない)。

## 動作確認

AutoLaunch のスクリプトは iTerm2 の中で動くので、ターミナルから直接見えない。

- 起動しているか: `pgrep -fl "python.*font_zoom"`
- 起動/再起動: `pkill -f "python.*AutoLaunch/font_zoom.py"` のあと
  `osascript -e 'tell application "iTerm2" to launch API script named "font_zoom.py"'`。
  **AutoLaunch に置いた直後は iTerm2 がスクリプト一覧を更新するまで `Script not found` になる**ので、メニューから起動してもらう。
- 表示文字列の確認: iTerm2 の Python で、`iterm2.run_forever` を何もしない関数に差し替えてから `font_zoom` を import し、
  `app = await iterm2.async_get_app(connection)` のあと、各セッションIDで `zoom_labels(connection, app, session_id)` を呼ぶ。
  Python は `"$HOME/Library/Application Support/iTerm2/uv/venvs/3.12/bin/python"`(runtime のパスは iTerm2 のバージョンで変わる)。
- 拡大率の確認: こちらから ⌘+ は押せないので、ユーザーに押してもらってから読む。
- メモリと CPU の確認: `ps -o pid,etime,rss,%cpu -p $(pgrep -f "python.*AutoLaunch/font_zoom.py")`。
  ふだんは数十MB・CPU 数%。RSS が日ごとに増えていたら、呼び出しが積み上がっている。

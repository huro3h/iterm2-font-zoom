# iterm2-font-zoom

iTerm2 で ⌘+ / ⌘- を押して変えた文字の大きさを、ステータスバーに数値で表示する Python API スクリプト。

```
🔍 100% (12pt)   ← プロファイルのサイズのまま
🔍 117% (14pt)   ← ⌘+ を2回
🔍 83% (10pt)    ← ⌘- を2回
```

⌘+ / ⌘- で変えたサイズは設定画面のフォント欄には出ず、いまどれだけ拡大しているかが分からないために作った。

## 主な機能

- プロファイルに設定したサイズに対する拡大率と、いまのポイント数をステータスバーに出す
- タブ・ペインごとに別々の値を出す(⌘+ / ⌘- はセッションごとに効くため)
- ステータスバーの幅が足りないときは `117%` だけに縮める

## 動作環境

- macOS
- iTerm2 3.7 以降(3.7.6 で確認)
- 追加のパッケージは不要。iTerm2 が用意する Python Runtime だけで動く

## セットアップ

```bash
git clone https://github.com/huro3h/iterm2-font-zoom.git
cd iterm2-font-zoom
./setup.sh
```

`setup.sh` は iTerm2 の AutoLaunch フォルダ(`~/Library/Application Support/iTerm2/Scripts/AutoLaunch/`)に
`font_zoom.py` へのシンボリックリンクを張る。リンクなので、更新は `git pull` だけで済む。

続けて iTerm2 側で次の3つを行う。

1. **Python API を有効にする**: Settings > General > Magic > **Enable Python API** をオン
   (`setup.sh` が無効を検出したら知らせる)
2. **Python Runtime を入れる**: Scripts > Manage > **Install Python Runtime**(未導入の場合だけ)
3. **スクリプトを起動して、ステータスバーに並べる**
   1. Scripts > AutoLaunch > **font_zoom.py** を選んで起動する。次回からは iTerm2 の起動時に自動で動く
   2. Settings > Profiles > (使っているプロファイル) > Session で **Status bar enabled** をオンにする
   3. 同じ画面の **Configure Status Bar** を開き、**「文字の拡大率」** を下の欄へドラッグする

「文字の拡大率」は部品の一覧のいちばん下にあり、一覧をスクロールしないと見えないことがある。
一覧に出るのはスクリプトが動いている間だけなので、スクロールしても見当たらなければ手順 3-1 をやり直す。

### ウインドウの大きさを変えたくない場合

iTerm2 は既定で、文字の大きさに合わせてウインドウの大きさも変える。Settings > Appearance > Windows の
**Adjust window when changing font size**(日本語表示では「フォントサイズ変更時にウィンドウを調整する」)を
オフにすると、ウインドウはそのままで行数と1行の文字数が変わる。

## カスタマイズ

`font_zoom.py` の冒頭の定数を書き換えて、Scripts > AutoLaunch > font_zoom.py で起動し直す。

| 定数 | 既定値 | 内容 |
|---|---|---|
| `MARK` | `"🔍"` | 数値の前に付ける記号。空文字にすると数値だけになる |
| `UPDATE_SECONDS` | `1` | 文字の大きさを読み直す間隔(秒) |
| `TIMEOUT_SECONDS` | `2` | 1回の読み取りを打ち切るまでの秒数。超えたらその回は `🔍 …` を表示する |

## 更新・削除

```bash
git pull                 # 更新。Scripts > AutoLaunch > font_zoom.py で起動し直すと反映される
./setup.sh --uninstall   # AutoLaunch のリンクを消す
```

削除したら、Configure Status Bar から「文字の拡大率」も外しておく。

## 制限

- **表示が変わるまで最大1秒かかる。** ⌘+ / ⌘- の変更を知らせる仕組みが iTerm2 の API にないため、
  `UPDATE_SECONDS` ごとに読み直している
- 拡大率は、プロファイルに設定したサイズを 100% として計算する。プロファイルのサイズを変えると、それが新しい 100% になる

## ライセンス

[MIT](LICENSE)

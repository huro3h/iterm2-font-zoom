# Changelog

このプロジェクトの主な変更点を記録します。

フォーマットは [Keep a Changelog](https://keepachangelog.com/ja/1.1.0/) に準拠し、
バージョニングは [セマンティック バージョニング](https://semver.org/lang/ja/) を採用しています。

新しいバージョンを上に追記します。未リリースの変更は `[Unreleased]` にためていき、
リリース時にバージョン番号と日付へ繰り上げます。

## [Unreleased]

## [1.0.0] - 2026-11-01

### Added
- ⌘+ / ⌘- で変えた文字の大きさを、プロファイルのサイズに対する拡大率とポイント数(`🔍 117% (14pt)`)で iTerm2 のステータスバーに表示する。タブ・ペインごとに別々の値を出す。
- `setup.sh` で iTerm2 の AutoLaunch にリンクを張り、iTerm2 の起動時に自動で動くようにする。`--uninstall` で外せる。

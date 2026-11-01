#!/usr/bin/env python3
# ⌘+ / ⌘- で変えた文字の大きさを、iTerm2 のステータスバーに拡大率とポイント数で出す。
# プロファイルの Session > Configure Status Bar で「文字の拡大率」を並べておく。
# Scripts/AutoLaunch に置くと iTerm2 の起動時に自動で動く。
import iterm2

# ⌘+ / ⌘- の変更を通知で受け取る手段がないので、この間隔(秒)で読み直す
UPDATE_SECONDS = 1
COMPONENT_ID = "com.huro3h.font-zoom"
MARK = "🔍"


def font_size(font):
    # "Monaco 12" のように、フォント名(空白を含むことがある)の後ろにサイズが付いている
    return float(font.rsplit(" ", 1)[1])


def format_size(size):
    return f"{size:g}pt"


async def zoom_labels(connection, session_id):
    app = await iterm2.async_get_app(connection)
    session = app.get_session_by_id(session_id)
    if not session:
        return [""]
    # ⌘+ / ⌘- の変更はセッション専用の値として持たれ、プロファイル本体は元のサイズのまま残る
    profile = await session.async_get_profile()
    base = await iterm2.PartialProfile.async_query(
        connection, guids=[profile.original_guid or profile.guid], properties=["Normal Font"]
    )
    current = font_size(profile.normal_font)
    if not base:
        return [f"{MARK} {format_size(current)}"]
    percent = round(current / font_size(base[0].normal_font) * 100)
    # 幅が足りないときは、入る中でいちばん長いものを iTerm2 が選ぶ
    return [f"{MARK} {percent}% ({format_size(current)})", f"{percent}%"]


async def main(connection):
    component = iterm2.StatusBarComponent(
        short_description="文字の拡大率",
        detailed_description="⌘+ / ⌘- で変えた文字の大きさを、プロファイルのサイズに対する拡大率とポイント数で表示する",
        knobs=[],
        exemplar=f"{MARK} 117% (14pt)",
        update_cadence=UPDATE_SECONDS,
        identifier=COMPONENT_ID,
    )

    @iterm2.StatusBarRPC
    async def font_zoom(knobs, session_id=iterm2.Reference("id")):
        return await zoom_labels(connection, session_id)

    await component.async_register(connection, font_zoom)


iterm2.run_forever(main)

#!/usr/bin/env python3
import asyncio

import iterm2

UPDATE_SECONDS = 1
TIMEOUT_SECONDS = 2
COMPONENT_ID = "com.huro3h.font-zoom"
MARK = "🔍"


def font_size(font):
    return float(font.rsplit(" ", 1)[1])


def format_size(size):
    return f"{size:g}pt"


async def zoom_labels(connection, app, session_id):
    session = app.get_session_by_id(session_id)
    if not session:
        return [""]
    profile = await session.async_get_profile()
    base = await iterm2.PartialProfile.async_query(
        connection, guids=[profile.original_guid or profile.guid], properties=["Normal Font"]
    )
    current = font_size(profile.normal_font)
    if not base:
        return [f"{MARK} {format_size(current)}"]
    percent = round(current / font_size(base[0].normal_font) * 100)
    return [f"{MARK} {percent}% ({format_size(current)})", f"{percent}%"]


async def main(connection):
    app = await iterm2.async_get_app(connection)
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
        try:
            return await asyncio.wait_for(zoom_labels(connection, app, session_id), TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            return [f"{MARK} …"]

    await component.async_register(connection, font_zoom)


iterm2.run_forever(main)

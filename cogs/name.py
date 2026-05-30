from discord.ext import commands
import discord
import json
import os

CHANNEL_NAME = "🏷️-이름설정"
DATA_FILE = "nickname_users.json"


# =========================
# 데이터 저장/불러오기
# =========================

def load_users():
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f)


# =========================
# 모달창
# =========================

class NicknameModal(discord.ui.Modal, title="이름 설정"):

    nickname = discord.ui.TextInput(
        label="이름",
        placeholder="성을 제외한 이름만 입력해주세요",
        min_length=2,
        max_length=10
    )

    async def on_submit(self, interaction: discord.Interaction):

        name = self.nickname.value.strip()

        users = load_users()

        # 이미 설정한 유저인지 확인
        if interaction.user.id in users:
            await interaction.response.send_message(
                "❌ 이름은 한 번만 설정할 수 있습니다.\n관리자에게 문의해주세요.",
                ephemeral=True
            )
            return

        try:
            # 별명 변경
            await interaction.user.edit(nick=name)

            # 사용자 저장
            users.append(interaction.user.id)
            save_users(users)

            await interaction.response.send_message(
                f"✅ 별명이 **{name}**(으)로 설정되었습니다.",
                ephemeral=True
            )

        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ 봇에 별명 변경 권한이 없습니다.",
                ephemeral=True
            )


# =========================
# 버튼
# =========================

class NicknameView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="이름 설정하기",
        style=discord.ButtonStyle.primary,
        custom_id="nickname_button"
    )
    async def nickname_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        await interaction.response.send_modal(
            NicknameModal()
        )


# =========================
# Cog
# =========================

class Nickname(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    async def create_embed(self):

        await self.bot.wait_until_ready()

        for guild in self.bot.guilds:

            channel = discord.utils.get(
                guild.text_channels,
                name=CHANNEL_NAME
            )

            if channel is None:
                continue

            # 기존 임베드 확인
            found = False

            async for msg in channel.history(limit=50):

                if (
                    msg.author == self.bot.user
                    and msg.embeds
                ):
                    found = True
                    break

            if found:
                continue

            embed = discord.Embed(
                title="🏷️ 이름 설정",
                description=(
                    "버튼을 눌러 이름을 입력해주세요.\n\n"
                    "계정당 1회 가능합니다.\n"
                    "예시\n"
                    "• 홍길동 → 길동 입력"

                ),
                color=discord.Color.blue()
            )

            embed.set_footer(
                text="성을 제외한 이름만 입력해주세요."
            )

            await channel.send(
                embed=embed,
                view=NicknameView()
            )

    @commands.Cog.listener()
    async def on_ready(self):

        # 버튼 유지
        self.bot.add_view(NicknameView())

        await self.create_embed()


async def setup(bot):
    await bot.add_cog(Nickname(bot))
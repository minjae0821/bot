import discord
from discord.ext import commands

ROLE_MESSAGE_TITLE = "본인이 플레이하는 게임을 선택해주세요."

GAME_ROLES = [
    "롤",
    "롤체",
    "발로란트",
    "메이플",
    "마인크래프트",
    "오버워치",
    "배틀그라운드",
    "종합게임"
]


class GameRoleSelect(discord.ui.Select):

    def __init__(self):

        options = [
            discord.SelectOption(label=role)
            for role in GAME_ROLES
        ]

        super().__init__(
            placeholder="게임 선택",
            min_values=1,
            max_values=len(options),
            options=options,
            custom_id="game_role_select"
        )

    async def callback(self, interaction: discord.Interaction):

        selected = self.values

        add_roles = []
        remove_roles = []

        for role_name in GAME_ROLES:

            role = discord.utils.get(
                interaction.guild.roles,
                name=role_name
            )

            if role is None:
                continue

            if role_name in selected:

                if role not in interaction.user.roles:
                    add_roles.append(role)

            else:

                if role in interaction.user.roles:
                    remove_roles.append(role)

        if add_roles:
            await interaction.user.add_roles(*add_roles)

        if remove_roles:
            await interaction.user.remove_roles(*remove_roles)

        await interaction.response.send_message(
            "✅ 게임 역할이 업데이트되었습니다.",
            ephemeral=True
        )


class GameRoleView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(GameRoleSelect())


class Roles(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    async def create_role_message(self):

        await self.bot.wait_until_ready()

        for guild in self.bot.guilds:

            channel = discord.utils.get(
                guild.text_channels,
                name="🪪-역할부여"
            )

            if channel is None:
                continue

            found = False

            async for message in channel.history(limit=50):

                if (
                    message.author == self.bot.user
                    and message.embeds
                    and message.embeds[0].title == ROLE_MESSAGE_TITLE
                ):
                    found = True
                    break

            if found:
                continue

            embed = discord.Embed(
                title="본인이 플레이하는 게임을 선택해주세요.",
                description=(
                    "• 플레이하는 게임을 선택하면 해당 역할이 자동으로 지급됩니다.\n"
                    "• 중복 선택 가능합니다."
                ),
                color=0xF0B35A
            )

            await channel.send(
                embed=embed,
                view=GameRoleView()
            )

    @commands.Cog.listener()
    async def on_ready(self):

        self.bot.add_view(GameRoleView())

        await self.create_role_message()


async def setup(bot):
    await bot.add_cog(Roles(bot))
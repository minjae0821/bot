import discord
from discord.ext import commands


class MessageEmbed(commands.Cog):
    def init(self, bot):
        self.bot = bot

    # 메시지 감지
    @commands.Cog.listener()
    async def on_message(self, message):

        # 봇 메시지는 무시
        if message.author.bot:
            return

        # 특정 채널 이름만 허용
        if message.channel.name != "임베드메세지":
            return

        # 사용자가 입력한 내용
        user_text = message.content

        # 임베드 생성
        embed = discord.Embed(
            title=":art: 임베드 체험",
            description=f"{message.author.mention}님의 메시지",
            color=discord.Color.blue()
        )

        # 필드 추가
        embed.add_field(
            name=":speech_balloon: 입력한 내용",
            value=user_text,
            inline=False
        )

        embed.add_field(
            name=":id: 유저",
            value=message.author.name,
            inline=True
        )

        embed.add_field(
            name=":tv: 채널",
            value=message.channel.name,
            inline=True
        )

        # 유저 프로필 사진
        embed.set_thumbnail(
            url=message.author.display_avatar.url
        )

        # 큰 이미지(테스트용)
        embed.set_image(
            url="https://picsum.photos/800/300"
        )

        # 하단 표시
        embed.set_footer(
            text="Discord Embed Test"
        )

        # 시간 표시
        embed.timestamp = message.created_at

        # 임베드 보내기
        await message.channel.send(embed=embed)


async def setup(bot):
    await bot.add_cog(MessageEmbed(bot))
from discord.ext import commands
import discord

# 문의 접수용 채널 이름
INQUIRY_CHANNEL = "‼️-도와줘요"
# 관리자 확인용 채널 이름
ADMIN_CHANNEL = "📩-문의관리"


# Modal(팝업 입력창) 클래스 정의
class InquiryModal(discord.ui.Modal, title="문의하기"):

    # 사용자 입력 필드 (문의 내용)
    inquiry = discord.ui.TextInput(
        label="문의 내용",                     # 입력창 라벨
        style=discord.TextStyle.paragraph,    # 여러 줄 입력 가능
        placeholder="문의 내용을 자세히 입력해주세요.",  # 안내 문구
        required=True,                        # 필수 입력
        max_length=1000                       # 최대 글자 수
    )

    # Modal 제출 시 실행되는 함수
    async def on_submit(self, interaction: discord.Interaction):

        # 관리자 채널 찾기
        admin_channel = discord.utils.get(
            interaction.guild.text_channels,
            name=ADMIN_CHANNEL
        )

        # 관리자 채널이 없을 경우 에러 메시지 반환
        if admin_channel is None:
            await interaction.response.send_message(
                "❌ 문의관리 채널을 찾을 수 없습니다.",
                ephemeral=True  # 본인만 볼 수 있는 메시지
            )
            return

        # 문의 내용을 Embed 형식으로 생성
        embed = discord.Embed(
            title="📨 새로운 문의",
            color=discord.Color.orange()
        )

        # 문의자 정보 추가
        embed.add_field(
            name="문의자",
            value=f"{interaction.user.mention}\nID: {interaction.user.id}",
            inline=False
        )

        # 문의 내용 추가
        embed.add_field(
            name="문의 내용",
            value=self.inquiry.value,
            inline=False
        )

        # 문의자의 프로필 사진 썸네일로 표시
        embed.set_thumbnail(
            url=interaction.user.display_avatar.url
        )

        # 관리자 채널에 Embed 전송
        await admin_channel.send(embed=embed)

        # 사용자에게 접수 완료 메시지 전송
        await interaction.response.send_message(
            "✅ 문의가 정상적으로 접수되었습니다.",
            ephemeral=True
        )


# 버튼 UI 정의
class InquiryView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)  # 뷰가 시간 제한 없이 유지됨

    # "문의하기" 버튼 생성
    @discord.ui.button(
        label="문의하기",                     # 버튼 텍스트
        emoji="📩",                          # 버튼 이모지
        style=discord.ButtonStyle.green,     # 버튼 색상
        custom_id="inquiry_button"           # 버튼 고유 ID
    )
    async def inquiry_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        # 버튼 클릭 시 Modal 열기
        await interaction.response.send_modal(
            InquiryModal()
        )


# Cog 클래스 (봇 기능 모듈)
class Inquiry(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # 봇 준비 완료 시 실행되는 이벤트
    @commands.Cog.listener()
    async def on_ready(self):

        # InquiryView를 봇에 등록 (버튼 유지)
        self.bot.add_view(InquiryView())

        # 봇이 속한 모든 서버(guild) 확인
        for guild in self.bot.guilds:

            # 문의 채널 찾기
            inquiry_channel = discord.utils.get(
                guild.text_channels,
                name=INQUIRY_CHANNEL
            )

            # 문의 채널이 없으면 건너뜀
            if inquiry_channel is None:
                continue

            found = False

            # 최근 20개 메시지 확인
            async for message in inquiry_channel.history(limit=20):

                # 이미 "📩 문의센터" 안내 메시지가 있는지 확인
                if (
                    message.author == self.bot.user
                    and message.embeds
                    and message.embeds[0].title == "📩 문의센터"
                ):
                    found = True
                    break

            # 이미 안내 메시지가 있으면 새로 보내지 않음
            if found:
                continue

            # 문의센터 안내 Embed 생성
            embed = discord.Embed(
                title="📩 문의센터",
                description=(
                    "문의/신고 사항이 있으신가요?\n\n"
                    "아래 버튼을 눌러 문의를 작성해주세요.\n"
                    "문의 내용은 관리자에게 전달됩니다."
                ),
                color=discord.Color.blue()
            )

            embed.set_footer(
                text="24시간 언제든 문의 가능합니다. (언제 답변이 올지는 보장할 수 없습니다.ㅎ)"
            )

            # 문의센터 안내 메시지 + 버튼 전송
            await inquiry_channel.send(
                embed=embed,
                view=InquiryView()
            )


# Cog 등록 함수 (봇 실행 시 호출됨)
async def setup(bot):
    await bot.add_cog(Inquiry(bot))

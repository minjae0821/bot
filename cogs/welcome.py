from discord.ext import commands
import discord


# 환영 기능을 담당하는 Cog 클래스
class Welcome(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.invites = {}  # 서버별 초대 링크 정보를 저장할 딕셔너리

    # 봇이 준비되었을 때 실행되는 이벤트 리스너
    @commands.Cog.listener()
    async def on_ready(self):

        # 봇이 속한 모든 서버(guild)에 대해 초대 링크 정보를 가져옴
        for guild in self.bot.guilds:
            try:
                # 초대 링크 목록을 저장
                self.invites[guild.id] = await guild.invites()
            except discord.Forbidden:
                # 초대 링크 조회 권한이 없을 경우 출력
                print(f"{guild.name} 초대 링크 조회 권한 없음")
    
    # 새로운 유저가 서버에 입장했을 때 실행되는 이벤트 리스너
    @commands.Cog.listener()
    async def on_member_join(self, member):

        inviter = "알 수 없음"  # 기본값: 누가 초대했는지 모를 경우

        try:
            # 기존 초대 링크 목록
            old_invites = self.invites.get(member.guild.id, [])
            # 최신 초대 링크 목록
            new_invites = await member.guild.invites()

            # 초대 링크 사용 횟수를 비교하여 누가 초대한지 확인
            for invite in new_invites:
                for old_invite in old_invites:

                    # 같은 초대 코드인데 사용 횟수가 증가했다면 → 해당 초대자가 유저를 초대함
                    if (
                        invite.code == old_invite.code
                        and invite.uses > old_invite.uses
                    ):
                        inviter = invite.inviter.mention  # 초대한 사람 멘션
                        break

            # 최신 초대 링크 목록으로 갱신
            self.invites[member.guild.id] = new_invites
            
        except Exception as e:
            # 예외 발생 시 출력 (디버깅용)
            print(e)
            
        
        # 환영 메시지를 보낼 채널 찾기
        channel = discord.utils.get(
            member.guild.text_channels,
            name="👋-환영해요"
        )

        # 환영 채널이 없으면 종료
        if channel is None:
            return

        # 서버 내 주요 채널들 불러오기
        rules_channel = discord.utils.get(
            member.guild.text_channels,
            name="📜-서버규칙"
        )
        
        notice_channel = discord.utils.get(
            member.guild.text_channels,
            name="📢-공지사항"
        )
        
        help_channel = discord.utils.get(
            member.guild.text_channels,
            name="📨-문의사항"
        )
        

        # 환영 Embed 메시지 생성
        embed = discord.Embed(
            title=":tada: 환영합니다!",
            description=(
                f"{member.mention} 님, **{member.guild.name}**에 오신걸 환영합니다!"
            ),
            color=discord.Color.blue()
        )

        # 역할 정보 (현재는 고정값 "준비중")
        embed.add_field(
            name=":identification_card: 역할",
            value="준비중",
            inline=True
        )

        # 초대한 사람 정보
        embed.add_field(
            name=":incoming_envelope: 초대자",
            value=inviter,
            inline=True
        )

        # 유저 프로필 사진 표시
        embed.set_thumbnail(
            url=member.avatar.url if member.avatar else member.default_avatar.url
        )

        # 서버 규칙 안내
        embed.add_field(
            name="\u200b",  # 빈 칸용 (레이아웃 유지)
            value=f"📜 서버규칙은 {rules_channel.mention if rules_channel else '#📜-서버규칙'} 을 확인해 주세요.",
            inline=False
        )

        # 공지사항 안내
        embed.add_field(
            name="\u200b",
            value=f"📢 공지사항은 {notice_channel.mention if notice_channel else '#📢-공지사항'} 을 확인해 주세요.",
            inline=False
        )

        # 문의사항 안내
        embed.add_field(
            name="\u200b",
            value=f"📨 문의사항은 {help_channel.mention if help_channel else '#⁉️-도와줘요'} 을 이용해 주세요.",
            inline=False
        )


        # 하단 문구 (서버 이름 + 즐거운 시간 보내세요!)
        embed.set_footer(text=f"{member.guild.name} • 즐거운 시간 보내세요!")

        # 환영 채널에 Embed 메시지 전송
        await channel.send(embed=embed)


# Cog 등록 함수 (봇에 Welcome 기능 추가)
async def setup(bot):
    await bot.add_cog(Welcome(bot)) 
